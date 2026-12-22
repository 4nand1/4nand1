"""Render the profile stat tiles from live GitHub data into dist/stats.svg."""
import json, os, urllib.request

OWNER = os.environ.get("OWNER", "4nand1")
LIVE_WEB_APPS = 5  # ponytail: hand-kept, their repos are private
QUERY = """query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
 repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER){nodes{repositoryTopics(first:20){nodes{topic{name}}}}}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"u": OWNER}}).encode(),
    headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]},
)
user = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
calendar = user["contributionsCollection"]["contributionCalendar"]
weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in calendar["weeks"]][-26:]
macos = sum(
    any(t["topic"]["name"] == "macos" for t in r["repositoryTopics"]["nodes"])
    for r in user["repositories"]["nodes"]
)

SANS = 'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"'
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'


def tile(x, num, label, spark=None):
    out = (f'<g transform="translate({x},0)"><rect width="210" height="116" rx="12" fill="#0f1530" stroke="#2a2f5a"/>'
           f'<text x="18" y="50" {SANS} font-size="38" font-weight="800" fill="url(#ac)">{num}</text>'
           f'<text x="18" y="72" {MONO} font-size="11" fill="#94a3b8" letter-spacing="1.5">{label}</text>')
    if not spark:
        return out + '<rect x="18" y="100" width="40" height="3" rx="1.5" fill="url(#ac)" opacity=".6"/></g>'
    peak, step = max(spark) or 1, 174 / len(spark)
    for i, v in enumerate(spark):
        h = max(2, v / peak * 20)
        out += (f'<rect x="{18 + i * step:.1f}" y="{106 - h:.1f}" width="{step - 2:.1f}" height="{h:.1f}" '
                f'rx="1" fill="url(#av)" opacity="{.35 + .65 * v / peak:.2f}"/>')
    return out + "</g>"


tiles = [
    (f'{calendar["totalContributions"]:,}', "CONTRIBUTIONS · 12 MO", weeks),
    (macos, "MACOS APPS"),
    (LIVE_WEB_APPS, "LIVE WEB APPS"),
    (2, "LANGUAGES · TS + SWIFT"),
]
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 116" width="900" height="116"><defs>'
       '<linearGradient id="ac" x1="0" x2="1"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>'
       '<linearGradient id="av" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c4b5fd"/><stop offset="1" stop-color="#7dd3fc"/></linearGradient>'
       '</defs>' + "".join(tile(i * 230, *t) for i, t in enumerate(tiles)) + "</svg>")

os.makedirs("dist", exist_ok=True)
with open("dist/stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(calendar["totalContributions"], macos, weeks[-4:])
