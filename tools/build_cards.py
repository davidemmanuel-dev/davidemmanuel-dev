"""Draws the profile's SVG cards in the portfolio's look (cream paper, ink, signal orange,
blueprint blue, Geist fonts). Usage: python3 tools/build_cards.py REPO_DIR PORTFOLIO_DIR"""
import base64, html, io, os, re, sys
from fontTools.ttLib import TTFont
from PIL import Image

REPO, PORT = sys.argv[1], sys.argv[2]
A = os.path.join(REPO, "assets"); FONTS = os.path.join(A, "fonts")
esc = html.escape
PAPER, PAPER2, INK, INK2, MUTE = "#f3f0e8", "#e9e4d9", "#121212", "#3b3934", "#66625a"
SIG, SIGINK, BP, BPLINE = "#f5461a", "#b83310", "#1235d6", "rgba(214,222,255,.16)"

def b64(path): return base64.b64encode(open(path, "rb").read()).decode()
FACES = {"sans4": ("Geist", 400, "Geist-Regular"), "sans6": ("Geist", 600, "Geist-SemiBold"),
         "sans8": ("Geist", 800, "Geist-ExtraBold"), "mono4": ("Geist Mono", 400, "GeistMono-Regular"),
         "mono5": ("Geist Mono", 500, "GeistMono-Medium")}
def fontface(keys):
    return "".join(f"@font-face{{font-family:'{FACES[k][0]}';font-weight:{FACES[k][1]};"
                   f"src:url(data:font/woff2;base64,{b64(os.path.join(FONTS, FACES[k][2]+'.woff2'))}) format('woff2')}}"
                   for k in keys)
_m = {}
def width(text, key, size, spacing=0):
    if key not in _m:
        f = TTFont(os.path.join(FONTS, FACES[key][2] + ".woff2"))
        _m[key] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cmap, hm, upm = _m[key]
    return sum(hm.get(cmap.get(ord(c), ".notdef"), (500, 0))[0] for c in text) * size / upm + spacing * len(text)
def wrap(text, key, size, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if width(t, key, size) > maxw and cur: out.append(cur); cur = w
        else: cur = t
    return out + [cur]

SANS = "'Geist',system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'Geist Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
BASE = f""".s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
 .live{{animation:pulse 1.8s ease-in-out infinite}} @keyframes pulse{{50%{{opacity:.3}}}}"""

def blueprint(cx, cy, r, step=26, cid="bp"):
    lines = []
    x = cx - r
    while x <= cx + r: lines.append(f'<line x1="{x:.0f}" y1="{cy-r}" x2="{x:.0f}" y2="{cy+r}"/>'); x += step
    y = cy - r
    while y <= cy + r: lines.append(f'<line x1="{cx-r}" y1="{y:.0f}" x2="{cx+r}" y2="{y:.0f}"/>'); y += step
    return (f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<circle cx="{cx}" cy="{cy}" r="{r+9}" fill="none" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BP}"/>'
            f'<g clip-path="url(#{cid})" stroke="{BPLINE}" stroke-width="1">{"".join(lines)}</g>')

def hero():
    W, H = 900, 430
    eyebrow = "SOFTWARE DEVELOPER · IBADAN, NIGERIA"
    ew = width(eyebrow, "mono5", 13, 1.2)
    name2w = width("Emmanuel", "sans8", 92, -3.2)
    info = ["Computer Science student, Miva Open University",
            "Learning HTML, CSS and Python",
            "Open to remote roles, internships & freelance"]
    rows = "".join(f'<rect x="52" y="{344+i*24-9}" width="6" height="6" fill="{SIG}"/>'
                   f'<text x="68" y="{344+i*24}" class="m" font-size="13" fill="{MUTE}">{esc(t)}</text>'
                   for i, t in enumerate(info))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="David Emmanuel. Software developer in Ibadan, Nigeria. I design it. Then I build it.">
<title>David Emmanuel</title>
<style>{fontface(["sans4","sans8","mono4","mono5"])} {BASE}
 .spin{{transform-origin:770px 420px;animation:spin 60s linear infinite}} @keyframes spin{{to{{transform:rotate(360deg)}}}}</style>
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<g class="spin">{blueprint(770, 420, 200)}</g>
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="21.5" fill="none" stroke="{INK}" stroke-opacity=".1" stroke-width="1.5"/>
<circle cx="58" cy="58" r="5" fill="{SIG}" class="live"/>
<text x="74" y="63" class="m" font-size="13" font-weight="500" letter-spacing="1.2" fill="{SIGINK}">{esc(eyebrow)}</text>
<text x="48" y="160" class="s" font-size="92" font-weight="800" letter-spacing="-3.2" fill="{INK}">David</text>
<text x="48" y="246" class="s" font-size="92" font-weight="800" letter-spacing="-3.2" fill="{INK}">Emmanuel</text>
<rect x="{48+name2w+4:.0f}" y="226" width="20" height="20" fill="{SIG}"/>
<text x="50" y="296" class="s" font-size="25" fill="{INK2}">I design it. Then I build it.</text>
{rows}
<rect x="{W-112}" y="34" width="72" height="72" rx="16" fill="{INK}"/>
<text x="{W-100}" y="83" class="s" font-size="32" font-weight="800" letter-spacing="-1.2" fill="{PAPER}">DE</text>
<rect x="{W-100+width('DE','sans8',32,-1.2)+2:.0f}" y="76" width="8" height="8" fill="{SIG}"/>
</svg>'''
    open(os.path.join(A, "profile-card.svg"), "w").write(svg)

def thumb(name, w, h):
    im = Image.open(os.path.join(PORT, "img", name + ".webp")).convert("RGB")
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((l, t, l + w, t + h))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=72, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode()

def project(slug, img, title, kind, status, desc, stack):
    W, IH = 440, 214
    lines = wrap(desc, "sans4", 13.5, W - 48)[:3]
    body_y = IH + 34
    d = "".join(f'<text x="24" y="{body_y+56+i*20}" class="s" font-size="13.5" fill="{INK2}">{esc(l)}</text>' for i, l in enumerate(lines))
    cy = body_y + 56 + len(lines) * 20 + 14
    chips, cx = [], 24
    for s in stack:
        w = width(s, "mono4", 11.5) + 20
        chips.append(f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="24" rx="12" fill="none" stroke="{INK}" stroke-opacity=".25"/>'
                     f'<text x="{cx+10:.1f}" y="{cy+16}" class="m" font-size="11.5" fill="{INK}">{esc(s)}</text>')
        cx += w + 6
    H = cy + 24 + 24
    tw = width(title, "sans8", 26, -0.8)
    sw = width(status, "mono5", 11) + 30
    dot = SIG if status != "Self-hosted" else BP
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(desc)}">
<title>{esc(title)}</title>
<style>{fontface(["sans4","sans8","mono4","mono5"])} {BASE}</style>
<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<image href="data:image/jpeg;base64,{thumb(img, W*2, IH*2)}" x="0" y="0" width="{W}" height="{IH}" preserveAspectRatio="xMidYMid slice"/>
<line x1="0" y1="{IH}" x2="{W}" y2="{IH}" stroke="{INK}" stroke-opacity=".12"/>
</g>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="21.5" fill="none" stroke="{INK}" stroke-opacity=".12" stroke-width="1.5"/>
<rect x="16" y="16" width="{sw:.0f}" height="24" rx="12" fill="{PAPER}" fill-opacity=".94"/>
<circle cx="29" cy="28" r="4" fill="{dot}" class="live"/>
<text x="39" y="32" class="m" font-size="11" font-weight="500" fill="{INK}">{esc(status)}</text>
<text x="24" y="{body_y}" class="m" font-size="11" font-weight="500" letter-spacing="1" fill="{SIGINK}">{esc(kind.upper())}</text>
<text x="24" y="{body_y+30}" class="s" font-size="26" font-weight="800" letter-spacing="-.8" fill="{INK}">{esc(title)}</text>
<rect x="{24+tw+3:.0f}" y="{body_y+23}" width="7" height="7" fill="{SIG}"/>
{d}
{"".join(chips)}
</svg>'''
    open(os.path.join(A, slug + ".svg"), "w").write(svg)
    return H

def icon(name):
    p = os.path.join(PORT, "img", "icons", name + ".svg")
    if not os.path.exists(p): return None
    return " ".join(re.findall(r'<path[^>]* d="([^"]+)"', open(p).read()))

def built_with():
    W = 900
    groups = [("Front end", ["HTML|html5", "CSS|css", "JavaScript|javascript", "TypeScript|typescript", "React|react", "Next.js|nextdotjs", "Tailwind CSS|tailwindcss", "Vite|vite", "Three.js"]),
              ("Back end", ["Python|python", "Node.js|nodedotjs", "Express.js|express", "Django|django", "FastAPI|fastapi", "PostgreSQL|postgresql", "SQLite|sqlite", "Supabase|supabase"]),
              ("Test & ship", ["Playwright", "Git & GitHub|git", "Vercel|vercel"]),
              ("Learning now", ["HTML|html5", "CSS|css", "Python|python"])]
    out, y = [], 76
    x0 = 196
    for g, items in groups:
        out.append(f'<text x="40" y="{y+17}" class="m" font-size="11.5" font-weight="500" letter-spacing="1" fill="{SIGINK}">{esc(g.upper())}</text>')
        x = x0
        for it in items:
            label, _, ic = it.partition("|")
            path = icon(ic) if ic else None
            tw = width(label, "sans4", 13.5)
            w = tw + 24 + (22 if path else 0)
            if x + w > W - 40: x = x0; y += 36
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="14" fill="{PAPER2}"/>')
            tx = x + 12
            if path:
                out.append(f'<g transform="translate({x+12:.1f},{y+7}) scale(.5833)" fill="{INK}"><path d="{path}"/></g>')
                tx += 22
            out.append(f'<text x="{tx:.1f}" y="{y+19}" class="s" font-size="13.5" fill="{INK}">{esc(label)}</text>')
            x += w + 8
        y += 36 + 12
        if g != groups[-1][0]:
            out.append(f'<line x1="40" y1="{y-6}" x2="{W-40}" y2="{y-6}" stroke="{INK}" stroke-opacity=".08"/>')
            y += 6
    H = y + 14
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Built with: HTML, CSS, JavaScript, TypeScript, React, Next.js, Tailwind CSS, Vite, Three.js, Python, Node.js, Express.js, Django, FastAPI, PostgreSQL, SQLite, Supabase, Playwright, Git, GitHub, Vercel. Learning now: HTML, CSS, Python.">
<title>Built with</title>
<style>{fontface(["sans4","sans8","mono5"])} {BASE}</style>
<rect width="{W}" height="{H}" rx="22" fill="{PAPER}"/>
<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="21.5" fill="none" stroke="{INK}" stroke-opacity=".1" stroke-width="1.5"/>
<text x="40" y="50" class="s" font-size="24" font-weight="800" letter-spacing="-.6" fill="{INK}">Built with</text>
<rect x="{40+width('Built with','sans8',24,-.6)+3:.0f}" y="44" width="6" height="6" fill="{SIG}"/>
{"".join(out)}
</svg>'''
    open(os.path.join(A, "built-with.svg"), "w").write(svg)

hero()
P = [("leadminder", "leadminder", "LeadMinder", "Web app", "Live",
      "A lead-tracking app for small businesses that sell on WhatsApp: clients, deals and quotations in one place, with a Today list of who to follow up.",
      ["Next.js", "TypeScript", "Supabase", "Vercel"]),
     ("unicommand", "unicommand", "UniCommand", "Web app", "Live",
      "A free study website for Nigerian university students: GPA and CGPA in seconds, a target CGPA planner, deadlines and AI quizzes from their own notes.",
      ["Django", "PostgreSQL", "Supabase", "Vercel"]),
     ("vero", "vero", "Vero", "AI assistant", "Self-hosted",
      "My own personal AI assistant on my PC and my phone: chat, notes, reminders and document search. It asks before any tool changes my data.",
      ["Next.js", "FastAPI", "SQLite"]),
     ("hop", "hop", "Hop", "Web app · Team project (3codedevs)", "Team build",
      "Tells Lagos commuters when to leave and whether to rent a car instead, comparing BRT, trains, danfo, keke, ride-hailing and car rental.",
      ["React", "TypeScript", "Vite", "MapLibre"]),
     ("orbit", "orbit", "Orbit", "3D web experience", "Live",
      "An interactive 3D Earth in the browser: real NASA day, night and cloud maps, sunlight placed by the current UTC time and a live ISS tracker.",
      ["React", "TypeScript", "Three.js"])]
for p in P: print(p[0], project(*p))
built_with()
