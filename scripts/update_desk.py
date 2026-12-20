"""Render a self-contained SVG from public GitHub repository data."""

from collections import Counter
from datetime import datetime
from html import escape
from pathlib import Path
import json
import subprocess


OWNER = "Kushalrock"
FEATURED = ("tabula", "hours", "Againpage", "Revisit")
ROOT = Path(__file__).resolve().parent.parent


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path], encoding="utf-8"))


def clipped(value, limit):
    return escape(value if len(value) <= limit else value[:limit - 1] + "…")


def text(x, y, value, size=15, fill="#e4d9c3", weight="normal"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}">{escape(str(value))}</text>')


def rect(x, y, width, height, fill):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}"/>'


def main():
    repos = api(f"users/{OWNER}/repos?type=owner&sort=pushed&per_page=100")
    public = {repo["name"].casefold(): repo for repo in repos
              if not repo["private"] and not repo["fork"]}
    featured = [public[name.casefold()] for name in FEATURED if name.casefold() in public]
    recent = max(featured, key=lambda repo: repo["pushed_at"] or "") if featured else None

    languages = Counter()
    for repo in featured:
        languages.update(api(f"repos/{OWNER}/{repo['name']}/languages"))

    pieces = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 252" '
              'width="820" height="252" role="img" aria-labelledby="title desc" '
              'font-family="ui-monospace, SFMono-Regular, Consolas, monospace">',
              '<title id="title">Notes from the workbench</title>',
              '<desc id="desc">Latest public commit in the featured projects and their '
              'most used programming languages by source bytes.</desc>',
              '<rect x="0" y="0" width="820" height="252" rx="5" fill="#151d24"/>',
              '<rect x="6" y="6" width="808" height="240" rx="3" fill="none" stroke="#78654c"/>',
              rect(26, 21, 5, 18, "#c7a060"),
              text(41, 36, "Notes from the workbench", 21, "#f3e2c4", "bold"),
              rect(26, 51, 768, 1, "#504d43"),
              text(26, 78, "Latest public commit", 14, "#b6bea9"),
              text(436, 78, "Bookshelf / source languages", 14, "#b6bea9"),
              rect(411, 66, 1, 157, "#504d43")]

    if recent:
        commits = api(f"repos/{OWNER}/{recent['name']}/commits?per_page=1")
        if commits:
            commit = commits[0]
            date = datetime.fromisoformat(commit["commit"]["committer"]["date"].replace("Z", "+00:00"))
            subject = commit["commit"]["message"].splitlines()[0]
            pieces.extend([text(26, 108, recent["name"], 23, "#f5e7cb", "bold"),
                           text(26, 133, f"{commit['sha'][:7]}   {date:%d %b %Y}", 14, "#c7a060"),
                           f'<text x="26" y="160" font-size="14" fill="#e4d9c3">{clipped(subject, 42)}</text>',
                           text(26, 203, "From the four selected public projects", 12, "#b6bea9")])
    else:
        pieces.append(text(26, 116, "No public activity available", 16))

    total = sum(languages.values())
    colors = ("#a76454", "#b9a46a", "#587f83", "#87906c", "#937b8e")
    for index, (language, count) in enumerate(languages.most_common(5)):
        y = 92 + index * 25
        proportion = count / total
        color = colors[index]
        pieces.extend([rect(437, y, 15, 19, color), rect(440, y + 3, 9, 1, "#e4d9c3"),
                       rect(440, y + 15, 9, 1, "#1c2429"), text(462, y + 15, language, 14),
                       rect(602, y + 5, 145, 9, "#2d383b"),
                       rect(602, y + 5, max(2, round(145 * proportion)), 9, color),
                       text(758, y + 14, f"{proportion:.0%}", 13, "#e4d9c3")])
    pieces.extend([rect(26, 226, 768, 1, "#504d43"), '</svg>'])
    (ROOT / "assets" / "desk.svg").write_text("\n".join(pieces) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
