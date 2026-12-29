import hashlib, os, sys, html
OUT = sys.argv[1]
os.makedirs(f"{OUT}/assets", exist_ok=True)
esc = html.escape
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# ---------- 5x7 bitmap letters for the monogram ----------
FONT = {
 "D": ["1111","1001","1001","1001","1001","1001","1111"],
 "E": ["1111","1000","1000","1110","1000","1000","1111"],
}
def monogram(text, scale=3):
    rows = ["" for _ in range(7)]
    for i, ch in enumerate(text):
        for r in range(7):
            rows[r] += FONT[ch][r] + ("0" if i < len(text)-1 else "")
    grid = []
    for r in rows:
        line = "".join(c*scale for c in r)
        for _ in range(scale): grid.append(line)
    grid = [list(r) for r in grid]
    if text[0] == "D":   # round the D's right corners
        w = 4*scale; n = len(grid)
        for (r, c) in [(0,w-1),(0,w-2),(1,w-1),(n-1,w-1),(n-1,w-2),(n-2,w-1)]:
            grid[r][c] = "0"
    return ["".join(r) for r in grid]

def terminal_card():
    W, H = 900, 400
    g = monogram("DE", 3)          # 21 rows x 27 cols
    lx, ly, lw, lh = 28, 64, 300, 308
    cs = 9.0
    gw, gh = len(g[0])*cs, len(g)*cs
    ox, oy = lx + (lw-gw)/2, ly + (lh-gh)/2
    seed = 7
    cells = []
    on_set = set()
    for gr,row_ in enumerate(g):
        for gc,ch in enumerate(row_):
            if ch == "1":
                seed = (seed*1103515245 + 12345) & 0x7fffffff
                op = 0.55 + (seed % 45)/100
                x = ox+gc*cs; y = oy+gr*cs
                on_set.add((round(x),round(y)))
                cells.append(f'<rect x="{x+1:.1f}" y="{y+1:.1f}" width="{cs-2:.1f}" height="{cs-2:.1f}" rx="1.5" fill="#818cf8" fill-opacity="{op:.2f}"/>')
    y = oy - cs*int((oy-ly)//cs)
    while y < ly+lh:
        x = ox - cs*int((ox-lx)//cs)
        while x < lx+lw:
            seed = (seed*1103515245 + 12345) & 0x7fffffff
            if (round(x),round(y)) not in on_set and seed % 3 == 0:
                cells.append(f'<circle cx="{x+cs/2:.1f}" cy="{y+cs/2:.1f}" r="1" fill="#64748b" fill-opacity="0.4"/>')
            x += cs
        y += cs
    art = "\n".join(cells)
    fs = 12
    info = [
        ("Name", "David Emmanuel"),
        ("Role", "Software developer"),
        ("Focus", "Frontend &amp; backend"),
        ("Studying", "Computer Science, Miva Open University"),
        ("Location", "Ibadan, Nigeria"),
        ("Learning", "HTML, CSS, Python"),
    ]
    rx = 360; y = 104
    out = []
    def row(k, v, y):
        dots = "." * max(3, 54 - len(k) - len(html.unescape(v)))
        return (f'<text x="{rx}" y="{y}" class="t"><tspan class="b">·</tspan> <tspan class="k">{k}:</tspan> '
                f'<tspan class="d">{dots}</tspan> <tspan class="v">{v}</tspan></text>')
    out.append(f'<text x="{rx}" y="{y-20}" class="h">david@github</text><line x1="{rx+112}" y1="{y-24}" x2="{W-32}" y2="{y-24}" class="rule"/>')
    for k,v in info:
        out.append(row(k,v,y)); y += 21
    y += 14
    out.append(f'<text x="{rx}" y="{y}" class="s">— About</text><line x1="{rx+64}" y1="{y-4}" x2="{W-32}" y2="{y-4}" class="rule"/>'); y += 22
    out.append(f'<text x="{rx+12}" y="{y}" class="t v">I build web products for problems I see around me,</text>'); y += 19
    out.append(f'<text x="{rx+12}" y="{y}" class="t v">like small businesses losing track of WhatsApp leads.</text>'); y += 30
    out.append(f'<text x="{rx}" y="{y}" class="s">— Contact</text><line x1="{rx+80}" y1="{y-4}" x2="{W-32}" y2="{y-4}" class="rule"/>'); y += 22
    out.append(row("GitHub", "github.com/davidemmanuel-dev", y)); y += 21
    out.append(row("Website", "davidemmanuel-dev.vercel.app", y)); y += 21
    out.append(f'<text x="{rx}" y="{y+10}" class="t"><tspan class="k">$</tspan> <tspan class="v">open to internships &amp; freelance</tspan></text><rect x="{rx+266}" y="{y-1}" width="8" height="14" class="cur"/>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="David Emmanuel, student developer in Ibadan, Nigeria">
<title>David Emmanuel · README.md</title>
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#14112a"/><stop offset="0.55" stop-color="#0f1b2e"/><stop offset="1" stop-color="#0b2b2f"/>
 </linearGradient>
 <radialGradient id="glow" cx="0.75" cy="0" r="0.7"><stop offset="0" stop-color="#7c3aed" stop-opacity="0.35"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
 <radialGradient id="glow2" cx="1" cy="1" r="0.6"><stop offset="0" stop-color="#14b8a6" stop-opacity="0.30"/><stop offset="1" stop-color="#14b8a6" stop-opacity="0"/></radialGradient>
 <clipPath id="panel"><rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="12"/></clipPath>
</defs>
<style>
 .t,.h,.s,.art,.tab{{font-family:{MONO}}}
 .t{{font-size:13px}} .k{{fill:#7dd3fc;font-weight:600}} .v{{fill:#e2e8f0}} .d{{fill:#3b4a63}} .b{{fill:#5eead4}}
 .h{{font-size:14px;fill:#c4b5fd;font-weight:700}} .s{{font-size:13px;fill:#5eead4;font-weight:600}}
 .rule{{stroke:#334155;stroke-width:1}}
 .art{{font-size:{fs:.2f}px;fill:#818cf8;white-space:pre}}
 .tab{{font-size:12px;fill:#cbd5e1}}
 .cur{{fill:#5eead4;animation:blink 1.1s steps(1) infinite}}
 @keyframes blink{{50%{{opacity:0}}}}
 .scan{{animation:scan 4s linear infinite}}
 @keyframes scan{{0%{{transform:translateY(0)}}100%{{transform:translateY({lh-4}px)}}}}
</style>
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#glow)"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#glow2)"/>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="#2a3550"/>
<circle cx="28" cy="26" r="6" fill="#ff5f57"/><circle cx="48" cy="26" r="6" fill="#febc2e"/><circle cx="68" cy="26" r="6" fill="#28c840"/>
<rect x="88" y="14" width="104" height="24" rx="6" fill="#1e293b"/>
<rect x="100" y="20" width="10" height="12" rx="2" fill="none" stroke="#94a3b8"/><text x="118" y="30" class="tab">README.md</text>
<text x="{W-24}" y="30" class="tab" text-anchor="end" fill="#64748b">~/davidemmanuel-dev</text>
<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="12" fill="#0b1020" fill-opacity="0.7" stroke="#26324a"/>
<g clip-path="url(#panel)">
{art}
<rect x="{lx}" y="{ly}" width="{lw}" height="2" fill="#5eead4" fill-opacity="0.6" class="scan"/>
</g>
{chr(10).join(out)}
</svg>'''
    open(f"{OUT}/assets/profile-card.svg","w").write(svg)

# ---------- project cards ----------
PALETTES = [("#60a5fa","#1e3a8a"),("#34d399","#064e3b"),("#c084fc","#4c1d95"),("#fb923c","#7c2d12")]
def identicon(name, x, y, size, color):
    h = hashlib.sha256(name.encode()).digest()
    cells = []
    n = 7; cs = size/n
    for r in range(n):
        for c in range(4):
            if h[(r*4+c) % len(h)] % 2 == 0:
                for cc in {c, n-1-c}:
                    cells.append(f'<rect x="{x+cc*cs:.1f}" y="{y+r*cs:.1f}" width="{cs-1.5:.1f}" height="{cs-1.5:.1f}" fill="{color}"/>')
    return "".join(cells)

def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur)+len(w)+1 > width: lines.append(cur); cur = w
        else: cur = (cur+" "+w).strip()
    if cur: lines.append(cur)
    return lines

def project_card(slug, name, tag, desc, stack, status, i):
    W, H = 440, 170
    fg, bgc = PALETTES[i % 4]
    lines = wrap(desc, 44)[:3]
    d = "".join(f'<text x="128" y="{70+j*18}" class="d">{esc(l)}</text>' for j,l in enumerate(lines))
    chips, cx = [], 128
    for s in stack:
        w = 9 + len(s)*6.6
        chips.append(f'<rect x="{cx}" y="128" width="{w:.0f}" height="22" rx="11" fill="#1e293b" stroke="#334155"/><text x="{cx+w/2:.1f}" y="143" class="c" text-anchor="middle">{esc(s)}</text>')
        cx += w + 6
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(name)}: {esc(desc)}">
<title>{esc(name)}</title>
<style>
 .n{{font-family:{MONO};font-size:17px;font-weight:700;fill:#f1f5f9}}
 .g{{font-family:{MONO};font-size:11px;fill:{fg}}}
 .d{{font-family:{SANS};font-size:13px;fill:#94a3b8}}
 .c{{font-family:{MONO};font-size:11px;fill:#cbd5e1}}
 .dot{{animation:p 2s ease-in-out infinite}} @keyframes p{{50%{{opacity:.35}}}}
</style>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="#0d1424" stroke="#243049"/>
<rect x="20" y="22" width="88" height="88" rx="10" fill="{bgc}" fill-opacity="0.55"/>
{identicon(name, 28, 30, 72, fg)}
<text x="128" y="44" class="n">{esc(name)}</text>
<circle cx="{W-28-len(status)*6.8:.0f}" cy="39" r="4" fill="{'#22c55e' if status=='Live' else '#eab308'}" class="dot"/>
<text x="{W-20}" y="43" class="g" text-anchor="end">{esc(status)}</text>
{d}
{''.join(chips)}
<text x="20" y="143" class="g">{esc(tag)}</text>
</svg>'''
    open(f"{OUT}/assets/{slug}.svg","w").write(svg)

terminal_card()
P = [
 ("leadminder","LeadMinder","web app","Tracks leads for small businesses that sell on WhatsApp, with a daily list of who to follow up.",["Next.js","TypeScript","Supabase"],"Live"),
 ("unicommand","UniCommand","web app","Free study site for Nigerian students: GPA and CGPA, deadlines, study plans and AI quizzes.",["Django","PostgreSQL","Vercel"],"Live"),
 ("vero","Vero","AI assistant","My private AI assistant on my own server. It asks before any tool changes my data.",["Next.js","FastAPI","SQLite"],"Self-hosted"),
 ("orbit","Orbit","3D web","An interactive 3D Earth with NASA maps, real sunlight and a live ISS tracker.",["React","Three.js","TS"],"Live"),
]
for i,p in enumerate(P): project_card(*p, i)
print("ok")
