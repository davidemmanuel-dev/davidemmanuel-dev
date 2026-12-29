"""Draws two SVG cards from live GitHub data: github-stats.svg and top-langs.svg.

Runs in the "Draw the contribution snake" workflow once a day.
Usage: python3 tools/stats_cards.py OUT_DIR   (needs GITHUB_TOKEN and GH_USER)
       python3 tools/stats_cards.py OUT_DIR sample.json   (draw from saved data)
"""
import html, json, os, sys, urllib.request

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
      contributionCalendar { totalContributions }
    }
  }
}
"""

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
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
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<style>
 .h{{font-family:{MONO};font-size:15px;font-weight:700;fill:#c4b5fd}}
 .l{{font-family:{SANS};font-size:13px;fill:#94a3b8}}
 .v{{font-family:{MONO};font-size:14px;font-weight:700;fill:#e2e8f0}}
 .i{{fill:#5eead4}}
 .row{{opacity:0;animation:in .5s ease-out forwards}}
 @keyframes in{{to{{opacity:1}}}}
</style>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="#0d1424" stroke="#243049"/>
<text x="24" y="36" class="h">{esc(title)}</text>
{inner}
</svg>'''


def stats_card(u):
    cc = u["contributionsCollection"]
    stars = sum(n["stargazerCount"] for n in u["repositories"]["nodes"])
    rows = [
        ("Contributions, past year", cc["contributionCalendar"]["totalContributions"]),
        ("Commits, past year", cc["totalCommitContributions"]),
        ("Pull requests", u["pullRequests"]["totalCount"]),
        ("Public repositories", u["repositories"]["totalCount"]),
        ("Stars earned", stars),
    ]
    out, y = [], 70
    for i, (label, value) in enumerate(rows):
        out.append(f'<g class="row" style="animation-delay:{i*120}ms">'
                   f'<rect x="24" y="{y-10}" width="8" height="8" rx="2" class="i"/>'
                   f'<text x="42" y="{y}" class="l">{esc(label)}</text>'
                   f'<text x="376" y="{y}" class="v" text-anchor="end">{fmt(value)}</text></g>')
        y += 26
    return frame(400, 195, "GitHub stats", "\n".join(out))


def langs_card(u):
    totals = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            t = totals.setdefault(name, [0, e["node"]["color"] or "#94a3b8"])
            t[0] += e["size"]
    top = sorted(totals.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in top) or 1
    W = 360
    bar, x = [], 24
    for name, (size, color) in top:
        w = (W - 48) * size / total
        bar.append(f'<rect x="{x:.1f}" y="54" width="{max(w,0):.1f}" height="10" fill="{color}"/>')
        x += w
    bar_svg = (f'<clipPath id="bar"><rect x="24" y="54" width="{W-48}" height="10" rx="5"/></clipPath>'
               f'<g clip-path="url(#bar)">{"".join(bar)}</g>')
    items = []
    for i, (name, (size, color)) in enumerate(top):
        cx = 24 + (i % 2) * 160
        cy = 96 + (i // 2) * 28
        items.append(f'<g class="row" style="animation-delay:{i*100}ms">'
                     f'<circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{color}"/>'
                     f'<text x="{cx+16}" y="{cy}" class="l">{esc(name)}</text>'
                     f'<text x="{cx+150}" y="{cy}" class="v" text-anchor="end" style="font-size:12px">{100*size/total:.1f}%</text></g>')
    return frame(W, 195, "Most used languages", bar_svg + "\n" + "\n".join(items))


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
