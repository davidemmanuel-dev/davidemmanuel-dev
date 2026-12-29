"""Draws two SVG cards from live GitHub data: github-stats.svg and top-langs.svg.

Runs in the "Draw the contribution snake" workflow once a day.
Usage: python3 tools/stats_cards.py OUT_DIR   (needs GITHUB_TOKEN and GH_USER)
       python3 tools/stats_cards.py OUT_DIR sample.json   (draw from saved data)
"""
import base64, html, json, os, sys, urllib.request

QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    followers { totalCount }
    pullRequests { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } }
    }
  }
}
"""

MONO = "'Geist Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "'Geist',system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
# Same colours and fonts as the portfolio (davidemmanuel-dev.vercel.app)
PAPER, INK, INK2, MUTE, SIG, SIGINK = "#f3f0e8", "#121212", "#3b3934", "#66625a", "#f5461a", "#b83310"
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")


def fontface():
    out = ""
    for fam, wt, f in [("Geist", 400, "Geist-Regular"), ("Geist", 800, "Geist-ExtraBold"),
                       ("Geist Mono", 500, "GeistMono-Medium")]:
        data = base64.b64encode(open(os.path.join(FONTS, f + ".woff2"), "rb").read()).decode()
        out += f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    return out
esc = html.escape


def fetch(login, token):
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-stats-card"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(f"GitHub API error: {data['errors']}")
    return data["data"]["user"]


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


def frame(w, h, title, inner):
    tw = {"GitHub stats": 129, "Most used languages": 218}.get(title, len(title) * 11.5) + 3
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<style>{fontface()}
 .h{{font-family:{SANS};font-size:21px;font-weight:800;letter-spacing:-.5px;fill:{INK}}}
 .l{{font-family:{SANS};font-size:13.5px;fill:{INK2}}}
 .v{{font-family:{MONO};font-size:14px;font-weight:500;fill:{INK}}}
 .row{{opacity:0;animation:in .5s ease-out forwards}}
 @keyframes in{{to{{opacity:1}}}}
</style>
<rect width="{w}" height="{h}" rx="22" fill="{PAPER}"/>
<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="21.5" fill="none" stroke="{INK}" stroke-opacity=".1" stroke-width="1.5"/>
<text x="28" y="44" class="h">{esc(title)}</text>
<rect x="{28+tw:.0f}" y="38" width="6" height="6" fill="{SIG}"/>
{inner}
</svg>'''


def stats_card(u):
    cc = u["contributionsCollection"]
    days = [d["contributionCount"] for w in cc["contributionCalendar"].get("weeks", []) for d in w["contributionDays"]]
    active = sum(1 for c in days if c > 0)
    rows = [
        ("Contributions, past year", cc["contributionCalendar"]["totalContributions"]),
        ("Commits, past year", cc["totalCommitContributions"]),
        ("Pull requests", u["pullRequests"]["totalCount"]),
        ("Active days, past year", active),
        ("Public repositories", u["repositories"]["totalCount"]),
    ]
    out, y = [], 80
    for i, (label, value) in enumerate(rows):
        out.append(f'<g class="row" style="animation-delay:{i*120}ms">'
                   f'<rect x="28" y="{y-9}" width="6" height="6" fill="{SIG}"/>'
                   f'<text x="44" y="{y}" class="l">{esc(label)}</text>'
                   f'<text x="372" y="{y}" class="v" text-anchor="end">{fmt(value)}</text></g>')
        y += 26
    return frame(400, 210, "GitHub stats", "\n".join(out))


def langs_card(u):
    totals = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            t = totals.setdefault(name, [0, e["node"]["color"] or MUTE])
            t[0] += e["size"]
    top = sorted(totals.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in top) or 1
    W = 360
    bar, x = [], 28
    for name, (size, color) in top:
        w = (W - 56) * size / total
        bar.append(f'<rect x="{x:.1f}" y="64" width="{max(w,0):.1f}" height="10" fill="{color}"/>')
        x += w
    bar_svg = (f'<clipPath id="bar"><rect x="28" y="64" width="{W-56}" height="10" rx="5"/></clipPath>'
               f'<g clip-path="url(#bar)">{"".join(bar)}</g>')
    items = []
    for i, (name, (size, color)) in enumerate(top):
        cx = 28 + (i % 2) * 156
        cy = 110 + (i // 2) * 30
        items.append(f'<g class="row" style="animation-delay:{i*100}ms">'
                     f'<circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{color}"/>'
                     f'<text x="{cx+16}" y="{cy}" class="l">{esc(name)}</text>'
                     f'<text x="{cx+150}" y="{cy}" class="v" text-anchor="end" style="font-size:12.5px">{100*size/total:.1f}%</text></g>')
    return frame(W, 210, "Most used languages", bar_svg + "\n" + "\n".join(items))


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2:
        u = json.load(open(sys.argv[2]))
    else:
        u = fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    open(os.path.join(out, "github-stats.svg"), "w").write(stats_card(u))
    open(os.path.join(out, "top-langs.svg"), "w").write(langs_card(u))
    print("cards written to", out)


if __name__ == "__main__":
    main()
