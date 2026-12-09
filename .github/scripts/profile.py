"""Refresh the profile: PR lists in README.md and the diffstat SVGs.

Reads the owner's merged pull requests to repositories they don't own, then
- fills the POPULAR_PRS block with one PR from each of the most-starred repos,
- fills the RECENT_PRS block with the latest merges not shown above,
- draws assets/upstream-{dark,light}.svg, a `git diff --stat` of the repos.

The "most interesting" block (FEATURED_PRS) is written by hand; PRs listed
there are skipped in the generated lists.

env: GH_TOKEN, OWNER
"""

import json
import math
import os
import re
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
OWNER = os.environ["OWNER"]
TOKEN = os.environ.get("GH_TOKEN", "")

POPULAR = 3
RECENT = 3
MAX_ROWS = 10


def api(path: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def merged_prs() -> list[dict]:
    q = urllib.parse.quote(f"is:pr is:merged author:{OWNER} -user:{OWNER}")
    prs, page = [], 1
    while True:
        items = api(f"/search/issues?q={q}&per_page=100&page={page}")["items"]
        for it in items:
            prs.append({
                "repo": it["repository_url"].split("/repos/", 1)[1],
                "number": it["number"],
                "title": re.sub(r"[\[\]<>|`]", "", it["title"]).strip(),
                "url": it["html_url"],
                "merged": it["pull_request"]["merged_at"] or "",
            })
        if len(items) < 100:
            break
        page += 1
    prs.sort(key=lambda p: p["merged"], reverse=True)
    return prs


def short(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def item(pr: dict, stars: int | None = None) -> str:
    line = f"- [`{pr['repo']}#{pr['number']}`]({pr['url']}) {pr['title']}"
    return line + (f" ({short(stars)} ★)" if stars is not None else "")


def replace_block(text: str, name: str, body: str) -> str:
    return re.sub(rf"<!--{name}:start-->.*?<!--{name}:end-->",
                  lambda _: f"<!--{name}:start-->\n{body}\n<!--{name}:end-->",
                  text, flags=re.S)


THEMES = {
    "dark": dict(ink="#e6edf3", muted="#7d8590", rule="#30363d",
                 add="#3fb950", sum_add="#7ee787"),
    "light": dict(ink="#1f2328", muted="#656d76", rule="#d1d9e0",
                  add="#1a7f37", sum_add="#116329"),
}

FONT = 15
ADV = FONT * 0.62  # Monaspace Neon advance
ROW = 26
PAD = 28
W = 840
BAR = 34  # most '+' characters a bar can have


def diffstat(repos: list[tuple[str, int, int]], total_prs: int, t: dict, face: str) -> str:
    shown = repos[:MAX_ROWS]
    rest = repos[MAX_ROWS:]
    name_w = max(len(r) for r, _, _ in shown)
    count_w = max(len(str(c)) for _, c, _ in shown)
    top = max(s for _, _, s in shown)

    lines = []
    y = PAD + FONT
    for repo, count, stars in shown:
        # log scale from 100 stars, so a 400-star repo doesn't look like a 40k one
        plus = max(1, round(BAR * math.log10(max(stars, 101) / 100) / math.log10(max(top, 101) / 100)))
        x_bar = PAD + (name_w + count_w + 4) * ADV
        lines.append(
            f'<text x="{PAD}" y="{y}"><tspan fill="{t["ink"]}">{escape(repo.ljust(name_w))}</tspan>'
            f'<tspan fill="{t["muted"]}"> | {str(count).rjust(count_w)} </tspan></text>'
            f'<text x="{x_bar:.1f}" y="{y}" fill="{t["add"]}">{"+" * plus}</text>'
            f'<text x="{W - PAD}" y="{y}" fill="{t["muted"]}" text-anchor="end">{short(stars)}</text>')
        y += ROW

    if rest:
        lines.append(f'<text x="{PAD}" y="{y}" fill="{t["muted"]}">'
                     f'… and {len(rest)} more</text>')
        y += ROW

    stars_total = sum(s for _, _, s in repos)
    y += 6
    summary = (f'<text x="{PAD}" y="{y}" fill="{t["muted"]}">'
               f' {len(repos)} repositories changed, {total_prs} pull requests merged, '
               f'<tspan fill="{t["sum_add"]}">{short(stars_total)} stars(+)</tspan></text>')
    height = y + PAD - 10

    label = (f"{len(repos)} repositories, {total_prs} merged pull requests, "
             f"{short(stars_total)} stars upstream")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" '
            f'viewBox="0 0 {W} {height}" role="img" aria-label="{label}">\n'
            f'<style>\n{face}text{{font:400 {FONT}px \'Neon\',ui-monospace,monospace;'
            f'white-space:pre}}\n</style>\n'
            + "\n".join(lines) + "\n" + summary + "\n</svg>\n")


def main() -> None:
    prs = merged_prs()
    text = README.read_text(encoding="utf-8")

    featured = re.search(r"<!--FEATURED_PRS:start-->(.*?)<!--FEATURED_PRS:end-->", text, re.S)
    shown = set(re.findall(r"\((https://github\.com/[^)\s]+/pull/\d+)\)", featured.group(1) if featured else ""))

    stars = {r: api(f"/repos/{r}")["stargazers_count"] for r in {p["repo"] for p in prs}}

    popular = []
    for repo in sorted(stars, key=stars.get, reverse=True):
        pr = next((p for p in prs if p["repo"] == repo and p["url"] not in shown), None)
        if pr:
            popular.append(item(pr, stars[repo]))
            shown.add(pr["url"])
        if len(popular) == POPULAR:
            break

    recent = [item(p) for p in prs if p["url"] not in shown][:RECENT]

    empty = "nothing merged yet, the first patches are in review."
    text = replace_block(text, "POPULAR_PRS", "\n".join(popular) or empty)
    text = replace_block(text, "RECENT_PRS", "\n".join(recent) or empty)
    README.write_text(text, encoding="utf-8")

    if prs:
        counts: dict[str, int] = {}
        for p in prs:
            counts[p["repo"]] = counts.get(p["repo"], 0) + 1
        repos = sorted(((r, counts[r], stars[r]) for r in counts), key=lambda x: (-x[2], x[0]))
        face = (ROOT / "tools" / "neon-ascii.css").read_text()
        for name, theme in THEMES.items():
            (ROOT / "assets" / f"upstream-{name}.svg").write_text(
                diffstat(repos, len(prs), theme, face), encoding="utf-8")


if __name__ == "__main__":
    main()
