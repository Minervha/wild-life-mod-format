"""Build the sample .mod files of Wild Life Mod Format 1 next to this script.

Structural fixtures only: the rule file and the asset are placeholders, these
mods do nothing in the game. The paks are real Unreal Engine paks (version 11,
uncompressed), written by make_pak below. Run: python build_examples.py
"""
import hashlib
import shutil
import struct
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
BUILD = "2026.03.26_Shipping_Full_Build_1"
ASSET = "WildLifeC/Content/Mods/Example/SK_Example.uasset"
PAK = "Paks/Example_P.pak"
RULE = "AutoMod/Example.txt"
ROOT_RULE = "Example.txt"  # where mods made before format 1 keep it
RULE_TEXT = "# placeholder rule file\n"
JPEG = bytes.fromhex("ffd8ffd9")  # empty JPEG, enough for a structural check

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


def make_pak(files, encrypted=False):
    """A minimal Unreal Engine pak, version 11, uncompressed, mount point ../../../.

    files: {path under the mount point: bytes}. With encrypted=True the index is
    flagged as encrypted (and left readable): enough for a structural sample.
    """
    data, encoded, offsets = b"", b"", {}
    for path, content in files.items():
        sha = hashlib.sha1(content).digest()
        header = struct.pack("<QQQI", 0, len(content), len(content), 0) + sha + struct.pack("<BI", 0, 0)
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
    index_size = len(head) + 4 + 8 + 8 + 20 + 4 + len(encoded) + 4
    fdi_offset = index_offset + index_size
    index = head + struct.pack("<IQQ", 1, fdi_offset, len(fdi)) + hashlib.sha1(fdi).digest()
    index += struct.pack("<I", len(encoded)) + encoded + struct.pack("<I", 0)
    assert len(index) == index_size
    footer = bytes(16) + bytes([1 if encrypted else 0]) + struct.pack("<IIQQ", 0x5A6F12E1, 11, index_offset, len(index))
    footer += hashlib.sha1(index).digest() + bytes(32 * 5)
    return data + index + fdi + footer


GAME_PAK = make_pak({ASSET: b"placeholder"})


def dat(fields):
    return "".join(f"{k} = {v}\n" for k, v in fields.items())


# Samples also written as plain folders under unpacked/, to be read without unzipping.
UNPACKED = {"valid-minimal.mod", "valid-full.mod", "valid-assets-only.mod"}


shutil.rmtree(HERE / "unpacked", ignore_errors=True)


def write(name, fields, extra=None, drop=()):
    entries = {"mod.dat": dat(fields), RULE: RULE_TEXT, PAK: GAME_PAK}
    entries.update(extra or {})
    for d in drop:
        entries.pop(d)
    with zipfile.ZipFile(HERE / name, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, data in entries.items():
            zf.writestr(path, data)
    if name in UNPACKED:
        for path, data in entries.items():
            target = HERE / "unpacked" / name[:-4] / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))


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
    "warning-unknown-build.mod": "valid-with-warnings",
    "valid-assets-only.mod": "valid",
    "warning-outfit-without-rules.mod": "valid-with-warnings",
    "warning-rules-at-root.mod": "valid-with-warnings",
    "warning-no-mod-id.mod": "valid-with-warnings",
    "warning-unconventional-mod-id.mod": "valid-with-warnings",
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

(HERE / "expected.tsv").write_text(
    "".join(f"{n}\t{v}\n" for n, v in EXPECTED.items()), encoding="utf-8", newline="\n")
print(f"{len(EXPECTED)} examples written to {HERE}")
