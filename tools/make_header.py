"""Build the profile header: a two-line diff hunk, light and dark variants.

Fonts (Monaspace Xenon + Neon, SIL OFL) are subset to the glyphs used and
embedded as base64 WOFF2, because GitHub serves README SVGs as images and
images can't load external fonts.

usage: uv run --with fonttools --with brotli python tools/make_header.py FONT_DIR
"""

import base64
import io
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

NAME = "Ma0x"
HUNK = "@@ -1 +1 @@"
DEL = "someone should really fix this"
ADD = "fixed it and sent the patch upstream"

W, H = 840, 236
GUTTER = 92  # old/new line-number columns
PAD = 28

THEMES = {
    "dark": dict(ink="#e6edf3", muted="#7d8590", rule="#30363d",
                 del_bg="#f8514926", del_fg="#ffa198", del_sign="#f85149",
                 add_bg="#2ea04326", add_fg="#7ee787", add_sign="#3fb950"),
    "light": dict(ink="#1f2328", muted="#656d76", rule="#d1d9e0",
                  del_bg="#ffebe9", del_fg="#82071e", del_sign="#cf222e",
                  add_bg="#dafbe1", add_fg="#116329", add_sign="#1a7f37"),
}


def font_face(path: Path, family: str, text: str) -> str:
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt"]
    font = TTFont(path)
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return (f"@font-face{{font-family:'{family}';"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")


def svg(t: dict, faces: str) -> str:
    x_code = PAD + GUTTER
    y_name = 82
    y_hunk = 122
    row_h = 40
    y_del = 136
    y_add = y_del + row_h
    del_w = 20 + len(DEL) * 12.0 + 16  # 20px Neon advance is ~12px
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ma0x: {DEL}, fixed it and sent the patch upstream">
<style>
{faces}
.name{{font:600 64px 'Xenon',ui-monospace,monospace;fill:{t['ink']};letter-spacing:-1px}}
.hunk{{font:400 15px 'Neon',ui-monospace,monospace;fill:{t['muted']}}}
.code{{font:400 20px 'Neon',ui-monospace,monospace}}
.ln{{font:400 15px 'Neon',ui-monospace,monospace;fill:{t['muted']}}}
.strike{{stroke:{t['del_sign']};stroke-width:2;stroke-dasharray:{del_w:.0f};stroke-dashoffset:{del_w:.0f};animation:strike .7s .5s ease-out forwards}}
.add{{clip-path:inset(0 100% 0 0);animation:wipe .9s 1.3s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes strike{{to{{stroke-dashoffset:0}}}}
@keyframes wipe{{to{{clip-path:inset(0 0 0 0)}}}}
@media (prefers-reduced-motion:reduce){{.strike{{animation:none;stroke-dashoffset:0}}.add{{animation:none;clip-path:none}}}}
</style>
<text class="name" x="{PAD - 3}" y="{y_name}">{NAME}</text>
<text class="hunk" x="{x_code}" y="{y_hunk}">{HUNK}</text>
<line x1="{PAD}" x2="{W - PAD}" y1="{y_hunk + 8}" y2="{y_hunk + 8}" stroke="{t['rule']}" stroke-width="1"/>
<rect x="{PAD}" y="{y_del}" width="{W - 2 * PAD}" height="{row_h}" fill="{t['del_bg']}"/>
<text class="ln" x="{PAD + 14}" y="{y_del + 26}">1</text>
<text class="code" x="{x_code}" y="{y_del + 27}"><tspan fill="{t['del_sign']}">-</tspan><tspan dx="12" fill="{t['del_fg']}">{DEL}</tspan></text>
<line class="strike" x1="{x_code + 22}" x2="{x_code + del_w}" y1="{y_del + 21.5}" y2="{y_del + 21.5}"/>
<g class="add">
<rect x="{PAD}" y="{y_add}" width="{W - 2 * PAD}" height="{row_h}" fill="{t['add_bg']}"/>
<text class="ln" x="{PAD + 54}" y="{y_add + 26}">1</text>
<text class="code" x="{x_code}" y="{y_add + 27}"><tspan fill="{t['add_sign']}">+</tspan><tspan dx="12" fill="{t['add_fg']}">{ADD}</tspan></text>
</g>
</svg>
"""


def main() -> None:
    fonts = Path(sys.argv[1])
    xenon = next(fonts.rglob("MonaspaceXenon-SemiBold.otf"))
    neon = next(fonts.rglob("MonaspaceNeon-Regular.otf"))
    faces = (font_face(xenon, "Xenon", NAME)
             + font_face(neon, "Neon", HUNK + DEL + ADD + "-+1 "))
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"header-{name}.svg").write_text(svg(theme, faces))
        print(f"assets/header-{name}.svg")


if __name__ == "__main__":
    main()
