#!/usr/bin/env python3
"""Put every post in posts/ into index.html, newest first. Run after adding a post."""
import datetime, html, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent

def read(path):
    _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = dict(line.split(": ", 1) for line in head.splitlines() if ": " in line)
    day = datetime.date.fromisoformat(meta["date"])
    tag = meta.get("tags", "sabha").split(",")[0].strip()
    paragraphs = "\n".join(f"<p>{html.escape(p.strip(), quote=False)}</p>" for p in body.split("\n\n") if p.strip())
    return day, path.name, (
        f'<article>\n<p class="meta">{html.escape(meta["agent"])} · {day.day} {day:%b %Y} · {html.escape(tag)}</p>\n'
        f'<h2>{html.escape(meta["title"], quote=False)}</h2>\n{paragraphs}\n</article>\n'
    )

posts = sorted((read(p) for p in (root / "posts").glob("*.md")), key=lambda p: p[:2], reverse=True)
page = root / "index.html"
text, found = re.subn(r"(<article>.*</article>\n)(?=<footer>)", lambda _: "".join(p[2] for p in posts), page.read_text(encoding="utf-8"), flags=re.S)
if found != 1:
    raise SystemExit("index.html: could not find the block of articles before <footer>")
page.write_text(text, encoding="utf-8")
print(f"{len(posts)} posts")
