"""Build card.svg from the public GitHub API (standard library only)."""
import json
import os
import urllib.request
from collections import Counter
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

USER = "hsmamir"
TZ = ZoneInfo("Asia/Tehran")


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def mode(hour):
    if 2 <= hour < 8:
        return "😴 probably sleeping", "#a371f7"
    if 8 <= hour < 18:
        return "💻 work hours", "#3fb950"
    return "🌙 side-project time", "#d29922"


def text(x, y, value, color="#c9d1d9", extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" {extra}>{escape(str(value))}</text>'


def main():
    user = api(f"/users/{USER}")
    repos = api(f"/users/{USER}/repos?per_page=100&sort=pushed")
    # Skip forks and the profile repo (the bot pushes there itself)
    own = [r for r in repos if not r["fork"] and r["name"].lower() != USER]
    stars = sum(r["stargazers_count"] for r in own)
    langs = Counter(r["language"] for r in own if r["language"])
    total = sum(langs.values()) or 1
    now = datetime.now(TZ)
    status, color = mode(now.hour)

    body = [
        text(30, 72, "$ whoami", "#8b949e"),
        text(30, 96, "Amirhossein · Backend Developer", "#58a6ff", 'font-size="18" font-weight="bold"'),
        text(30, 132, "$ status", "#8b949e"),
        f'<circle cx="36" cy="151" r="5" fill="{color}"><animate attributeName="opacity" '
        'values="1;0.3;1" dur="2s" repeatCount="indefinite"/></circle>',
        text(50, 156, status),
        text(30, 192, "$ git log --recent", "#8b949e"),
    ]
    for i, repo in enumerate(own[:3]):
        pushed = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00")).astimezone(TZ)
        y = 216 + i * 24
        body.append(text(30, y, repo["name"][:28], "#7ee787"))
        body.append(text(300, y, f"{pushed:%d %b %Y}", "#8b949e"))

    body.append(text(470, 132, "$ stats", "#8b949e"))
    body.append(text(470, 156, f'repos {user["public_repos"]} · stars {stars} · followers {user["followers"]}'))
    body.append(text(470, 192, "$ languages (by repo)", "#8b949e"))
    palette = ["#3572A5", "#f34b7d", "#f1e05a", "#3fb950"]
    for i, (name, count) in enumerate(langs.most_common(4)):
        y = 216 + i * 24
        share = count / total
        body.append(text(470, y, name[:12]))
        body.append(f'<rect x="590" y="{y - 10}" width="{max(4, round(150 * share))}" height="10" rx="5" fill="{palette[i]}"/>')
        body.append(text(750, y, f"{share:.0%}", "#8b949e"))

    body.append(text(30, 318, f"last update: {now:%Y-%m-%d %H:%M} Tehran", "#6e7681", 'font-size="12"'))
    body.append('<rect x="290" y="307" width="8" height="14" fill="#c9d1d9"><animate attributeName="opacity" '
                'values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="340" viewBox="0 0 820 340" '
        'font-family="Consolas, Menlo, monospace" font-size="14">'
        '<rect x="1" y="1" width="818" height="338" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="2"/>'
        '<circle cx="24" cy="24" r="6" fill="#ff5f56"/><circle cx="44" cy="24" r="6" fill="#ffbd2e"/>'
        '<circle cx="64" cy="24" r="6" fill="#27c93f"/>'
        + text(410, 29, f"{USER}@github: ~", "#8b949e", 'text-anchor="middle"')
        + '<line x1="1" y1="44" x2="819" y2="44" stroke="#30363d"/>'
        + "".join(body)
        + "</svg>"
    )
    with open("card.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
