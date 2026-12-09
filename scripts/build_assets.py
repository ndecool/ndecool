#!/usr/bin/env python3
"""Generate the profile SVGs (banner, pillars) in LimOps brand colors.

Text is converted to outlines with Inkscape so the SVGs render with the
brand fonts (DM Sans, Lexend) on GitHub, which loads no web fonts in <img>.
Requires: inkscape, and the DM Sans + Lexend fonts installed locally.
Run: python3 scripts/build_assets.py
"""

import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

# Brandboard LimOps
DARK = "#001A13"
CASTLETON = "#005842"
DARTMOUTH = "#006B50"
FLASH = "#ECF0EF"
WHITE = "#FFFFFF"
LIME = "#D1F843"
GREEN_YELLOW = "#B0F843"

TITLE = "DM Sans"
BODY = "Lexend"

# Material icons (Apache-2.0), 24x24 viewBox
ICON_VOICE = "M7 18h2V6H7v12zm4 4h2V2h-2v20zm-8-8h2v-4H3v4zm12 4h2V6h-2v12zm4-8v4h2v-4h-2z"
ICON_WIFI = (
    "M1 9l2 2c4.97-4.97 13.03-4.97 18 0l2-2C16.93 2.93 7.08 2.93 1 9zm8 8l3 3 3-3"
    "c-1.65-1.66-4.34-1.66-6 0zm-4-4l2 2c2.76-2.76 7.24-2.76 10 0l2-2C15.14 9.14 8.87 9.14 5 13z"
)
ICON_PHONE = (
    "M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 "
    "3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 "
    ".45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"
)


def brand_paths(name: str) -> tuple[str, str]:
    """Return (viewBox, path data joined) of a brand SVG, fill stripped."""
    src = (ASSETS / "brand" / name).read_text()
    view_box = re.search(r'viewBox="([^"]+)"', src).group(1)
    ds = re.findall(r'<path[^>]*\sd="([^"]+)"', src)
    return view_box, " ".join(ds)


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Texts:
    """Collect text runs, then outline them all in one Inkscape pass."""

    def __init__(self) -> None:
        self.items: list[tuple[str, str]] = []

    def add(self, text, x, y, *, family, size, weight=400, fill=WHITE, anchor="start", spacing=0) -> str:
        tid = f"t{len(self.items)}"
        self.items.append((
            tid,
            f'<text id="{tid}" x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'letter-spacing="{spacing}">{esc(text)}</text>',
        ))
        return f"@@{tid}@@"

    def outline(self, svg: str) -> str:
        source = f'<svg xmlns="{SVG_NS}" width="2000" height="2000">{"".join(t for _, t in self.items)}</svg>'
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp, "in.svg"), Path(tmp, "out.svg")
            src.write_text(source)
            subprocess.run(
                ["inkscape", "--export-text-to-path", "--export-plain-svg",
                 f"--export-filename={out}", str(src)],
                check=True, capture_output=True,
            )
            tree = ET.parse(out)
        by_id = {el.get("id"): el for el in tree.iter() if el.get("id")}
        for tid, _ in self.items:
            group = by_id[tid]
            for el in group.iter():
                el.attrib.pop("id", None)
                el.attrib.pop("aria-label", None)
            group.attrib.pop("style", None)
            fill = re.search(r'fill="([^"]+)"', dict(self.items)[tid]).group(1)
            group.set("fill", fill)
            markup = ET.tostring(group, encoding="unicode")
            markup = re.sub(r'\sstyle="[^"]*"', "", markup)
            svg = svg.replace(f"@@{tid}@@", markup)
        return svg


def banner() -> str:
    w, h = 1280, 400
    t = Texts()
    logo_vb, logo_d = brand_paths("logo-limops-white.svg")
    picto_vb, picto_d = brand_paths("picto-limops-lime.svg")

    # Voice waveform: bar heights, animated with staggered delays
    heights = [18, 34, 56, 40, 74, 98, 64, 110, 82, 46, 92, 120, 70, 100, 58, 84, 42, 66, 30, 48, 22, 36, 16]
    bars = []
    for i, bh in enumerate(heights):
        x = 668 + i * 12
        bars.append(
            f'<rect class="bar" x="{x}" y="{200 - bh / 2}" width="6" height="{bh}" rx="3" '
            f'style="animation-delay:{-(i * 0.13) % 1.6:.2f}s"/>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="title">
<title id="title">Nathan DECOOL, CEO LimOps : connectivité et agents vocaux IA</title>
<style>
.bar{{fill:{LIME};transform-box:fill-box;transform-origin:center;animation:talk 1.6s ease-in-out infinite}}
@keyframes talk{{0%,100%{{transform:scaleY(.35)}}50%{{transform:scaleY(1)}}}}
.drift{{animation:drift 14s ease-in-out infinite alternate}}
@keyframes drift{{from{{transform:translateX(0)}}to{{transform:translateX(-24px)}}}}
@media (prefers-reduced-motion:reduce){{.bar,.drift{{animation:none}}}}
</style>
<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="24"/></clipPath></defs>
<g clip-path="url(#card)">
<rect width="{w}" height="{h}" fill="{DARK}"/>
<g class="drift" fill="none" stroke-linecap="round">
<path d="M-80 470 C 140 420 300 250 560 230 S 930 360 1120 150 S 1300 -20 1380 -40" stroke="{CASTLETON}" stroke-width="120" opacity=".55"/>
<path d="M260 -60 C 380 40 470 110 640 70 S 860 -10 980 -70" stroke="{DARTMOUTH}" stroke-width="70" opacity=".35"/>
</g>
<svg x="1010" y="58" width="226" height="300" viewBox="{picto_vb}"><path d="{picto_d}" fill="{LIME}"/></svg>
<svg x="72" y="56" width="156" height="45" viewBox="{logo_vb}"><path d="{logo_d}" fill="{WHITE}"/></svg>
{t.add("Nathan DECOOL", 70, 212, family=TITLE, size=68, weight=700, fill=WHITE, spacing=-1)}
{t.add("CEO · LimOps", 72, 260, family=BODY, size=28, weight=500, fill=LIME)}
{t.add("Connectivité & agents vocaux IA  ·  Connectivity & AI voice agents", 72, 318, family=BODY, size=20, weight=300, fill=FLASH)}
<rect x="72" y="282" width="64" height="4" rx="2" fill="{GREEN_YELLOW}"/>
<g>{"".join(bars)}</g>
</g>
</svg>
'''
    return t.outline(svg)


def pillars() -> str:
    w, h = 1280, 520
    t = Texts()
    cards = [
        (ICON_VOICE, "Agents vocaux IA", "AI voice agents",
         ["24/7 · 50+ langues / languages", "CRM · PMS · agenda / calendar", "Accueil & RDV / Front desk & bookings"]),
        (ICON_WIFI, "Fibre & Wi-Fi", "Fiber & multi-tenant Wi-Fi",
         ["Jusqu'à / up to 10 Gbit/s", "Wi-Fi par logement / Per-unit Wi-Fi", "Lien de secours / Backup link"]),
        (ICON_PHONE, "Téléphonie VoIP", "Cloud telephony",
         ["Standard cloud / Cloud PBX", "Fixes & softphone / Desk & softphone", "Portabilité offerte / Free porting"]),
    ]
    card_w, gap = 406, 31
    parts = []
    for i, (icon, fr, en, bullets) in enumerate(cards):
        x = i * (card_w + gap)
        parts.append(f'<rect x="{x + 1}" y="1" width="{card_w - 2}" height="298" rx="20" fill="{DARK}" stroke="{DARTMOUTH}" stroke-width="2"/>')
        parts.append(f'<circle cx="{x + 64}" cy="64" r="32" fill="{LIME}"/>')
        parts.append(f'<svg x="{x + 46}" y="46" width="36" height="36" viewBox="0 0 24 24"><path d="{icon}" fill="{DARK}"/></svg>')
        parts.append(t.add(fr, x + 32, 142, family=TITLE, size=30, weight=700, fill=WHITE))
        parts.append(t.add(en, x + 32, 172, family=BODY, size=16, weight=400, fill=GREEN_YELLOW))
        for j, line in enumerate(bullets):
            y = 214 + j * 30
            parts.append(f'<rect x="{x + 32}" y="{y - 9}" width="8" height="8" rx="2" fill="{LIME}"/>')
            parts.append(t.add(line, x + 50, y, family=BODY, size=15, weight=300, fill=FLASH))

    stats = [
        ("100G", "Capacité réseau", "Network capacity"),
        ("99,9 %", "Disponibilité", "Uptime"),
        ("24/7", "Supervision proactive", "Proactive monitoring"),
        ("< 2 h", "Intervention", "On-site response"),
        ("98", "Partenaires locaux", "Local partners"),
    ]
    parts.append(f'<rect x="0" y="330" width="{w}" height="190" rx="20" fill="{LIME}"/>')
    col = w / len(stats)
    for i, (num, fr, en) in enumerate(stats):
        cx = col * i + col / 2
        if i:
            parts.append(f'<rect x="{col * i - 1}" y="370" width="2" height="110" fill="{GREEN_YELLOW}"/>')
        parts.append(t.add(num, cx, 418, family=TITLE, size=48, weight=700, fill=DARK, anchor="middle"))
        parts.append(t.add(fr, cx, 452, family=BODY, size=16, weight=500, fill=CASTLETON, anchor="middle"))
        parts.append(t.add(en, cx, 476, family=BODY, size=14, weight=300, fill=CASTLETON, anchor="middle"))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="title">
<title id="title">LimOps : agents vocaux IA, fibre et Wi-Fi, téléphonie VoIP</title>
{"".join(parts)}
</svg>
'''
    return t.outline(svg)


if __name__ == "__main__":
    (ASSETS / "banner.svg").write_text(banner())
    (ASSETS / "pillars.svg").write_text(pillars())
    print("assets/banner.svg, assets/pillars.svg")
