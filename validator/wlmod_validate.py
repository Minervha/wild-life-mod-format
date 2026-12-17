#!/usr/bin/env python3
"""Reference validator for Wild Life Mod Format 1.

    python wlmod_validate.py MyMod.mod [more.mod ...] [--json] [--offline]

Verdicts: valid, valid-with-warnings, legacy, invalid.
Exit code: 0 unless at least one file is invalid (then 1).
No dependency outside the Python standard library (3.9+).
"""
import argparse
import json
import posixpath
import re
import struct
import sys
import urllib.request
import zipfile

BUILDS_URL = "https://minervha.shop/api/datatables/manifest"

REQUIRED = ("FormatVersion", "ModName", "ModVersion",
            "SupportedWLVersions", "Categories", "Characters")
MAY_BE_EMPTY = {"Characters"}
MOD_ID_RE = re.compile(  # a version 4 UUID
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", re.IGNORECASE)
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
CATEGORIES = {"outfit", "hair", "beard", "skin", "pubic hair", "eyes", "eyeliner",
              "eyeshadow", "lipstick", "tanlines", "fur", "audio", "character", "other"}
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
}

# Limits for untrusted archives.
MAX_ENTRIES = 20000
MAX_TOTAL_BYTES = 8 * 1024 ** 3
MAX_RATIO = 200
MAX_MOD_DAT = 1024 * 1024


# --- Unreal Engine pak files: list their content without unpacking them ---

PAK_MAGIC = 0x5A6F12E1
MAX_PAK_INDEX = 64 * 1024 * 1024  # bytes, for the index and the directory index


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


def _legacy_entry(r, version):
    """Skip one FPakEntry as written in a version 8 (or 9) index; return its flags."""
    r.take(24)                       # offset, size, uncompressed size
    method = r.u32()
    r.take(20)                       # SHA-1
    if method:
        r.take(16 * r.u32())         # compression blocks
    flags = r.u8()
    r.u32()                          # compression block size
    return flags


def list_pak(f, size):
    """Paths in the pak, mount point applied. f: a seekable binary file."""
    tail = min(size, 1024)
    f.seek(size - tail)
    end = f.read(tail)
    at = end.rfind(struct.pack("<I", PAK_MAGIC))
    if at < 17:
        raise PakError("pak_unreadable", "not an Unreal Engine pak file")
    version, index_offset, index_size = struct.unpack_from("<IQQ", end, at + 4)
    if version not in (8, 9, 10, 11):
        raise PakError("pak_unreadable", f"pak version {version} is not supported (8 to 11)")
    if end[at - 1]:
        raise PakError("encrypted_pak", "the pak index is encrypted")
    if index_size > MAX_PAK_INDEX or index_offset + index_size > size:
        raise PakError("pak_unreadable", "the pak index is out of bounds")
    f.seek(index_offset)
    r = _Reader(f.read(index_size))
    mount = r.fstring()
    count = r.u32()
    names, encrypted = [], False
    if version < 10:
        for _ in range(count):
            names.append(r.fstring())
            encrypted |= bool(_legacy_entry(r, version) & 1)
    else:
        r.u64()                      # path hash seed
        if r.u32():
            r.take(8 + 8 + 20)       # path hash index: offset, size, hash
        if not r.u32():
            raise PakError("pak_unreadable", "the pak has no full directory index, its files cannot be listed")
        fdi_offset, fdi_size = r.u64(), r.u64()
        r.take(20)
        encoded = r.take(r.u32())
        if fdi_size > MAX_PAK_INDEX or fdi_offset + fdi_size > size:
            raise PakError("pak_unreadable", "the pak directory index is out of bounds")
        f.seek(fdi_offset)
        d = _Reader(f.read(fdi_size))
        for _ in range(d.u32()):
            folder = d.fstring()
            for _ in range(d.u32()):
                name = d.fstring()
                at_entry = d.i32()
                if 0 <= at_entry <= len(encoded) - 4:
                    encrypted |= bool(struct.unpack_from("<I", encoded, at_entry)[0] >> 22 & 1)
                names.append((folder.lstrip("/") + name))
    if encrypted:
        raise PakError("encrypted_pak", "files in the pak are encrypted")
    out = []
    for n in names:
        full = (mount + n).replace("\\", "/")
        while full.startswith("../"):
            full = full[3:]
        out.append(full.lstrip("/"))
    return out


class Report:
    def __init__(self, path):
        self.path = path
        self.errors, self.warnings, self.notes = [], [], []
        self.legacy = False

    def error(self, code, msg): self.errors.append((code, msg))
    def warn(self, code, msg): self.warnings.append((code, msg))
    def note(self, code, msg): self.notes.append((code, msg))

    @property
    def verdict(self):
        if self.errors:
            return "invalid"
        if self.legacy:
            return "legacy"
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


def parse_mod_dat(text, rep):
    fields = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        key, _, value = s.partition("=")
        key = key.strip()
        if key in fields:
            rep.error("duplicate_key", f"{key} appears more than once in mod.dat")
        fields[key] = value.strip()
    return fields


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
        if info.flag_bits & 0x1:
            rep.error("unsafe_entry", f"{name} is encrypted")
        norm = name.replace("\\", "/")
        if norm.startswith("/") or re.match(r"^[A-Za-z]:", norm) or ".." in norm.split("/"):
            rep.error("unsafe_entry", f"{name} is not a safe relative path")
        if "\\" in name:
            rep.error("unsafe_entry", f"{name} uses a backslash as separator")
        if info.is_dir():
            continue
        low = norm.lower()
        if low in seen and seen[low] != norm:
            rep.error("case_collision", f"{seen[low]} and {norm} differ only by case")
        seen[low] = norm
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
        if base in MANAGER_STATE and "/" not in low:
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
    package = low.rsplit(".", 1)[0] if "." in base else low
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
            if not low.startswith("wildlifec/"):
                rep.error("pak_outside_wildlifec", f"{shown}: files in a pak must be under WildLifeC/")
            elif low.endswith(EXEC_EXT):
                rep.error("contains_executable", f"{shown}: programs and scripts are not allowed")
            elif low.endswith(ARCHIVE_EXT + IOSTORE_EXT):
                rep.error("contains_archive", f"{shown}: archives are not allowed inside a pak")
            check_game_path(low, shown, rep)


def check_fields(fields, names, builds, rep):
    for key in REQUIRED:
        if key not in fields or (not fields[key] and key not in MAY_BE_EMPTY):
            rep.error("mod_dat_missing_key", f"{key} is required")
    if fields.get("FormatVersion") and not fields["FormatVersion"].isdigit():
        rep.error("bad_format_version", "FormatVersion must be an integer")
    elif fields.get("FormatVersion", "1") != "1":
        rep.note("newer_format", f"made for format {fields['FormatVersion']}, checked as format 1")

    mod_id = fields.get("ModID", "")
    if not mod_id:
        rep.warn("no_mod_id", "no ModID: applications cannot follow this mod's updates by identifier")
    elif not MOD_ID_RE.match(mod_id):
        rep.warn("unconventional_mod_id",
                 f'"{mod_id}" is not a version 4 UUID: readers ignore it, as if ModID were empty')
    version = fields.get("ModVersion", "")
    if version and not VERSION_RE.match(version):
        rep.error("bad_mod_version", f'"{version}" must be three numbers, for example 1.0.0')

    supported = split_list(fields.get("SupportedWLVersions", ""))
    if "All" in supported and len(supported) > 1:
        rep.warn("all_with_builds", "All already covers every build")
    elif supported != ["All"]:
        if builds is None:
            rep.note("builds_not_checked", "build names were not checked against the public list")
        else:
            for b in supported:
                if b not in builds:
                    rep.warn("unknown_build", f"{b} is not in the public build list")

    categories = [c.lower() for c in split_list(fields.get("Categories", ""))]
    for c in categories:
        if c not in CATEGORIES:
            rep.warn("unknown_category", f'"{c}" is not a known category, readers treat it as Other')
    has_rules = any(is_rule_file(n) for n in names)
    if not has_rules and any(c in NEED_RULES for c in categories):
        rep.warn("no_rule_file", "this category normally needs a rule file (.txt) in AutoMod/")

    for key in ("Dependencies", "Incompatibilities"):
        for item in split_list(fields.get(key, "")):
            if not MOD_ID_RE.match(item):
                rep.warn("bad_reference", f'{key}: "{item}" is not a ModID (version 4 UUID), readers ignore it')

    icons = [n for n in names if "/" not in n and n.lower().startswith("icon.")]
    if any(n != "icon.jpg" for n in icons):
        rep.warn("icon_name", "the icon must be named icon.jpg")


def validate(path, builds=None):
    rep = Report(path)
    if not zipfile.is_zipfile(path):
        rep.error("not_a_zip", "not a ZIP archive")
        return rep
    with zipfile.ZipFile(path) as zf:
        names = check_entries(zf, rep)
        if "mod.dat" not in names:
            rep.error("missing_mod_dat", "mod.dat must be at the root of the archive")
            return rep
        info = zf.getinfo("mod.dat")
        if info.file_size > MAX_MOD_DAT:
            rep.error("unsafe_entry", "mod.dat is too large")
            return rep
        raw = zf.read("mod.dat")
    if raw.startswith(b"\xef\xbb\xbf"):
        rep.warn("bom", "mod.dat starts with a BOM, save it as UTF-8 without BOM")
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        rep.error("bad_encoding", "mod.dat is not UTF-8")
        return rep
    fields = parse_mod_dat(text, rep)

    if "FormatVersion" not in fields:
        # Legacy mod: accepted as is, only archive safety can make it invalid.
        rep.legacy = True
        rep.note("legacy", "no FormatVersion: read as a legacy mod")
        return rep

    check_content(names, rep)
    with zipfile.ZipFile(path) as zf:
        check_paks(zf, names, rep)
    check_fields(fields, names, builds, rep)
    return rep


def fetch_builds(url=BUILDS_URL, timeout=10):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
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
    return 1 if any(r.errors for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
