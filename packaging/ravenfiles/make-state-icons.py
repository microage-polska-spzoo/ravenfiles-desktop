#!/usr/bin/env python3
"""Generuje ikony stanu (zasobnik, okno) z logo DeskRaven i znaczkiem stanu: make-state-icons.py KATALOG_IKON KATALOG_WYJSCIOWY"""
import base64, pathlib, sys
icons, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
png = base64.b64encode((icons / "ravenfiles-512.png").read_bytes()).decode()
W = "#ffffff"
# znaczek w prawym dolnym rogu: kolor tła i symbol (współrzędne w siatce 512x512, środek znaczka 372,372)
BADGES = {
    "state-ok": ("#2fb344", f'<path d="M318 376l36 36 70-76" fill="none" stroke="{W}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>'),
    "state-sync": ("#257de0", f'<path d="M326 360a50 50 0 0 1 86-14M418 384a50 50 0 0 1-86 14" fill="none" stroke="{W}" stroke-width="24" stroke-linecap="round"/><path d="M416 322v34h-34zM328 422v-34h34z" fill="{W}"/>'),
    "state-pause": ("#7b8794", f'<rect x="338" y="332" width="22" height="80" rx="6" fill="{W}"/><rect x="384" y="332" width="22" height="80" rx="6" fill="{W}"/>'),
    "state-warning": ("#f0a000", f'<rect x="361" y="320" width="24" height="56" rx="10" fill="{W}"/><circle cx="373" cy="406" r="14" fill="{W}"/>'),
    "state-error": ("#d93025", f'<path d="M338 338l70 70M408 338l-70 70" stroke="{W}" stroke-width="28" stroke-linecap="round"/>'),
    "state-offline": ("#7b8794", f'<rect x="330" y="364" width="84" height="26" rx="13" fill="{W}"/>'),
}
for name, (color, glyph) in BADGES.items():
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="512" height="512" viewBox="0 0 512 512">'
           f'<image width="512" height="512" xlink:href="data:image/png;base64,{png}"/>'
           f'<circle cx="372" cy="372" r="128" fill="{W}"/><circle cx="372" cy="372" r="112" fill="{color}"/>{glyph}</svg>')
    (out / f"{name}.svg").write_text(svg)
print("ikony stanu:", ", ".join(BADGES))
