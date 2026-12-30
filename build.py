"""Builds the animated SVG cards in assets/. Edit the text below, then run: python build.py
Needs: pip install fonttools brotli, and the Inter font files (rsms.me/inter)."""
import base64, io, math, os, random, sys
from html import escape
from fontTools import subset
from fontTools.ttLib import TTFont

FONT_DIR = os.environ.get("INTER_DIR", "/usr/share/fonts/opentype/inter")
FILES = {400: "Inter-Regular.otf", 600: "Inter-SemiBold.otf"}
FONTS = {w: TTFont(f"{FONT_DIR}/{f}") for w, f in FILES.items()}
CMAP = {w: f.getBestCmap() for w, f in FONTS.items()}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
PANEL, INK, MUTED, EDGE = "#151b23", "#f0f6fc", "#9aa5b1", "#262d37"
random.seed(7)

def width(s, size, w=400):
    f = FONTS[w]
    return sum(f["hmtx"][CMAP[w][ord(c)]][0] for c in s) * size / f["head"].unitsPerEm

def wrap(s, size, w, maxw):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if width(t, size, w) > maxw and cur:
            lines.append(cur); cur = word
        else: cur = t
    return lines + [cur]

class Svg:
    def __init__(s, w, h, title):
        s.w, s.h, s.title, s.b, s.css, s.used = w, h, title, [], [], {400: set(), 600: set()}
    def add(s, x): s.b.append(x)
    def text(s, x, y, t, size, w=400, fill=INK, anchor="start", extra=""):
        s.used[w] |= set(t)
        s.add(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(t)}</text>')
    def rect(s, x, y, w, h, r=0, fill=PANEL, extra=""):
        s.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" {extra}/>')
    def save(s, name):
        faces = ""
        for w, chars in s.used.items():
            if not chars: continue
            f = TTFont(f"{FONT_DIR}/{FILES[w]}")
            o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern"]; o.hinting = False
            sub = subset.Subsetter(o); sub.populate(text="".join(chars)); sub.subset(f)
            f.flavor = "woff2"; buf = io.BytesIO(); f.save(buf)
            faces += f"@font-face{{font-family:I;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()})}}"
        css = faces + "text{font-family:I,Inter,'Segoe UI',Helvetica,Arial,sans-serif}" + "".join(s.css)
        css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img">'
               f'<title>{escape(s.title)}</title><style>{css}</style>{"".join(s.b)}</svg>')
        open(f"{OUT}/{name}.svg", "w").write(doc)
        print(f"{name:12}{len(doc)//1024:4} KB")

def arrow(s, x, y, c=INK):
    s.add(f'<path d="M{x} {y+9}l9-9m-7 0h7v7" fill="none" stroke="{c}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')

# ---------- banner ----------
def banner():
    s = Svg(840, 250, "Pradeep Lingam Rajalingam")
    s.add('<clipPath id="c"><rect width="840" height="250" rx="12"/></clipPath>')
    s.rect(0, 0, 840, 250, 12)
    s.css.append("@keyframes p{0%,100%{opacity:1}50%{opacity:.28}}.d{animation:p 5s ease-in-out infinite}")
    s.add('<g clip-path="url(#c)" fill="#f0f6fc">')
    groups = {}
    for i in range(34):
        for j in range(25):
            x, y = 508 + i * 10 + (j % 2) * 5, 5 + j * 10
            edge = 610 + 95 * math.sin(y / 48 + .6) + 40 * math.sin(y / 19)
            v = max(0, min(1, (x - edge) / 230)); r = 3.9 * v
            if r > .45:
                groups.setdefault(int(math.hypot(x - 840, y - 125) // 26), []).append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}"/>')
    for k, dots in sorted(groups.items()):
        s.add(f'<g class="d" style="animation-delay:-{5 - k * .32:.2f}s">{"".join(dots)}</g>')
    s.add("</g>")
    s.text(38, 98, "Pradeep Lingam Rajalingam", 36, 600, extra='letter-spacing="-.8"')
    for i, l in enumerate(["MSc Cyber Security, Lancaster University.",
                           "SOC, IAM and detection engineering. I attack my own",
                           "lab, then write the rules that catch it."]):
        s.text(38, 138 + i * 27, l, 18, 400, MUTED)
    s.save("banner")

# ---------- link rows ----------
def globe(s, x, y, c):
    s.add(f'<g fill="none" stroke="{c}" stroke-width="1.5"><circle cx="{x}" cy="{y}" r="8"/><ellipse cx="{x}" cy="{y}" rx="3.6" ry="8"/><path d="M{x-8} {y}h16"/></g>')
def doc_icon(s, x, y, c):
    s.add(f'<g fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"><path d="M{x-6} {y-8}h8l4 4v12h-12z"/><path d="M{x-3} {y}h6m-6 4h6"/></g>')

def row(name, title, sub, tile, icon):
    s = Svg(840, 74, title)
    s.rect(0, 0, 840, 66, 10); s.rect(16, 15, 36, 36, 8, tile)
    icon(s, 34, 33, "#11151b")
    s.text(68, 30, title, 16, 600); s.text(68, 50, sub, 13.5, 400, MUTED)
    arrow(s, 804, 28); s.save(name)

# ---------- featured ----------
def featured():
    s = Svg(840, 398, "homelab-soc-iam")
    s.rect(0, 0, 840, 398, 12)
    s.add('<clipPath id="c"><rect x="8" y="8" width="824" height="298" rx="8"/></clipPath><g clip-path="url(#c)">')
    s.rect(8, 8, 824, 298, 0, "#ff6b35")
    s.rect(78, 30, 690, 300, 14, "#ffc3a8", 'transform="rotate(-1.4 420 180)"')
    s.rect(64, 44, 712, 300, 14, "#fffdf9")
    s.add('<path d="M536 44v262" stroke="#ece5dc"/>')
    lines = ["An Active Directory lab I built, broke into", "and defended. Password spray, Kerberoast,",
             "credential reuse. Then the logs, and the", "Wazuh rules that now catch it."]
    T = 14
    for i in range(6): s.add(f'<path d="M96 {104+i*38}h410" stroke="#ece5dc"/>')
    s.add('<clipPath id="tc"><rect x="90" y="60" width="440" height="246"/></clipPath><g clip-path="url(#tc)">')
    for i, l in enumerate(lines):
        y = 92 + i * 38; w = width(l, 19.5, 600)
        s.text(96, y, l, 19.5, 600, "#17130f")
        a, b = 3 + i * 9, 3 + (i + 1) * 9
        n = len(l)
        s.css.append(f"@keyframes t{i}{{0%{{transform:translateX(0);opacity:1}}{a}%{{transform:translateX(0);opacity:1;animation-timing-function:steps({n})}}{b}%{{transform:translateX({w+6:.0f}px);opacity:1}}{b+.1:.1f}%,100%{{transform:translateX({w+6:.0f}px);opacity:0}}}}"
                     f".t{i}{{opacity:0;animation:t{i} {T}s infinite}}")
        s.rect(94, y - 20, 418, 29, 0, "#fffdf9", f'class="t{i}"')
    s.add("</g>")
    s.text(560, 82, "Built with", 14, 400, "#6f675f")
    chips = ["Wazuh", "pfSense", "PowerShell", "Kali"]
    s.css.append("@keyframes h{0%,24%{opacity:1}25%,100%{opacity:0}}.h{opacity:0;animation:h 8s infinite}")
    for i, c in enumerate(chips):
        x, y = 560 + (i % 2) * 98, 96 + (i // 2) * 40
        s.rect(x, y, 92, 33, 7, "#f4eee7")
        s.rect(x, y, 92, 33, 7, "#ffc3a8", f'class="h" style="animation-delay:{i*2}s"')
        s.text(x + 46, y + 21, c, 13, 600, "#17130f", "middle")
    s.rect(560, 182, 190, 40, 8, "#17130f"); s.text(655, 207, "Open the lab", 14, 600, "#fffdf9", "middle")
    s.text(560, 252, "CIS benchmark, DC01", 13, 400, "#6f675f")
    s.text(560, 280, "28% to 60%", 19, 600, "#17130f")
    s.add("</g>")
    s.rect(20, 320, 26, 26, 6, "#2f74c0"); s.add('<path d="M27 327l6 6-6 6m8 0h6" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    s.text(58, 340, "homelab-soc-iam", 20, 600)
    s.text(786, 339, "View on GitHub", 14.5, 600, INK, "end"); arrow(s, 798, 329)
    s.text(20, 374, "Self-built SOC and IAM lab: segmented network, hardened domain, SIEM and custom detections.", 15, 400, MUTED)
    s.save("homelab")

# ---------- grid cards ----------
def card(name, title, desc, cover, bg, dot, cta="View on GitHub"):
    s = Svg(412, 446, title)
    s.rect(0, 0, 412, 392, 12); s.rect(0, 398, 412, 48, 10)
    s.add('<clipPath id="c"><rect x="8" y="8" width="396" height="258" rx="8"/></clipPath><g clip-path="url(#c)">')
    s.rect(8, 8, 396, 258, 0, bg); cover(s); s.add("</g>")
    s.add(f'<circle cx="27" cy="294" r="7" fill="{dot}"/>')
    s.text(44, 301, title, 20, 600)
    ls = wrap(desc, 15, 400, 374); assert len(ls) <= 3, (name, ls)
    for i, l in enumerate(ls): s.text(20, 329 + i * 22, l, 15, 400, MUTED)
    w = width(cta, 15, 600)
    s.text(196, 427, cta, 15, 600, INK, "middle"); arrow(s, round(196 + w / 2 + 10), 417)
    s.save(name)

def c_ephemera(s):
    lines = ["Encrypted today, with", "tomorrow's quantum", "computers in mind."]
    words = [(i, w) for i, l in enumerate(lines) for w in l.split()]
    x, last = 32, 0
    s.css.append("".join(f"@keyframes w{k}{{0%,{4+k*5}%{{opacity:.38}}{8+k*5}%,94%{{opacity:1}}100%{{opacity:.38}}}}.w{k}{{animation:w{k} 9s infinite}}" for k in range(len(words))))
    for k, (i, w) in enumerate(words):
        if i != last: x, last = 32, i
        s.text(x, 60 + i * 35, w, 26, 600, "#fff", extra=f'class="w{k}" letter-spacing="-.4"')
        x += width(w + " ", 26, 600) - .4 * (len(w) + 1)
    s.css.append("@keyframes v{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.35)}}.v{transform-box:fill-box;transform-origin:center;animation:v 1.6s ease-in-out infinite}")
    for i in range(44):
        h = 10 + 44 * abs(math.sin(i * .55) * math.cos(i * .21 + .4)) + random.random() * 9
        s.rect(32 + i * 8, 208 - h / 2, 4, h, 2, "#e6f27a", f'class="v" style="animation-delay:-{random.random()*1.6:.2f}s"')

def c_results(s):
    rows = [("1,753 findings to 1", "patched, critical and high to zero", '<path d="M0-9l8 3v6c0 5-4 8-8 10-4-2-8-5-8-10v-6z"/><path d="M-3.5 0l2.5 3 5-6"/>', "#1a7f4b"),
            ("5 custom Wazuh rules", "spray, breach, roast, honey account", '<circle r="8"/><circle r="3"/><path d="M0-11v4m0 14v4m-11-11h4m14 0h4"/>', "#4a35d4"),
            ("28% to 60% CIS score", "on the domain controller", '<path d="M0 9v-17m-6 6l6-6 6 6"/>', "#c2410c")]
    for i, (a, b, ic, c) in enumerate(rows):
        y = 28 + i * 74
        s.css.append(f"@keyframes r{i}{{0%,{2+i*7}%{{opacity:0;transform:translateY(12px)}}{7+i*7}%,95%{{opacity:1;transform:none}}100%{{opacity:0}}}}.r{i}{{animation:r{i} 10s ease-out infinite}}")
        s.add(f'<g class="r{i}">'); s.rect(42, y, 328, 64, 10, "#fffdf9")
        s.add(f'<g transform="translate(72 {y+32})" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ic}</g>')
        s.text(100, y + 28, a, 18, 600, "#17130f"); s.text(100, y + 48, b, 13.5, 400, "#6f675f"); s.add("</g>")

GLYPH = {"R":"11110 10001 10001 11110 10100 10010 10001","S":"01111 10000 10000 01110 00001 00001 11110",
 "K":"10001 10010 10100 11000 10100 10010 10001","E":"11111 10000 10000 11110 10000 10000 11111",
 "Y":"10001 10001 01010 00100 00100 00100 00100","G":"01110 10001 10000 10111 10001 10001 01110",
 "N":"10001 11001 10101 10011 10001 10001 10001"," ":"00000 "*7}
def c_rss(s):
    p = 5.6
    s.add(f'<pattern id="g" width="{p*2}" height="{p*2}" patternUnits="userSpaceOnUse"><path d="M0 0h{p*2}M0 0v{p*2}" stroke="#23262b" fill="none"/></pattern>')
    s.rect(8, 8, 396, 258, 0, "url(#g)")
    groups = [[] for _ in range(14)]
    for li, word in enumerate(["RSS KEY", "GEN"]):
        q = 8.2; x0 = 206 - (len(word) * 6 - 1) * q / 2; y0 = 40 + li * 74
        for k, ch in enumerate(word):
            for r, bits in enumerate(GLYPH[ch].split()):
                for c, b in enumerate(bits):
                    if b == "1": random.choice(groups).append(f'<rect x="{x0+(k*6+c)*q:.1f}" y="{y0+r*q:.1f}" width="6.6" height="6.6" rx="1.4"/>')
    for g, cells in enumerate(groups):
        dx, dy, d = random.randint(-46, 46), random.randint(-34, 34), g * 1.1
        s.css.append(f"@keyframes m{g}{{0%{{transform:translate({dx}px,{dy}px);opacity:.3}}{6+d:.1f}%{{transform:translate({dx/2:.0f}px,{dy/2:.0f}px);opacity:.5}}{16+d:.1f}%,92%{{transform:none;opacity:1}}100%{{transform:translate({dx}px,{dy}px);opacity:.3}}}}.m{g}{{animation:m{g} 9s ease-in-out infinite}}")
        s.add(f'<g class="m{g}" fill="#f4f4f0">{"".join(cells)}</g>')
    s.rect(30, 204, 352, 44, 8, "#0b0c0e", 'stroke="#33373d"')
    s.text(44, 231, "signal, quantise, reconcile, hash", 14, 400, "#b4bbc4")
    s.rect(312, 211, 62, 30, 6, "#fff"); s.text(343, 231, "Key", 14, 600, "#11151b", "middle")

def c_anomaly(s):
    cx, cy = 206, 137
    cols = ["#ff9ac1", "#ffffff", "#ff8f7a", "#ffb347", "#ffd23f", "#9cc2ff", "#ff9ac1", "#ffd23f"]
    s.css.append("@keyframes o{0%,100%{opacity:1}50%{opacity:.55}}.o{animation:o 3s ease-in-out infinite}")
    for i in range(8):
        a = math.radians(-90 + i * 45 + 22.5); x, y = cx + 158 * math.cos(a), cy + 96 * math.sin(a)
        s.add(f'<path d="M{cx} {cy}L{x:.0f} {y:.0f}" stroke="#7cc79d" stroke-width="1.4"/>')
        s.css.append(f"@keyframes k{i}{{0%{{transform:translate({x-cx:.0f}px,{y-cy:.0f}px);opacity:0}}12%{{opacity:1}}80%,100%{{transform:none;opacity:0}}}}.k{i}{{opacity:0;animation:k{i} 2.8s linear infinite;animation-delay:-{i*.61:.2f}s}}")
        s.add(f'<circle class="k{i}" cx="{cx}" cy="{cy}" r="4" fill="{cols[i]}"/>')
        s.add(f'<circle class="o" style="animation-delay:-{i*.4:.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{cols[i]}"/>')
    s.rect(cx - 82, cy - 23, 164, 46, 23, "#fff"); s.text(cx, cy + 7, "VAE scoring", 19, 600, "#11151b", "middle")
    s.rect(24, 24, 96, 28, 7, "#ffd23f"); s.text(72, 43, "8 workers", 14, 600, "#11151b", "middle")

os.makedirs(OUT, exist_ok=True)
banner()
row("portfolio", "pradeep-lingam.higgsfield.app", "Visit my portfolio", "#ffffff", globe)
featured()
card("ephemera", "ephemera", "End-to-end encrypted 1:1 messenger in Rust. Hybrid post-quantum handshake, Double Ratchet and sealed sender.", c_ephemera, "#4a2fd6", "#dea584")
card("results", "Lab results", "What the home lab measured, with the scripts, scans and screenshots behind each number.", c_results, "#ffc233", "#ffc233", "See the evidence")
card("rss", "RSS_KEY_GENERATION", "Two radios agree on a secret key from the signal strength they both measure. Full pipeline in Python.", c_rss, "#101113", "#3572a5")
card("anomaly", "anomaly-detection", "Network anomaly detection with a variational autoencoder, Dask workers and a live FastAPI dashboard.", c_anomaly, "#0f7a4a", "#3572a5")
row("w-attack", "Attacking and investigating my own domain", "Password spray to credential reuse, then the KQL and the detections", "#ff8a5c", doc_icon)
row("w-cis", "CIS hardening a domain controller", "Scan, script, rescan, and the GPO that silently undid my policy", "#ffc233", doc_icon)
row("w-threat", "ephemera threat model", "What it protects, from whom, and what it doesn't", "#a99bff", doc_icon)
