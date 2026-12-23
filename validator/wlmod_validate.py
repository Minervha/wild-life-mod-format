#!/usr/bin/env python3
"""Reference validator for Wild Life Mod Format 1.

    python wlmod_validate.py MyMod.mod [more.mod ...] [--json] [--offline]

Verdicts: valid, valid-with-warnings, legacy, invalid, unsupported-format.
Exit code: 1 for invalid files, 2 for unsupported formats, 0 otherwise.
No dependency outside the Python standard library (3.9+).
"""
import argparse
import hashlib
import json
import posixpath
import re
import struct
import sys
import urllib.request
import zipfile
import zlib

BUILDS_URL = "https://minervha.shop/api/datatables/manifest"

REQUIRED = ("FormatVersion", "ModName", "ModVersion",
            "SupportedWLVersions", "Categories", "Characters")
MAY_BE_EMPTY = {"Characters"}
MOD_ID_RE = re.compile(  # a version 4 UUID
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", re.IGNORECASE)
VERSION_RE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
FORMAT_VERSION_RE = re.compile(r"[1-9][0-9]*")
MALFORMED_FORMAT_VERSION_RE = re.compile(
    r"^[ \t]*FormatVersion(?:[ \t]+[^=\n]*|[ \t]*:[^\n]*)?[ \t]*$", re.MULTILINE)
CATEGORIES = {"outfit", "hair", "beard", "skin", "pubic hair", "eyes", "eyeliner",
              "eyeshadow", "lipstick", "tanlines", "tattoo", "fur", "audio", "character", "prop", "other"}
NEED_RULES = CATEGORIES - {"audio", "other"}

IOSTORE_EXT = (".utoc", ".ucas")
EXEC_EXT = (".exe", ".dll", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".msi", ".scr", ".com", ".sh")
ARCHIVE_EXT = (".zip", ".7z", ".rar", ".mod", ".wlmm", ".collection", ".pak")
MANAGER_STATE = {"enabled.dat", "meta.json", "metadata.dat", "loadedit.dat",
                 "loadedit_mod.dat", "integrity.dat", "wlmm.dat"}
ROW_TABLES = {
    "wildlifec/content/datatables/dt_clothesoutfit",
    "wildlifec/content/datatables/dt_tattoo",
    "wildlifec/content/datatables/npc/dt_gamecharacteroutfits",
    "wildlifec/content/datatables/npc/dt_gamecharactercustomization",
    "wildlifec/content/datatables/npc/dt_npcstaticdata",
    "wildlifec/content/datatables/npc/dt_npcdata_sandbox",
    "wildlifec/content/datatables/sandbox/dt_sandboxprops",
}

# Limits for untrusted archives.
MAX_ENTRIES = 20000
MAX_TOTAL_BYTES = 8 * 1024 ** 3
MAX_RATIO = 200
MAX_MOD_DAT = 1024 * 1024
MAX_ICON_BYTES = 20 * 1024 * 1024
JPEG_FRAMES = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9,
               0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


# --- Unreal Engine pak files: list their content without unpacking them ---

PAK_MAGIC = 0x5A6F12E1
MAX_PAK_INDEX = 64 * 1024 * 1024  # bytes, for the index and the directory index
SUPPORTED_PAK_VERSIONS = ("V8B", "V10", "V11")
# Both v8 variants store 8 in the footer, but V8A has four compression name
# slots and V8B has five. Recognise V8A and V9 to report why they are rejected.
PAK_FOOTERS = ((8, 189, "V8A"), (8, 221, "V8B"), (9, 222, "V9"),
               (10, 221, "V10"), (11, 221, "V11"))


class PakError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


class _Reader:
    def __init__(self, data):
        self.d, self.p = data, 0

    def take(self, n):
        if n < 0 or self.p + n > len(self.d):
            raise PakError("pak_unreadable", "the pak index is truncated")
        b = self.d[self.p:self.p + n]
        self.p += n
        return b

    def u8(self): return self.take(1)[0]
    def u32(self): return struct.unpack("<I", self.take(4))[0]
    def i32(self): return struct.unpack("<i", self.take(4))[0]
    def u64(self): return struct.unpack("<Q", self.take(8))[0]

    def fstring(self):
        n = self.i32()
        if n == 0:
            return ""
        if n < 0:
            raw = self.take(-n * 2)
            return raw.decode("utf-16-le", "replace").rstrip("\0")
        return self.take(n).decode("utf-8", "replace").rstrip("\0")


def _oodle_slots(footer):
    # Supported variants have five zero-padded, 32-byte compression name
    # slots. Their position matters: method 0 is stored, method n uses slot n.
    slots = set()
    for number in range(1, 6):
        start = 61 + (number - 1) * 32
        name = footer[start:start + 32].rstrip(b"\0")
        if not name:
            continue
        if name != b"Oodle":
            raise PakError("unsupported_pak_compression",
                           "format 1 only accepts Oodle compression. Repack with V11/Oodle.")
        slots.add(number)
    return slots


def _check_compression_method(method, slots):
    if method and method not in slots:
        raise PakError("unsupported_pak_compression",
                       f"pak compression method {method} does not refer to an Oodle slot. Repack with V11/Oodle.")


def _entry_flags(r, slots):
    """Read the flags of an unencoded FPakEntry."""
    r.take(24)                       # offset, size, uncompressed size
    method = r.u32()
    _check_compression_method(method, slots)
    r.take(20)                       # SHA-1
    if method:
        r.take(16 * r.u32())         # compression blocks
    flags = r.u8()
    r.u32()                          # compression block size
    return flags


def _read_pak_index(f, offset, length, digest, end):
    if length > MAX_PAK_INDEX or offset + length > end:
        raise PakError("pak_unreadable", "the pak index is out of bounds")
    f.seek(offset)
    data = f.read(length)
    if len(data) != length or hashlib.sha1(data).digest() != digest:
        raise PakError("pak_unreadable", "the pak index checksum does not match")
    return _Reader(data)


def list_pak(f, size):
    """Paths in the pak, mount point applied. f: a seekable binary file."""
    tail = min(size, max(length for _, length, _ in PAK_FOOTERS))
    f.seek(size - tail)
    end = f.read(tail)
    for version, footer_size, variant in PAK_FOOTERS:
        if footer_size <= len(end):
            footer = end[-footer_size:]
            if struct.unpack_from("<II", footer, 17) == (PAK_MAGIC, version):
                break
    else:
        expected = ", ".join(SUPPORTED_PAK_VERSIONS)
        raise PakError("pak_unreadable", f"no recognised pak footer (format 1 requires {expected})")
    if variant not in SUPPORTED_PAK_VERSIONS:
        raise PakError("unsupported_pak_version",
                       f"{variant} is not allowed in format 1. Repack with V11.")
    if footer[16]:
        raise PakError("encrypted_pak", "the pak index is encrypted")
    slots = _oodle_slots(footer)
    index_offset, index_size = struct.unpack_from("<QQ", footer, 25)
    end_of_data = size - footer_size
    r = _read_pak_index(f, index_offset, index_size, footer[41:61], end_of_data)
    mount = r.fstring()
    count = r.u32()
    names, encrypted = [], False
    if variant == "V8B":
        for _ in range(count):
            name = r.fstring()
            flags = _entry_flags(r, slots)
            if not flags & 2:
                names.append(name)
                encrypted |= bool(flags & 1)
    else:
        r.u64()                      # path hash seed
        if r.u32():
            r.take(8 + 8 + 20)       # path hash index: offset, size, hash
        if not r.u32():
            raise PakError("pak_unreadable", "the pak has no full directory index, its files cannot be listed")
        fdi_offset, fdi_size = r.u64(), r.u64()
        digest = r.take(20)
        encoded = r.take(r.u32())
        unencoded_flags = [_entry_flags(r, slots) for _ in range(r.u32())]
        d = _read_pak_index(f, fdi_offset, fdi_size, digest, end_of_data)
        for _ in range(d.u32()):
            folder = d.fstring()
            for _ in range(d.u32()):
                name = d.fstring()
                at_entry = d.i32()
                if at_entry == -(2 ** 31):  # deleted entry
                    continue
                if len(names) >= count:
                    raise PakError("pak_unreadable", "the pak directory has more files than the main index")
                if at_entry >= 0:
                    if at_entry > len(encoded) - 4:
                        raise PakError("pak_unreadable", "invalid encoded pak entry offset")
                    bits = struct.unpack_from("<I", encoded, at_entry)[0]
                    _check_compression_method((bits >> 23) & 0x3f, slots)
                    encrypted |= bool(bits & (1 << 22))
                else:
                    num = -at_entry - 1
                    if num >= len(unencoded_flags):
                        raise PakError("pak_unreadable", "invalid unencoded pak entry offset")
                    encrypted |= bool(unencoded_flags[num] & 1)
                names.append(folder.removeprefix("/") + name)
    if encrypted:
        raise PakError("encrypted_pak", "files in the pak are encrypted")
    out = []
    for n in names:
        full = (mount + n).replace("\\", "/")
        if full.startswith("../../../"):
            full = full[9:]
        out.append(full)
    return out


class Report:
    def __init__(self, path):
        self.path = path
        self.errors, self.warnings, self.notes = [], [], []
        self.legacy = self.unsupported = False

    def error(self, code, msg): self.errors.append((code, msg))
    def warn(self, code, msg): self.warnings.append((code, msg))
    def note(self, code, msg): self.notes.append((code, msg))

    @property
    def verdict(self):
        if self.errors:
            return "invalid"
        if self.legacy:
            return "legacy"
        if self.unsupported:
            return "unsupported-format"
        return "valid-with-warnings" if self.warnings else "valid"

    def as_dict(self):
        as_list = lambda items: [{"code": c, "message": m} for c, m in items]
        return {"file": self.path, "verdict": self.verdict, "errors": as_list(self.errors),
                "warnings": as_list(self.warnings), "notes": as_list(self.notes)}


def in_folder(name, folder):
    """True for a file directly in `folder` (any case)."""
    parent, _, base = name.lower().rpartition("/")
    return parent == folder and bool(base)


def is_pak(name):
    return in_folder(name, "paks") and name.lower().endswith(".pak")


def is_rule_file(name):
    """A .txt directly in AutoMod/ (any case), or at the root where older mods keep them."""
    folder, _, base = name.lower().rpartition("/")
    return base.endswith(".txt") and folder in ("", "automod")


def split_list(value):
    return [p.strip() for p in value.split(",") if p.strip()]


def parse_mod_dat(text):
    fields = {}
    issues = []
    for number, line in enumerate(text.splitlines(), start=1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        key, _, value = s.partition("=")
        key = key.strip()
        if not key or "=" not in s:
            issues.append(("bad_mod_dat_line", f"line {number} is not a Key = Value entry"))
            continue
        if key in fields:
            issues.append(("duplicate_key", f"{key} appears more than once in mod.dat"))
        fields[key] = value.strip()
    # A malformed explicit declaration must fail format validation, even if
    # a permissive metadata reader would otherwise classify the mod as legacy.
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if "FormatVersion" not in fields and MALFORMED_FORMAT_VERSION_RE.search(normalized):
        fields["FormatVersion"] = ""
    return fields, issues


def has_relative_parts(path):
    return all(part not in ("", ".", "..") and not re.match(r"[A-Za-z]:", part)
               for part in path.split("/"))


def check_entries(zf, rep):
    """Archive-level rules. Returns the list of entry names (files only)."""
    infos = zf.infolist()
    if len(infos) > MAX_ENTRIES:
        rep.error("unsafe_entry", f"too many entries ({len(infos)})")
    total = sum(i.file_size for i in infos)
    packed = sum(i.compress_size for i in infos) or 1
    if total > MAX_TOTAL_BYTES or total / packed > MAX_RATIO:
        rep.error("unsafe_entry", "archive expands to an unreasonable size")
    seen = {}
    names = []
    for info in infos:
        name = info.filename
        if info.volume:
            rep.error("unsupported_zip_volume", f"{name} belongs to another ZIP volume")
        if info.flag_bits & 0x1:
            rep.error("unsafe_entry", f"{name} is encrypted")
        norm = name.replace("\\", "/")
        if not has_relative_parts(norm.removesuffix("/") if info.is_dir() else norm):
            rep.error("unsafe_entry", f"{name} is not a safe relative path")
        if "\\" in name:
            rep.error("unsafe_entry", f"{name} uses a backslash as separator")
        node = norm.removesuffix("/") if info.is_dir() else norm
        low = node.casefold()
        if low in seen:
            prior = seen[low]
            if prior == norm:
                rep.error("duplicate_entry", f"{norm} occurs more than once")
            elif prior.rstrip("/") == node:
                rep.error("duplicate_entry", f"{prior} and {norm} name the same path")
            else:
                rep.error("case_collision", f"{prior} and {norm} differ only by case")
        seen[low] = norm
        if not info.is_dir():
            names.append(norm)
    return names


def check_content(names, rep):
    for name in names:
        low = posixpath.normpath(name).lower()
        base = low.rsplit("/", 1)[-1]
        if low.endswith(".pak"):
            if not is_pak(name):
                rep.error("pak_outside_paks_folder", f"{name}: paks go directly in the Paks/ folder")
        elif low.endswith(IOSTORE_EXT):
            rep.error("contains_iostore", f"{name}: .utoc and .ucas files are not allowed, ship a .pak")
        elif low.startswith("wildlifec/"):
            rep.error("contains_loose_files", f"{name}: game files go inside a pak, in the Paks/ folder")
        elif low.endswith(EXEC_EXT):
            rep.error("contains_executable", f"{name}: programs and scripts are not allowed")
        elif low.endswith(ARCHIVE_EXT):
            rep.error("contains_archive", f"{name}: nested archives are not allowed")
        if base in MANAGER_STATE:
            rep.error("contains_manager_state", f"{name} belongs to a mod manager, not to the mod")
        check_game_path(low, name, rep)
        if low.endswith(".txt"):
            if "/" not in low:
                rep.warn("rule_file_at_root", f"{name}: rule files go in the AutoMod/ folder")
            elif not is_rule_file(low):
                rep.warn("rule_file_in_subfolder",
                         f"{name}: not read, rule files go directly in the AutoMod/ folder")


def check_game_path(low, shown, rep):
    """A game file path, from the archive or from inside a pak."""
    base = low.rsplit("/", 1)[-1]
    package = low[:-len(base)] + base.partition(".")[0]
    if package in ROW_TABLES:
        rep.error("ships_row_datatable",
                  f"{shown}: shared game tables are built by the manager from rule files")


def check_paks(zf, names, rep):
    """Format 1: the game files are in paks, directly in Paks/."""
    paks = [n for n in names if is_pak(n)]
    if not paks:
        rep.error("missing_pak", "no .pak in the Paks/ folder: the mod has no game file")
    elif len(paks) > 1:
        rep.note("several_paks", f"{len(paks)} paks: one per mod is recommended")
    for name in paks:
        try:
            with zf.open(name) as f:
                files = list_pak(f, zf.getinfo(name).file_size)
        except PakError as e:
            rep.error(e.code, f"{name}: {e}")
            continue
        if not files:
            rep.error("empty_pak", f"{name}: the pak holds no file")
        for path in files:
            low = posixpath.normpath(path).lower()
            shown = f"{name} > {path}"
            if not path.lower().startswith("wildlifec/") or not has_relative_parts(path):
                rep.error("pak_outside_wildlifec", f"{shown}: files in a pak must be under WildLifeC/")
            elif low.endswith(EXEC_EXT):
                rep.error("contains_executable", f"{shown}: programs and scripts are not allowed")
            elif low.endswith(ARCHIVE_EXT + IOSTORE_EXT):
                rep.error("contains_archive", f"{shown}: archives are not allowed inside a pak")
            if low.rsplit("/", 1)[-1] in MANAGER_STATE:
                rep.error("contains_manager_state", f"{shown} belongs to a mod manager, not to the mod")
            check_game_path(low, shown, rep)


def jpeg_size(data):
    """Read the dimensions of a JPEG with a frame, scan header and end marker."""
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        return None
    pos, dimensions = 2, None
    while pos < len(data) - 2 and data[pos] == 0xFF:
        pos += 1
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos + 3 > len(data):
            return None
        marker = data[pos]
        length = int.from_bytes(data[pos + 1:pos + 3], "big")
        end = pos + 1 + length
        if length < 2 or end > len(data) - 2:
            return None
        if marker in JPEG_FRAMES:
            if length < 11 or length != 8 + 3 * data[pos + 8]:
                return None
            height, width = struct.unpack_from(">HH", data, pos + 4)
            if not width or not height:
                return None
            dimensions = (width, height)
        elif marker == 0xDA:
            if length >= 8 and length == 6 + 2 * data[pos + 3] and end < len(data) - 2:
                return dimensions
            return None
        pos = end
    return None


def check_icon(zf, names, rep):
    if "icon.jpg" in names:
        if zf.getinfo("icon.jpg").file_size > MAX_ICON_BYTES:
            rep.error("unsafe_entry", "icon.jpg exceeds the validator's size limit")
        else:
            size = jpeg_size(zf.read("icon.jpg"))
            if size is None:
                rep.error("bad_icon", "icon.jpg must be a JPEG image")
            elif size[0] != size[1] or min(size) < 512:
                rep.warn("icon_dimensions", "a square icon of at least 512 × 512 pixels is recommended")
    if any(n != "icon.jpg" and re.fullmatch(r"icon\.(jpe?g|png|webp)", n, re.IGNORECASE) for n in names):
        rep.warn("icon_name", "only icon.jpg is used as the format 1 icon")


def check_fields(fields, names, builds, rep):
    for key in REQUIRED:
        if key not in fields or (not fields[key] and key not in MAY_BE_EMPTY):
            rep.error("mod_dat_missing_key", f"{key} is required")
    mod_id = fields.get("ModID", "")
    if not mod_id:
        rep.warn("no_mod_id", "no ModID: applications cannot follow this mod's updates by identifier")
    elif not MOD_ID_RE.match(mod_id):
        rep.warn("unconventional_mod_id",
                 f'"{mod_id}" is not a version 4 UUID: readers ignore it, as if ModID were empty')
    version = fields.get("ModVersion", "")
    if version and not VERSION_RE.fullmatch(version):
        rep.error("bad_mod_version", f'"{version}" must be three numbers, for example 1.0.0')

    supported = split_list(fields.get("SupportedWLVersions", ""))
    if not supported and fields.get("SupportedWLVersions"):
        rep.error("empty_list", "SupportedWLVersions must contain at least one item")
    elif "All" in supported and supported != ["All"]:
        rep.error("all_with_builds", "All must be the sole value of SupportedWLVersions")
    elif supported != ["All"]:
        if builds is None:
            rep.note("builds_not_checked", "build names were not checked against the public list")
        else:
            for b in supported:
                if b not in builds:
                    rep.warn("unknown_build", f"{b} is not in the public build list")

    categories = [c.lower() for c in split_list(fields.get("Categories", ""))]
    if not categories and fields.get("Categories"):
        rep.error("empty_list", "Categories must contain at least one item")
    for c in categories:
        if c not in CATEGORIES:
            rep.warn("unknown_category", f'"{c}" is not a known category, readers treat it as Other')
    has_rules = any(is_rule_file(n) for n in names)
    if not has_rules and any(c in NEED_RULES for c in categories):
        rep.warn("no_rule_file", "this category normally needs a rule file (.txt) in AutoMod/")

    characters = split_list(fields.get("Characters", ""))
    if "All" in characters and characters != ["All"]:
        rep.error("all_with_characters", "All must be the sole value of Characters")

    for key in ("Dependencies", "Incompatibilities"):
        for item in split_list(fields.get(key, "")):
            if not MOD_ID_RE.match(item):
                rep.warn("bad_reference", f'{key}: "{item}" is not a ModID (version 4 UUID), readers ignore it')


def validate(path, builds=None):
    rep = Report(path)
    try:
        with zipfile.ZipFile(path) as zf:
            _validate_zip(zf, builds, rep)
    except zipfile.BadZipFile as exc:
        rep.error("not_a_zip", f"invalid ZIP archive: {exc}")
    except (OSError, EOFError, NotImplementedError, RuntimeError, UnicodeError, zlib.error) as exc:
        rep.error("archive_unreadable", f"could not read archive: {exc}")
    return rep


def _validate_zip(zf, builds, rep):
    names = check_entries(zf, rep)
    if rep.errors:
        return
    if "mod.dat" not in names:
        rep.error("missing_mod_dat", "mod.dat must be at the root of the archive")
        return
    info = zf.getinfo("mod.dat")
    if info.file_size > MAX_MOD_DAT:
        rep.error("unsafe_entry", "mod.dat is too large")
        return
    raw = zf.read(info)
    bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        rep.error("bad_encoding", "mod.dat is not UTF-8")
        return
    fields, issues = parse_mod_dat(text)
    version = fields.get("FormatVersion")
    if version is None:
        rep.legacy = True
        rep.note("legacy", "no FormatVersion: read as a legacy mod")
        return
    if not FORMAT_VERSION_RE.fullmatch(version):
        rep.error("bad_format_version", "FormatVersion must be a positive decimal integer without leading zeros")
        return
    if version != "1":
        rep.unsupported = True
        rep.note("newer_format", f"made for format {version}, this validator only checks format 1")
        return

    if bom:
        rep.error("bom", "save mod.dat as UTF-8 without BOM")
    rep.errors.extend(issues)
    unsupported = [entry.filename for entry in zf.infolist()
                   if entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)]
    if unsupported:
        for name in unsupported:
            rep.error("unsupported_zip_compression", f"{name}: use stored or deflate compression")
        return
    check_content(names, rep)
    check_paks(zf, names, rep)
    check_icon(zf, names, rep)
    check_fields(fields, names, builds, rep)


def fetch_builds(url=BUILDS_URL, timeout=10):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "WildLifeModFormatValidator/1.0"})
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            data = json.load(resp)
        return {b["name"] for b in data["builds"]}
    except Exception:
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validate Wild Life .mod files (format 1).")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--offline", action="store_true", help="do not fetch the public build list")
    args = ap.parse_args(argv)

    builds = None if args.offline else fetch_builds()
    reports = [validate(f, builds) for f in args.files]
    if args.json:
        print(json.dumps([r.as_dict() for r in reports], indent=2))
    else:
        for r in reports:
            print(f"{r.verdict.upper():20} {r.path}")
            for label, items in (("ERROR", r.errors), ("WARNING", r.warnings), ("NOTE", r.notes)):
                for code, msg in items:
                    print(f"  {label:8} {code}: {msg}")
    if any(r.errors for r in reports):
        return 1
    return 2 if any(r.unsupported for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
