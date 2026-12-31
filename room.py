"""Draws the pixel home lab at the top of the README. Standard library only.

  python room.py out.svg                 live weather, commits and languages
  python room.py out.svg --demo rain     no network, sample data (clear, cloudy, rain, snow, fog, storm, night)
"""
import json, os, random, sys, textwrap, urllib.request
from html import escape

USER, NAME, CITY = "pradeep-lingam-123", "PRADEEP", "Lancaster"
LAT, LON = 54.0466, -2.8007
SKIP = {USER}                      # don't show this repo's own commits
LANG = {"Rust": "#dea584", "Python": "#4b8bbe", "PowerShell": "#5b7fd1", "HTML": "#e34c26",
        "JavaScript": "#f1e05a", "CSS": "#8a63c9", "Shell": "#89e051", "C": "#9aa0a6", "Go": "#00add8"}

def get(url):
    h = {"User-Agent": USER}
    if "api.github.com" in url and os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.load(r)

def live():
    w = get(f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}&current=weather_code,is_day")["current"]
    c = w["weather_code"]
    sky = ("clear" if c <= 1 else "cloudy" if c <= 3 else "fog" if c <= 48 else
           "snow" if 71 <= c <= 77 or c in (85, 86) else "storm" if c >= 95 else "rain")
    api, commits, langs = "https://api.github.com", [], {}
    for r in get(f"{api}/users/{USER}/repos?per_page=100"):
        if r["fork"] or r["name"] in SKIP: continue
        for x in get(f"{api}/repos/{USER}/{r['name']}/commits?per_page=8"):
            msg = x["commit"]["message"].split("\n")[0].strip()
            if len(x["parents"]) < 2: commits.append((x["commit"]["author"]["date"], r["name"], msg))
        for k, v in get(r["languages_url"]).items(): langs[k] = langs.get(k, 0) + v
    commits = [(r, m) for _, r, m in sorted(commits, reverse=True)[:8]]
    return sky, bool(w["is_day"]), commits, sorted(langs, key=langs.get, reverse=True)[:7]

def demo(kind):
    commits = [("anomaly-detection", "Update README and install list"),
               ("anomaly-detection", "Rework detection and add 5G-NIDD evaluation"),
               ("homelab-soc-iam", "Phase 4: svc-sql honey account rules"),
               ("homelab-soc-iam", "Phase 4: password spray detection rules"),
               ("homelab-soc-iam", "Phase 4: document Kerberoasting detection"),
               ("ephemera", "Update serde_json to 1.0.157"),
               ("ephemera", "Landing page and a restyled client"),
               ("ephemera", "Audit fixes: attachment types")]
    return ("clear" if kind == "night" else kind), kind != "night", commits, ["Rust", "Python", "JavaScript", "PowerShell", "HTML", "CSS"]

# ---------- drawing, on a grid of 5px squares (168 x 84) ----------
G, out, css = 5, [], []
def px(x, y, w, h, c, extra=""):
    out.append(f'<rect x="{x*G:g}" y="{y*G:g}" width="{w*G:g}" height="{h*G:g}" fill="{c}" {extra}/>')
def art(x, y, rows, pal, s=1):
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            k = i
            while k < len(row) and row[k] == row[i]: k += 1
            if row[i] in pal: px(x + i * s, y + j * s, (k - i) * s, s, pal[row[i]])
            i = k
GLYPH = {"P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
         "A": "01110 10001 10001 11111 10001 10001 10001", "D": "11110 10001 10001 10001 10001 10001 11110",
         "E": "11111 10000 10000 11110 10000 10000 11111"}

def cloud(x, y, c, dur, n):
    css.append(f"@keyframes c{n}{{from{{transform:translateX(-90px)}}to{{transform:translateX(230px)}}}}.c{n}{{animation:c{n} {dur}s linear infinite;animation-delay:-{dur*.4:.0f}s}}")
    out.append(f'<g class="c{n}">'); px(x + 3, y, 6, 2, c); px(x, y + 2, 13, 3, c); out.append("</g>")

def window(sky, day):
    x, y, w, h = 9, 9, 34, 26
    bg = {"clear": "#6fb7f5", "cloudy": "#9db4c8", "rain": "#6d8196", "snow": "#b9c8d6", "fog": "#aab4bc", "storm": "#4b5768"}[sky] if day else \
         {"clear": "#0a1a3d", "cloudy": "#141f36", "rain": "#101a2c", "snow": "#1d2940", "fog": "#2a323d", "storm": "#0c1322"}[sky]
    out.append(f'<clipPath id="win"><rect x="{x*G}" y="{y*G}" width="{w*G}" height="{h*G}"/></clipPath><g clip-path="url(#win)">')
    px(x, y, w, h, bg)
    if not day and sky in ("clear", "cloudy"):
        for i in range(12):
            px(x + random.randint(1, w - 2), y + random.randint(1, h - 9), .7, .7, "#fff", f'class="tw" style="animation-delay:-{i*.7:.1f}s"')
    if sky in ("clear", "cloudy"):
        if day: art(x + 23, y + 3, [".####.", "######", "######", "######", "######", ".####."], {"#": "#ffd23f"})
        else: art(x + 24, y + 3, ["..##.", ".##..", ".##..", ".##..", "..##."], {"#": "#f4ecd0"})
    cc = ("#ffffff" if sky in ("clear", "snow") else "#dbe3ea" if sky != "storm" else "#77828f") if day else "#33425e"
    if sky != "fog": cloud(x, y + 5, cc, 46, 0)
    if sky != "clear" and sky != "fog": cloud(x, y + 2, cc, 34, 1); cloud(x, y + 11, cc, 58, 2)
    # castle hill skyline
    art(x, y + 18, ["........#.#.#...............",
                    "........#####.....#.#.......",
                    "....#.#.#####.#.#.###.......",
                    "....#################.......",
                    "..#####################.....",
                    "############################"], {"#": "#24324a" if day else "#0b1220"}, 34 / 28)
    px(x, y + 25, w, 2, "#24324a" if day else "#0b1220")
    if not day:
        for a, b in ((11, 22), (15, 23), (22, 22.4)): px(x + a, y + b, .8, 1, "#ffcf6b", 'class="tw"')
    if sky in ("rain", "storm", "snow"):
        d, size = (1, (.4, 2)) if sky != "snow" else (6, (.9, .9))
        for i in range(34 if sky != "snow" else 24):
            px(x + random.random() * w, y - 3, *size, "#cfe6ff" if sky != "snow" else "#fff", f'class="fall" style="animation-duration:{d*(.8+random.random()*.5):.2f}s;animation-delay:-{random.random()*6:.2f}s"')
    if sky == "storm": px(x, y, w, h, "#eef4ff", 'class="flash"')
    if sky == "fog":
        for i in range(4): px(x - 4, y + 3 + i * 6, w + 8, 3, "#dfe5ea" if day else "#46515f", f'opacity=".5" class="drift" style="animation-delay:-{i*3}s"')
    out.append("</g>")
    F = "#10141c"
    for r in ((x-2, y-2, w+4, 2), (x-2, y+h, w+4, 2), (x-2, y, 2, h), (x+w, y, 2, h), (x+w/2-.75, y, 1.5, h), (x, y+h/2-.75, w, 1.5)): px(*r, F)
    px(x - 4, y + h + 2, w + 8, 2, "#7a4b2a")

def room(sky, day, commits, langs):
    random.seed(4)
    W, H = 168, 84
    px(0, 0, W, 66, "#1c2130")
    for i in range(0, W, 12): px(i, 0, 6, 66, "#1f2536")
    px(0, 66, W, 18, "#3b2720"); px(0, 66, W, 1, "#54382c")
    for a, b, c in ((6, 71, 40), (60, 71, 52), (124, 71, 34), (24, 77, 50), (90, 77, 46)): px(a, b, c, .6, "#2e1e19")
    window(sky, day)
    # name sign
    s = .9; n = len(NAME); sw = (n * 6 - 1) * s; sx = 76 - sw / 2
    px(sx - 2, 5, sw + 4, 7 * s + 4, "#0f131b"); px(sx - 2, 4.4, sw + 4, 7 * s + 4, "#f2e8d0")
    for k, ch in enumerate(NAME): art(sx + k * 6 * s, 6.4, GLYPH[ch].split(), {"1": "#2a1d14"}, s)
    # bookshelf, one book per language
    px(105, 22, 25, 1.6, "#7a4b2a"); px(108, 23.6, 1.5, 2, "#5c371f"); px(125.5, 23.6, 1.5, 2, "#5c371f")
    bx = 107
    for i, l in enumerate(langs):
        h = 8 + (i * 5) % 4; c = LANG.get(l, "#8b949e")
        out.append(f"<g><title>{escape(l)}</title>"); px(bx, 22 - h, 2.4, h, c); px(bx, 22 - h + 1.5, 2.4, .7, "#ffffff", 'opacity=".45"'); out.append("</g>"); bx += 2.9
    # desk
    px(48, 53, 74, 2.4, "#8a5630"); px(48, 55.4, 74, 1, "#5c371f")
    for a in (51, 116): px(a, 56.4, 3, 11, "#6b4226")
    # main monitor
    mx, my, mw, mh = 53, 22, 46, 26
    px(mx - 1.5, my - 1.5, mw + 3, mh + 3, "#39414f"); px(mx, my, mw, mh, "#07101f")
    px(mx + mw / 2 - 3, my + mh + 1.5, 6, 2.5, "#2b3240"); px(mx + mw / 2 - 8, my + mh + 4, 16, 1, "#39414f")
    lines = [("$ git log", "#e6edf3")]
    for r, m in commits:
        parts = textwrap.wrap(m, 31)
        if len(parts) > 2: parts = [parts[0], parts[1][:30] + "…"]
        lines += [(r, "#6e8bb0")] + [(p, "#7ee787") for p in parts]
    lh = 15; tot = lh * len(lines)
    css.append(f"@keyframes scr{{to{{transform:translateY(-{tot}px)}}}}.scr{{animation:scr {len(lines)*1.6:.0f}s linear infinite}}")
    out.append(f'<clipPath id="mon"><rect x="{mx*G+7}" y="{my*G+4}" width="{mw*G-14}" height="{mh*G-8}"/></clipPath><g clip-path="url(#mon)"><g class="scr">')
    for i, (t, c) in enumerate(lines * 2 + lines[:1]):
        out.append(f'<text x="{mx*G+8}" y="{my*G+16+i*lh}" fill="{c}">{escape(t)}</text>')
    out.append("</g></g>")
    # second monitor: alert view
    ax, ay = 103, 34
    px(ax - 1, ay - 1, 17, 14, "#39414f"); px(ax, ay, 15, 12, "#0b1526"); px(ax + 5, ay + 13, 5, 5, "#2b3240"); px(ax + 3, ay + 18, 9, 1, "#39414f")
    for i, h in enumerate((2, 3, 2, 4, 3, 8, 5, 3)):
        px(ax + 1.4 + i * 1.6, ay + 11 - h, 1, h, "#ff6b5e" if i == 5 else "#4aa8ff", 'class="led"' if i == 5 else "")
    px(ax + 1.2, ay + 1.2, 1.6, 1.6, "#ff6b5e", 'class="led"'); px(ax + 3.6, ay + 1.6, 7, .8, "#7d8794")
    # keyboard and mug
    px(66, 51.8, 18, 1.2, "#4a5362"); px(91, 49, 4, 4, "#e9e2d2"); px(95, 50, 1.3, 2, "#e9e2d2")
    for i in range(3): px(91.6 + i * 1.1, 45.5, .7, 2, "#aab2bd", f'class="steam" style="animation-delay:-{i*.9}s"')
    # chair
    for r in ((70, 57, 15, 9), (68, 66, 19, 2.4), (76.4, 68.4, 2.2, 6), (70, 74, 15, 1.4)): px(*r, "#2a313c")
    px(71, 58, 13, 1, "#39424f")
    # plant
    art(17, 46, ["....GG.....", "....GG..GG.", ".GG.GG..GG.", ".GG.GGGGGG.", ".GGGGG.....", "....GG.....", "....GG....."], {"G": "#2ea043"})
    px(17.5, 53, 9, 2, "#c2643a"); px(18.5, 55, 7, 11, "#a9532e")
    # server rack
    rx, ry = 133, 27
    px(rx, ry, 26, 41, "#0f131a"); px(rx + 1.5, ry + 1.5, 23, 38, "#1a202b")
    cols = ["#3fb950", "#3fb950", "#58a6ff", "#3fb950", "#ffb347", "#3fb950"]
    for i in range(6):
        y = ry + 2.5 + i * 6.1
        px(rx + 2.5, y, 21, 5, "#2b3341"); px(rx + 2.5, y, 21, .7, "#3a4454")
        for k in range(5): px(rx + 11 + k * 2.3, y + 1.8, 1.4, 2, "#161b24")
        for k in range(3): px(rx + 4 + k * 1.9, y + 2.1, 1.1, 1.1, cols[(i + k) % 6], f'class="led" style="animation-duration:{.7+random.random()*1.8:.2f}s;animation-delay:-{random.random()*2:.2f}s"')
    # cat asleep on the warm rack
    C = {"K": "#e8954a", "D": "#c06f2c", "e": "#5a3413", "p": "#ffb3a7"}
    out.append('<g class="cat">')
    art(rx + 3, ry - 9, ["..............D..D..", "..............KKKK..", "...KKKKKKKKK.KKKKKK.", "..KKDKKDKKDKKKeKKeK.",
                         ".KKKDKKDKKDKKKKKpKK.", ".KKKKKKKKKKKKKKKKK..", "DKKKKKKKKKKKKKKKK..."], C)
    out.append("</g>")
    px(rx + 1.5, ry - 2, 3, 2, C["D"]); 
    out.append('<g class="tail">'); px(rx + 1.5, ry - 1, 1.8, 8, C["D"]); px(rx + 1.5, ry + 6, 3, 1.6, C["K"]); out.append("</g>")
    for i in range(3):
        out.append(f'<g class="z" style="animation-delay:-{i*1.5}s">'); art(rx + 19, ry - 14, ["###", ".#.", "###"], {"#": "#9aa5b8"}, .9); out.append("</g>")
    css.append("""text{font:11px ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace;white-space:pre}
@keyframes tw{50%{opacity:.25}}.tw{animation:tw 4s infinite}
@keyframes led{0%,60%{opacity:1}61%,100%{opacity:.25}}.led{animation:led 1.4s infinite}
@keyframes fall{to{transform:translateY(160px)}}.fall{animation:fall 1s linear infinite}
@keyframes flash{0%,91%,94%,100%{opacity:0}92%,95%{opacity:.8}}.flash{opacity:0;animation:flash 7s infinite}
@keyframes drift{50%{transform:translateX(18px)}}.drift{animation:drift 12s ease-in-out infinite}
@keyframes steam{0%{opacity:0;transform:translateY(5px)}40%{opacity:.7}100%{opacity:0;transform:translateY(-10px)}}.steam{animation:steam 2.7s infinite}
@keyframes cat{50%{transform:scaleY(1.06)}}.cat{transform-box:fill-box;transform-origin:bottom;animation:cat 3.6s ease-in-out infinite}
@keyframes tail{0%,70%,100%{transform:rotate(0)}80%{transform:rotate(9deg)}90%{transform:rotate(-5deg)}}.tail{transform-box:fill-box;transform-origin:top;animation:tail 6s infinite}
@keyframes z{0%{opacity:0;transform:translate(0,8px)}30%{opacity:1}100%{opacity:0;transform:translate(16px,-26px)}}.z{opacity:0;animation:z 4.5s linear infinite}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}""")
    label = f"Pixel art of my home lab. It's {sky}{'' if day else ' and dark'} in {CITY}."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*G} {H*G}" width="{W*G}" height="{H*G}" role="img"><title>{escape(label)}</title>'
            f'<style>{"".join(css)}</style><clipPath id="all"><rect width="{W*G}" height="{H*G}" rx="12"/></clipPath>'
            f'<g clip-path="url(#all)" shape-rendering="crispEdges">{"".join(out)}</g></svg>')

if __name__ == "__main__":
    data = demo(sys.argv[3]) if "--demo" in sys.argv else live()
    svg = room(*data)
    os.makedirs(os.path.dirname(sys.argv[1]) or ".", exist_ok=True)
    with open(sys.argv[1], "w", encoding="utf-8") as f: f.write(svg)
    print(sys.argv[1], len(svg) // 1024, "KB", data[0], "day" if data[1] else "night")
