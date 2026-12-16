"""Draw the file-explorer illustrations of the documentation as SVG files.

    python docs/assets/build_illustrations.py

Each picture is a file explorer window, in the style of Windows 11, showing what
is inside a .mod. The window and every icon are drawn here from simple shapes:
no third-party artwork is embedded.
"""
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
FONT = "'Segoe UI Variable','Segoe UI',system-ui,-apple-system,sans-serif"

W = 880
TITLE_H, NAV_H, HEAD_H, ROW_H, STATUS_H = 40, 48, 34, 44, 30
COL_NAME, COL_TYPE, COL_WHAT = 24, 300, 460

# Colours of the dark file explorer.
BG, BAR, FIELD, LINE = "#202020", "#1c1c1c", "#2d2d2d", "#333333"
TEXT, SOFT, DIM = "#ffffff", "#cfcfcf", "#9a9a9a"


def icon_folder(x, y, zipped=False):
    """A yellow folder, 22 x 18. With a zip pull when it stands for an archive."""
    zipper = ""
    if zipped:
        teeth = "".join(
            f'<rect x="{x + 10 + (i % 2) * 2}" y="{y + 1 + i * 2.4:.1f}" width="2" height="1.6" fill="#5c4a1e"/>'
            for i in range(6)
        )
        zipper = teeth + f'<rect x="{x + 9.5}" y="{y + 14.5}" width="5" height="3" rx="1" fill="#5c4a1e"/>'
    return (
        f'<path d="M{x} {y + 3}a2 2 0 0 1 2-2h5.2l2.2 2.4H{x + 20}a2 2 0 0 1 2 2V{y + 16}a2 2 0 0 1-2 2H{x + 2}a2 2 0 0 1-2-2z" fill="#d99a2b"/>'
        f'<path d="M{x} {y + 7}a2 2 0 0 1 2-2h18a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H{x + 2}a2 2 0 0 1-2-2z" fill="url(#folder)"/>'
        + zipper
    )


def page(x, y, fold="#c9d1d9"):
    """A sheet of paper with a folded corner, 16 x 20."""
    return (
        f'<path d="M{x} {y + 2}a2 2 0 0 1 2-2h8l6 6v12a2 2 0 0 1-2 2H{x + 2}a2 2 0 0 1-2-2z" fill="#f4f6f8"/>'
        f'<path d="M{x + 10} {y}l6 6h-4a2 2 0 0 1-2-2z" fill="{fold}"/>'
    )


def icon_text(x, y):
    """A sheet of paper with lines of text."""
    lines = "".join(
        f'<rect x="{x + 6}" y="{y + 8 + i * 3}" width="{10 if i < 2 else 6}" height="1.4" rx=".7" fill="#7d8996"/>'
        for i in range(3)
    )
    return page(x + 3, y - 1) + lines


def icon_image(x, y):
    """A small landscape in a frame, 20 x 18."""
    return (
        f'<rect x="{x + 1}" y="{y}" width="20" height="18" rx="2.5" fill="#f4f6f8"/>'
        f'<rect x="{x + 3}" y="{y + 2}" width="16" height="14" rx="1.2" fill="#4aa3e8"/>'
        f'<circle cx="{x + 15.5}" cy="{y + 6}" r="1.8" fill="#ffd75e"/>'
        f'<path d="M{x + 3} {y + 16}v-3.5l4.5-4.5 4 4 2.5-2.2 5 5V{y + 14.8}a1.2 1.2 0 0 1-1.2 1.2z" fill="#3f9d57"/>'
    )


def icon_file(x, y):
    """A plain document with a small gear line: a data file."""
    return page(x + 3, y - 1, fold="#b6c0cb") + (
        f'<rect x="{x + 6}" y="{y + 9}" width="10" height="1.4" rx=".7" fill="#a3adb8"/>'
        f'<rect x="{x + 6}" y="{y + 12}" width="10" height="1.4" rx=".7" fill="#a3adb8"/>'
    )


ICONS = {"folder": icon_folder, "text": icon_text, "image": icon_image, "file": icon_file}


def text(x, y, value, size=13, fill=TEXT, weight=400, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}">{escape(value)}</text>'
    )


def window(title, path, rows, zipped, alt):
    """rows: (icon, name, type, what it is)."""
    height = TITLE_H + NAV_H + HEAD_H + ROW_H * len(rows) + 14 + STATUS_H
    y_nav = TITLE_H
    y_head = y_nav + NAV_H
    y_rows = y_head + HEAD_H
    y_status = height - STATUS_H
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{escape(alt)}">',
        f"<title>{escape(alt)}</title>",
        '<defs><linearGradient id="folder" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffd966"/><stop offset="1" stop-color="#f3b63a"/></linearGradient>'
        f'<clipPath id="win"><rect width="{W}" height="{height}" rx="9"/></clipPath></defs>',
        f'<g clip-path="url(#win)"><rect width="{W}" height="{height}" fill="{BG}"/>',
        # Title bar with its tab.
        f'<rect width="{W}" height="{TITLE_H}" fill="{BAR}"/>',
        f'<path d="M10 {TITLE_H}v-24a8 8 0 0 1 8-8h230a8 8 0 0 1 8 8v24z" fill="{BG}"/>',
        icon_folder(24, 14, zipped),
        text(56, 29, title, 12.5),
        f'<path d="M236 19l8 8m0-8l-8 8" stroke="{DIM}" stroke-width="1.2"/>',
        f'<path d="M272 23h10m-5-5v10" stroke="{DIM}" stroke-width="1.2"/>',
        # Window controls.
        f'<path d="M{W - 124} 21h11" stroke="{SOFT}" stroke-width="1"/>',
        f'<rect x="{W - 78}" y="15.5" width="10" height="10" rx="1.5" fill="none" stroke="{SOFT}" stroke-width="1"/>',
        f'<path d="M{W - 32} 15.5l10 10m0-10l-10 10" stroke="{SOFT}" stroke-width="1"/>',
        # Navigation bar: arrows, address, search.
        f'<path d="M30 {y_nav + 24}h-12m5-5l-5 5 5 5" fill="none" stroke="{SOFT}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<path d="M52 {y_nav + 24}h12m-5-5l5 5-5 5" fill="none" stroke="{DIM}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<path d="M92 {y_nav + 30}v-12m-5 5l5-5 5 5" fill="none" stroke="{SOFT}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<rect x="124" y="{y_nav + 8}" width="{W - 124 - 216}" height="32" rx="4" fill="{FIELD}"/>',
    ]
    x = 138
    for i, part in enumerate(path):
        last = i == len(path) - 1
        out.append(text(x, y_nav + 29, part, 12.5, TEXT if last else SOFT))
        x += int(len(part) * 7.1) + 12
        if not last:
            out.append(f'<path d="M{x} {y_nav + 20}l4 4-4 4" fill="none" stroke="{DIM}" stroke-width="1.2"/>')
            x += 16
    out += [
        f'<rect x="{W - 204}" y="{y_nav + 8}" width="188" height="32" rx="4" fill="{FIELD}"/>',
        text(W - 190, y_nav + 29, "Search", 12.5, DIM),
        f'<circle cx="{W - 36}" cy="{y_nav + 23}" r="4.5" fill="none" stroke="{DIM}" stroke-width="1.2"/>',
        f'<path d="M{W - 32.5} {y_nav + 26.5}l4 4" stroke="{DIM}" stroke-width="1.2" stroke-linecap="round"/>',
        f'<rect y="{y_head - 1}" width="{W}" height="1" fill="{LINE}"/>',
        # Column headers.
        text(COL_NAME + 32, y_head + 22, "Name", 12, SOFT),
        text(COL_TYPE, y_head + 22, "Type", 12, SOFT),
        text(COL_WHAT, y_head + 22, "What it is", 12, SOFT),
        f'<rect x="{COL_TYPE - 14}" y="{y_head + 8}" width="1" height="18" fill="{LINE}"/>',
        f'<rect x="{COL_WHAT - 14}" y="{y_head + 8}" width="1" height="18" fill="{LINE}"/>',
        f'<rect y="{y_head + HEAD_H - 1}" width="{W}" height="1" fill="{LINE}"/>',
    ]
    for i, (icon, name, kind, what) in enumerate(rows):
        y = y_rows + 6 + i * ROW_H
        out.append(ICONS[icon](COL_NAME, y + 12))
        out.append(text(COL_NAME + 32, y + 27, name, 13.5))
        out.append(text(COL_TYPE, y + 27, kind, 13, SOFT))
        out.append(text(COL_WHAT, y + 27, what, 13, SOFT))
    out += [
        f'<rect y="{y_status}" width="{W}" height="{STATUS_H}" fill="{BAR}"/>',
        text(COL_NAME, y_status + 20, f"{len(rows)} items", 12, DIM),
        "</g>",
        f'<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="9" fill="none" stroke="#3d3d3d"/>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


PICTURES = {
    "mod-structure.svg": window(
        "BlackDress.mod",
        ["Downloads", "BlackDress.mod"],
        [
            ("folder", "WildLifeC", "File folder", "The game files: models, textures, sounds"),
            ("text", "BlackDress.txt", "Text Document", 'The rules: "a new outfit for Maya"'),
            ("image", "icon.jpg", "JPG File", "The picture shown by mod managers"),
            ("file", "mod.dat", "DAT File", "The description: name, author, version"),
        ],
        zipped=True,
        alt="A file explorer window showing the content of BlackDress.mod: the WildLifeC folder, "
            "BlackDress.txt, icon.jpg and mod.dat.",
    ),
    "mod-folder.svg": window(
        "MyOutfit",
        ["Documents", "MyOutfit"],
        [
            ("folder", "WildLifeC", "File folder", "Your cooked files, at their path in the game"),
            ("text", "MyOutfit.txt", "Text Document", "Optional: the rule file"),
            ("image", "icon.jpg", "JPG File", "Optional: the picture"),
            ("file", "mod.dat", "DAT File", "The description you write"),
        ],
        zipped=False,
        alt="A file explorer window showing the folder to prepare: the WildLifeC folder, MyOutfit.txt, "
            "icon.jpg and mod.dat.",
    ),
    "mod-assets-only.svg": window(
        "CleanInterface.mod",
        ["Downloads", "CleanInterface.mod"],
        [
            ("folder", "WildLifeC", "File folder", "The game files the mod adds or replaces"),
            ("file", "mod.dat", "DAT File", "The description"),
        ],
        zipped=True,
        alt="A file explorer window showing a mod without rule file: only the WildLifeC folder and mod.dat.",
    ),
}

for name, svg in PICTURES.items():
    (HERE / name).write_text(svg, encoding="utf-8", newline="\n")
print(f"{len(PICTURES)} illustrations written to {HERE}")
