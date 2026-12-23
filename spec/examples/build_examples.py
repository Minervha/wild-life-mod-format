"""Build the sample .mod files of Wild Life Mod Format 1 next to this script.

The rule files and assets are placeholders. The paks exercise supported
versions, Oodle compression and excluded codecs/variants.
Run: python build_examples.py --repak path/to/repak
"""
import argparse
import hashlib
import shutil
import struct
import subprocess
import tempfile
import zipfile
import zlib
from pathlib import Path

HERE = Path(__file__).parent
BUILD = "2026.03.26_Shipping_Full_Build_1"
ASSET = "WildLifeC/Content/Mods/Example/SK_Example.uasset"
PAK = "Paks/Example_P.pak"
RULE = "AutoMod/Example.txt"
ROOT_RULE = "Example.txt"  # where mods made before format 1 keep it
RULE_TEXT = "# placeholder rule file\n"
PROPS_RULE_TEXT = """ModName: Example
Author: Example
Variant: Props
NameMap: Example_Prop,/Game/Mods/Example/SK_Example,SK_Example
Prop: Example_Prop | Example Prop | Assorted | None | None | /Game/Mods/Example/SK_Example | None | 0,0,0 | 0,0,0 | True | 0,0,0 | 0,0,0 | 32,32,32 | None | None | True
"""
# A 512 × 512 baseline grayscale JPEG. Its 4096 identical blocks each use two zero bits.
JPEG = bytes.fromhex(
    "ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c0b0b"
    "0c1912130f141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432"
    "ffc0000b080200020001011100ffc40014000100000000000000000000000000000000"
    "ffc40014100100000000000000000000000000000000ffda0008010100003f00"
) + bytes(1024) + b"\xff\xd9"

FULL = {
    "FormatVersion": "1",
    "ModID": "3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93",
    "ModName": "Black Dress",
    "ModAuthor": "Example",
    "ModVersion": "1.0.0",
    "SupportedWLVersions": BUILD,
    "ModURL": "https://example.com/black-dress",
    "Categories": "Outfit",
    "Characters": "Maya,Tanya",
    "Dependencies": "",
    "Incompatibilities": "",
}
# The smallest mod without any warning: ModID is optional, but its absence is reported.
MINIMAL = {k: FULL[k] for k in (
    "ModID",
    "FormatVersion", "ModName", "ModVersion",
    "SupportedWLVersions", "Categories", "Characters")}


def fstring(text):
    raw = text.encode("ascii") + b"\0"
    return struct.pack("<i", len(raw)) + raw


def make_legacy_pak(files, version, short_compression=False, compressed=False):
    """Write the full sequential directory used by V8A, V8B and V9."""
    data, entries = b"", b""
    for path, content in files.items():
        payload = zlib.compress(content) if compressed else content
        method = struct.pack("<B" if short_compression else "<I", int(compressed))
        flags = struct.pack("<BI", 0, len(content) if compressed else 0)
        if compressed:
            header_len = 24 + len(method) + 20 + 20 + len(flags)
            blocks = struct.pack("<IQQ", 1, header_len, header_len + len(payload))
        else:
            blocks = b""
        common = struct.pack("<QQ", len(payload), len(content)) + method + hashlib.sha1(payload).digest()
        common += blocks + flags
        entries += fstring(path) + struct.pack("<Q", len(data)) + common
        data += struct.pack("<Q", 0) + common + payload
    index = fstring("../../../") + struct.pack("<I", len(files)) + entries
    compression = (b"Zlib" if compressed else b"").ljust(32 * (4 if short_compression else 5), b"\0")
    return data + index + pak_footer(version, len(data), index, compression)


def pak_footer(version, offset, index, compression, encrypted=False):
    footer = bytes(16) + bytes([int(encrypted)])
    footer += struct.pack("<IIQQ", 0x5A6F12E1, version, offset, len(index))
    footer += hashlib.sha1(index).digest()
    if version == 9:
        footer += b"\0"  # V9 keeps the full sequential directory with this flag off.
    return footer + compression


def make_pak(files, encrypted=False, version=11, unencoded=False):
    """An Unreal Engine V10 or V11 pak with a full directory index.

    files: {path under the mount point: bytes}. With encrypted=True the index is
    flagged as encrypted (and left readable): enough for a structural sample.
    """
    data, encoded, offsets = b"", b"", {}
    unencoded_entries = []
    for path, content in files.items():
        sha = hashlib.sha1(content).digest()
        header = struct.pack("<QQQI", 0, len(content), len(content), 0) + sha + struct.pack("<BI", 0, 0)
        if unencoded:
            offsets[path] = -len(unencoded_entries) - 1
            unencoded_entries.append(struct.pack("<Q", len(data)) + header[8:])
        else:
            offsets[path] = len(encoded)
            # Encoded entry: offset, uncompressed size and size fit in 32 bits, no compression.
            encoded += struct.pack("<III", 0xE0000000, len(data), len(content))
        data += header + content
    folders = {}
    for path in files:
        folder, _, name = path.rpartition("/")
        folders.setdefault(folder + "/" if folder else "/", []).append(name)
    fdi = struct.pack("<I", len(folders))
    for folder, names in folders.items():
        fdi += fstring(folder) + struct.pack("<I", len(names))
        for name in names:
            path = (folder if folder != "/" else "") + name
            fdi += fstring(name) + struct.pack("<i", offsets[path])
    index_offset = len(data)
    head = fstring("../../../") + struct.pack("<IQI", len(files), 0, 0)  # entries, hash seed, no path hash index
    index_size = len(head) + 4 + 8 + 8 + 20 + 4 + len(encoded) + 4 + sum(map(len, unencoded_entries))
    fdi_offset = index_offset + index_size
    index = head + struct.pack("<IQQ", 1, fdi_offset, len(fdi)) + hashlib.sha1(fdi).digest()
    index += struct.pack("<I", len(encoded)) + encoded + struct.pack("<I", len(unencoded_entries))
    index += b"".join(unencoded_entries)
    assert len(index) == index_size
    footer = pak_footer(version, index_offset, index, bytes(32 * 5), encrypted)
    return data + index + fdi + footer


def repak_paks(repak):
    """Use a real Oodle encoder rather than synthetic compressed payloads."""
    out = {}
    with tempfile.TemporaryDirectory(prefix="wlmod-examples-") as temp_dir:
        root = Path(temp_dir)
        source = root / "source"
        asset = source / ASSET
        asset.parent.mkdir(parents=True)
        asset.write_bytes(b"placeholder asset\n" * 1024)
        for version in ("V8B", "V10", "V11"):
            for codec in ("Oodle", "Zlib"):
                target = root / f"{version}-{codec}.pak"
                subprocess.run([repak, "pack", "--quiet", "--version", version, "--compression", codec,
                                "--mount-point", "../../../", str(source), str(target)], check=True)
                out[(version, codec)] = target.read_bytes()
                # The sample must actually exercise a compressed entry.
                assert out[(version, codec)][-160:-128].rstrip(b"\0") == codec.encode("ascii")
    return out


def with_compression_slot(pak, slot, name):
    data = bytearray(pak)
    offset = len(data) - 160 + 32 * (slot - 1)
    data[offset:offset + 32] = name.ljust(32, b"\0")
    return bytes(data)


def with_entry_method(pak, version, method, unencoded=False):
    """Corrupt one actual entry index while retaining a valid index checksum."""
    data = bytearray(pak)
    footer = len(data) - 221
    offset, size = struct.unpack_from("<QQ", data, footer + 25)
    mount_length = struct.unpack_from("<i", data, offset)[0]
    pos = offset + 4 + mount_length + 4  # mount and file count
    if version == "V8B":
        path_length = struct.unpack_from("<i", data, pos)[0]
        pos += 4 + path_length + 24
        struct.pack_into("<I", data, pos, method)
    else:
        pos += 8  # path hash seed
        has_path_hash = struct.unpack_from("<I", data, pos)[0]
        pos += 4 + (36 if has_path_hash else 0)
        pos += 4 + 36  # full directory index present, offset, length, SHA-1
        encoded_size = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        if unencoded:
            pos += encoded_size + 4 + 24  # encoded entries, unencoded count, offsets/sizes
            struct.pack_into("<I", data, pos, method)
        else:
            bits = struct.unpack_from("<I", data, pos)[0]
            struct.pack_into("<I", data, pos, (bits & ~(0x3f << 23)) | (method << 23))
    data[footer + 41:footer + 61] = hashlib.sha1(data[offset:offset + size]).digest()
    return bytes(data)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--repak", default=shutil.which("repak"), help="repak CLI with Oodle support (or on PATH)")
args = parser.parse_args()
if not args.repak:
    parser.error("--repak is needed to regenerate the compressed pak samples")
CODEC_PAKS = repak_paks(str(Path(shutil.which(args.repak) or args.repak).resolve()))
GAME_PAK = CODEC_PAKS[("V11", "Oodle")]


def dat(fields):
    return "".join(f"{k} = {v}\n" for k, v in fields.items())


# Samples also written as plain folders under unpacked/, to be read without unzipping.
UNPACKED = {"valid-minimal.mod", "valid-full.mod", "valid-assets-only.mod"}


def write(name, fields, extra=None, drop=(), compression=zipfile.ZIP_DEFLATED):
    entries = {"mod.dat": dat(fields), RULE: RULE_TEXT, PAK: GAME_PAK}
    entries.update(extra or {})
    for d in drop:
        entries.pop(d)
    entries = {path: data.encode("utf-8") if isinstance(data, str) else data
               for path, data in entries.items()}
    # Keep existing samples byte-for-byte when their contents have not changed.
    target_zip = HERE / name
    unchanged = False
    if target_zip.exists():
        with zipfile.ZipFile(target_zip) as previous:
            unchanged = (previous.namelist() == list(entries)
                         and all(previous.getinfo(n).compress_type == compression
                                 and previous.read(n) == data for n, data in entries.items()))
    if not unchanged:
        with zipfile.ZipFile(target_zip, "w") as zf:
            for path, data in entries.items():
                zf.writestr(zipfile.ZipInfo(path), data, compress_type=compression)
    if name in UNPACKED:
        for path, data in entries.items():
            target = HERE / "unpacked" / name[:-4] / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.is_file() and target.suffix in (".dat", ".txt"):
                if target.read_bytes().replace(b"\r\n", b"\n") == data:
                    continue
            target.write_bytes(data)


def but(fields, **changes):
    out = dict(fields)
    for k, v in changes.items():
        if v is None:
            out.pop(k)
        else:
            out[k] = v
    return out


# name -> expected verdict (and error code for invalid ones)
EXPECTED = {
    "valid-minimal.mod": "valid",
    "valid-full.mod": "valid",
    "valid-all-builds.mod": "valid",
    "valid-unknown-key.mod": "valid",
    "warning-unknown-build.mod": "valid-with-warnings:unknown_build",
    "valid-assets-only.mod": "valid",
    "warning-outfit-without-rules.mod": "valid-with-warnings:no_rule_file",
    "warning-rules-at-root.mod": "valid-with-warnings:rule_file_at_root",
    "warning-no-mod-id.mod": "valid-with-warnings:no_mod_id",
    "warning-unconventional-mod-id.mod": "valid-with-warnings:unconventional_mod_id",
    "legacy-no-format-version.mod": "legacy",
    "invalid-loose-files.mod": "invalid:contains_loose_files",
    "invalid-pak-outside-folder.mod": "invalid:pak_outside_paks_folder",
    "invalid-encrypted-pak.mod": "invalid:encrypted_pak",
    "invalid-row-datatable.mod": "invalid:ships_row_datatable",
    "invalid-bad-mod-version.mod": "invalid:bad_mod_version",
    "invalid-missing-key.mod": "invalid:mod_dat_missing_key",
    "invalid-missing-mod-dat.mod": "invalid:missing_mod_dat",
    "invalid-manager-state.mod": "invalid:contains_manager_state",
    "invalid-missing-pak.mod": "invalid:missing_pak",
    "invalid-v8a-zlib.mod": "invalid:unsupported_pak_version",
    "invalid-v8a-raw.mod": "invalid:unsupported_pak_version",
    "valid-v8b.mod": "valid",
    "valid-v8b-oodle.mod": "valid",
    "valid-v10-oodle.mod": "valid",
    "valid-v11-stored.mod": "valid",
    "valid-v11-unencoded.mod": "valid",
    "invalid-v8b-zlib.mod": "invalid:unsupported_pak_compression",
    "invalid-v10-zlib.mod": "invalid:unsupported_pak_compression",
    "invalid-v11-zlib.mod": "invalid:unsupported_pak_compression",
    "invalid-pak-unused-codec.mod": "invalid:unsupported_pak_compression",
    "invalid-pak-codec-name.mod": "invalid:unsupported_pak_compression",
    "invalid-v8b-compression-index.mod": "invalid:unsupported_pak_compression",
    "invalid-v10-compression-index.mod": "invalid:unsupported_pak_compression",
    "invalid-v11-empty-compression-slot.mod": "invalid:unsupported_pak_compression",
    "invalid-v11-unencoded-compression-index.mod": "invalid:unsupported_pak_compression",
    "legacy-zlib-pak.mod": "legacy",
    "invalid-v9.mod": "invalid:unsupported_pak_version",
    "invalid-v9-zlib.mod": "invalid:unsupported_pak_version",
    "valid-v10.mod": "valid",
    "invalid-mixed-pak-versions.mod": "invalid:unsupported_pak_version",
    "legacy-v8a-pak.mod": "legacy",
    "legacy-v9-pak.mod": "legacy",
    "invalid-fake-icon.mod": "invalid:bad_icon",
    "invalid-bom.mod": "invalid:bom",
    "invalid-mixed-builds.mod": "invalid:all_with_builds",
    "invalid-mixed-characters.mod": "invalid:all_with_characters",
    "invalid-empty-categories.mod": "invalid:empty_list",
    "invalid-metadata-line.mod": "invalid:bad_mod_dat_line",
    "invalid-format-version.mod": "invalid:bad_format_version",
    "invalid-format-version-colon.mod": "invalid:bad_format_version",
    "invalid-format-version-bare.mod": "invalid:bad_format_version",
    "invalid-format-version-space.mod": "invalid:bad_format_version",
    "invalid-format-version-colon-equals.mod": "invalid:bad_format_version",
    "legacy-format-version-note.mod": "legacy",
    "invalid-zip-compression.mod": "invalid:unsupported_zip_compression",
    "unsupported-future-format.mod": "unsupported-format:newer_format",
    "warning-tattoo-without-rules.mod": "valid-with-warnings:no_rule_file",
    "valid-props.mod": "valid",
    "invalid-props-datatable.mod": "invalid:ships_row_datatable",
}

write("valid-minimal.mod", MINIMAL)
write("valid-full.mod", FULL, extra={"icon.jpg": JPEG})
write("valid-all-builds.mod", but(FULL, SupportedWLVersions="All"))
write("valid-unknown-key.mod", but(FULL, SomeFutureKey="kept by readers"))
write("warning-unknown-build.mod", but(FULL, SupportedWLVersions="1999.01.01_Shipping_Full_Build_1"))
write("legacy-no-format-version.mod", {
    "ModName": "Black Dress", "ModAuthor": "Example", "ModVersion": "",
    "SupportedWLVersions": "", "Categories": "Outfit", "Characters": "Maya"},
    extra={ROOT_RULE: RULE_TEXT, ASSET: b"placeholder"}, drop=(RULE, PAK))
write("invalid-loose-files.mod", FULL, extra={ASSET: b"placeholder"}, drop=(PAK,))
write("invalid-pak-outside-folder.mod", FULL, extra={"Example_P.pak": GAME_PAK}, drop=(PAK,))
write("invalid-encrypted-pak.mod", FULL, extra={PAK: make_pak({ASSET: b"placeholder"}, encrypted=True)})
write("invalid-row-datatable.mod", FULL, extra={PAK: make_pak({
    ASSET: b"placeholder", "WildLifeC/Content/DataTables/DT_ClothesOutfit.uasset": b"table"})})
write("warning-no-mod-id.mod", but(FULL, ModID=""))
write("warning-unconventional-mod-id.mod", but(FULL, ModID="BlackDress"))
write("invalid-bad-mod-version.mod", but(FULL, ModVersion="v1"))
write("invalid-missing-key.mod", but(FULL, ModVersion=None))
write("invalid-missing-mod-dat.mod", FULL, drop=("mod.dat",))
write("valid-assets-only.mod", but(FULL, Categories="Other", Characters=""), drop=(RULE,))
write("warning-outfit-without-rules.mod", FULL, drop=(RULE,))
write("warning-rules-at-root.mod", FULL, extra={ROOT_RULE: RULE_TEXT}, drop=(RULE,))
write("invalid-manager-state.mod", FULL, extra={"Enabled.dat": "Checked"})
write("invalid-missing-pak.mod", FULL, drop=(PAK,))
write("invalid-v8a-zlib.mod", FULL, extra={PAK: make_legacy_pak(
    {ASSET: b"placeholder" * 20}, 8, short_compression=True, compressed=True)})
write("invalid-v8a-raw.mod", FULL, extra={PAK: make_legacy_pak(
    {ASSET: b"placeholder"}, 8, short_compression=True)})
write("valid-v8b.mod", FULL, extra={PAK: make_legacy_pak({ASSET: b"placeholder"}, 8)})
write("valid-v8b-oodle.mod", FULL, extra={PAK: CODEC_PAKS[("V8B", "Oodle")]})
write("valid-v10-oodle.mod", FULL, extra={PAK: CODEC_PAKS[("V10", "Oodle")]})
write("valid-v11-stored.mod", FULL, extra={PAK: make_pak({ASSET: b"placeholder"})})
raw_unencoded = make_pak({ASSET: b"placeholder"}, unencoded=True)
write("valid-v11-unencoded.mod", FULL, extra={PAK: raw_unencoded})
for version in ("V8B", "V10", "V11"):
    write(f"invalid-{version.lower()}-zlib.mod", FULL, extra={PAK: CODEC_PAKS[(version, "Zlib")]})
write("invalid-pak-unused-codec.mod", FULL, extra={PAK: with_compression_slot(GAME_PAK, 5, b"Gzip")})
write("invalid-pak-codec-name.mod", FULL, extra={PAK: with_compression_slot(GAME_PAK, 1, b"oodle")})
write("invalid-v8b-compression-index.mod", FULL, extra={PAK: with_entry_method(CODEC_PAKS[("V8B", "Oodle")], "V8B", 6)})
write("invalid-v10-compression-index.mod", FULL, extra={PAK: with_entry_method(CODEC_PAKS[("V10", "Oodle")], "V10", 63)})
write("invalid-v11-empty-compression-slot.mod", FULL, extra={PAK: with_entry_method(GAME_PAK, "V11", 2)})
write("invalid-v11-unencoded-compression-index.mod", FULL, extra={PAK: with_entry_method(raw_unencoded, "V11", 6, unencoded=True)})
write("legacy-zlib-pak.mod", but(FULL, FormatVersion=None), extra={ROOT_RULE: RULE_TEXT,
    PAK: CODEC_PAKS[("V11", "Zlib")]}, drop=(RULE,))
write("invalid-v9.mod", FULL, extra={PAK: make_legacy_pak({ASSET: b"placeholder"}, 9)})
write("invalid-v9-zlib.mod", FULL, extra={PAK: make_legacy_pak(
    {ASSET: b"placeholder" * 20}, 9, compressed=True)})
write("valid-v10.mod", FULL, extra={PAK: make_pak({ASSET: b"placeholder"}, version=10)})
write("invalid-mixed-pak-versions.mod", FULL, extra={"Paks/Other_P.pak": make_legacy_pak(
    {ASSET: b"placeholder"}, 9)})
write("legacy-v8a-pak.mod", but(FULL, FormatVersion=None), extra={ROOT_RULE: RULE_TEXT,
    PAK: make_legacy_pak({ASSET: b"placeholder"}, 8, short_compression=True)}, drop=(RULE,))
write("legacy-v9-pak.mod", but(FULL, FormatVersion=None), extra={ROOT_RULE: RULE_TEXT,
    PAK: make_legacy_pak({ASSET: b"placeholder"}, 9)}, drop=(RULE,))
write("invalid-fake-icon.mod", FULL, extra={"icon.jpg": b"plain text"})
write("invalid-bom.mod", FULL, extra={"mod.dat": "\ufeff" + dat(FULL)})
write("invalid-mixed-builds.mod", but(FULL, SupportedWLVersions=f"All,{BUILD}"))
write("invalid-mixed-characters.mod", but(FULL, Characters="Maya,All"))
write("invalid-empty-categories.mod", but(FULL, Categories=" , ,"))
write("invalid-metadata-line.mod", FULL, extra={"mod.dat": dat(FULL) + "not an entry\n"})
write("invalid-format-version.mod", but(FULL, FormatVersion="0"))
legacy_fields = but(FULL, FormatVersion=None)
for name, declaration in {
    "invalid-format-version-colon.mod": "FormatVersion: 1\n",
    "invalid-format-version-bare.mod": "\tFormatVersion\t\r\n",
    "invalid-format-version-space.mod": "FormatVersion 1\n",
    "invalid-format-version-colon-equals.mod": "FormatVersion: = 1\n",
    "legacy-format-version-note.mod": "# FormatVersion: 1\nFormatVersionHint = 1\n",
}.items():
    write(name, legacy_fields, extra={"mod.dat": declaration + dat(legacy_fields),
          ROOT_RULE: RULE_TEXT, ASSET: b"placeholder"}, drop=(RULE, PAK))
write("invalid-zip-compression.mod", FULL, compression=zipfile.ZIP_BZIP2)
write("unsupported-future-format.mod", but(FULL, FormatVersion="2"), drop=(RULE, PAK))
write("warning-tattoo-without-rules.mod", but(FULL, Categories="Tattoo", Characters=""), drop=(RULE,))
write("valid-props.mod", but(FULL, Categories="Prop", Characters=""), extra={RULE: PROPS_RULE_TEXT})
write("invalid-props-datatable.mod", but(FULL, Categories="Prop", Characters=""), extra={
    RULE: PROPS_RULE_TEXT, PAK: make_pak({
        ASSET: b"placeholder", "WildLifeC/Content/DataTables/Sandbox/DT_SandboxProps.uasset": b"table"})})

(HERE / "expected.tsv").write_bytes("".join(f"{n}\t{v}\n" for n, v in EXPECTED.items()).encode("utf-8"))
print(f"{len(EXPECTED)} examples written to {HERE}")
