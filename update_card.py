"""Build card.svg from the public GitHub API (standard library only)."""
import json
import os
import random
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
    req = urllib.request.Request(
        f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def mode(hour):
    if 2 <= hour < 8:
        return "SLEEPING... zZz (do not ping)"
    if 8 <= hour < 18:
        return "WORK MODE: turning coffee into endpoints"
    return "NIGHT MODE: one more commit, I promise"


JOKES = [
    "It works on my machine. Ship the machine.",
    "99 bugs in the code. Fix one... 127 bugs in the code.",
    "There is no spoon. There is also no documentation.",
    "git commit -m 'final' && git commit -m 'final_v2_real'",
    "python manage.py migrate --and-pray",
    "I don't always test, but when I do, it's in production.",
]
GLYPHS = "01アイウエオカキクケコサシスセソ<>{}=+*"
WIDTH, HEIGHT = 820, 560


def text(x, y, value, cls="g", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" {extra}>{escape(str(value))}</text>'


def rain():
    cols = []
    for x in range(10, WIDTH, 24):
        chars = "".join(
            f'<text x="{x}" y="{i * 18}" opacity="{(i + 1) / 14:.2f}">{escape(random.choice(GLYPHS))}</text>'
            for i in range(14)
        )
        dur = random.uniform(5, 12)
        cols.append(
            f'<g class="rain" style="animation-duration:{dur:.1f}s;animation-delay:-{random.uniform(0, dur):.1f}s">{chars}</g>')
    return f'<g fill="#00ff41" opacity="0.22">{"".join(cols)}</g>'


def main():
    user = api(f"/users/{USER}")
    repos = api(f"/users/{USER}/repos?per_page=100&sort=pushed")
    # Skip forks and the profile repo (the bot pushes there itself)
    own = [r for r in repos if not r["fork"] and r["name"].lower() != USER]
    stars = sum(r["stargazers_count"] for r in own)
    langs = Counter(r["language"] for r in own if r["language"])
    total = sum(langs.values()) or 1
    now = datetime.now(TZ)

    lines = []  # (svg content, y)

    def line(y, *parts):
        lines.append(("".join(parts), y))

    def cmd(y, command):
        line(y, text(30, y, "neo@matrix:~$", "d"), text(150, y, command, "w"))

    cmd(80, "./wake_up.sh")
    line(102, text(30, 102, "Wake up, Amirhossein... the server is down.", "g"))
    cmd(132, "whoami")
    line(156, text(30, 156, "Amirhossein · Backend Developer · bug creator & slayer", "big"))
    cmd(188, "status --live")
    line(210, text(30, 210, "> " + mode(now.hour)))
    cmd(240, "git log --recent")
    for i, repo in enumerate(own[:3]):
        pushed = datetime.fromisoformat(
            repo["pushed_at"].replace("Z", "+00:00")).astimezone(TZ)
        y = 262 + i * 22
        line(y, text(30, y, f"[{pushed:%d %b}]", "d"),
             text(110, y, repo["name"][:32]))
    cmd(338, "cat stats.log")
    line(360, text(
        30, 360, f'repos={user["public_repos"]}  stars={stars}  followers={user["followers"]}'))
    for i, (name, count) in enumerate(langs.most_common(3)):
        y = 384 + i * 22
        filled = round(20 * count / total)
        line(y, text(30, y, name[:12]), text(150, y, "█" * filled + "░" * (20 - filled)),
             text(340, y, f"{count / total:.0%}", "d"))
    coffee = random.randint(1, 10)
    line(450, text(30, 450, "coffee", "w"),
         text(150, 450, "█" * coffee + "░" * (10 - coffee), "y"),
         text(260, 450, "CRITICAL! refill now" if coffee < 4 else "system stable", "y"))
    cmd(480, "sudo rm -rf /bugs")
    line(502, text(30, 502, "Permission denied: the bugs have root access.", "r"))
    cmd(530, "fortune")
    line(550, text(30, 550, random.choice(JOKES), "g"),
         '<rect class="cursor" x="520" y="538" width="9" height="15" fill="#00ff41"/>')

    clips, body = [], []
    for i, (content, y) in enumerate(lines):
        clips.append(f'<clipPath id="c{i}"><rect x="0" y="{y - 20}" width="0" height="26">'
                     f'<animate attributeName="width" from="0" to="{WIDTH}" begin="{i * 0.35:.2f}s" '
                     'dur="0.5s" fill="freeze"/></rect></clipPath>')
        body.append(f'<g clip-path="url(#c{i})">{content}</g>')

    style = (
        "text{font-family:Consolas,Menlo,monospace;font-size:14px}"
        ".g{fill:#00ff41}.d{fill:#0a9e2c}.w{fill:#eaffea}.y{fill:#f5d90a}.r{fill:#ff4d4d}"
        ".big{fill:#00ff41;font-size:18px;font-weight:bold}"
        ".rain{animation:fall linear infinite}"
        "@keyframes fall{from{transform:translateY(-260px)}to{transform:translateY(580px)}}"
        ".cursor{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT + 30}" viewBox="0 0 {WIDTH} {HEIGHT + 30}">'
        f'<style>{style}</style><defs>{"".join(clips)}'
        f'<clipPath id="frame"><rect width="{WIDTH}" height="{HEIGHT + 30}" rx="12"/></clipPath></defs>'
        f'<g clip-path="url(#frame)"><rect width="100%" height="100%" fill="#020a02"/>{rain()}'
        f'<rect x="18" y="52" width="600" height="{HEIGHT - 40}" rx="8" fill="#020a02" opacity="0.85"/>'
        '<rect width="100%" height="40" fill="#061506"/>'
        '<circle cx="22" cy="20" r="6" fill="#ff5f56"/><circle cx="42" cy="20" r="6" fill="#ffbd2e"/>'
        '<circle cx="62" cy="20" r="6" fill="#27c93f"/>'
        + text(410, 25, "THE MATRIX has you — hsmamir",
               "g", 'text-anchor="middle"')
        + "".join(body)
        + text(805, HEIGHT + 20,
               f"last sync: {now:%Y-%m-%d %H:%M} Tehran", "d", 'text-anchor="end"')
        + "</g></svg>"
    )
    with open("card.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
