"""Render daily Grok editions and the original news archive as static pages."""
from datetime import date
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAGE_SIZE = 12


def editions():
    paths = sorted((HERE / "editions").glob("????-??-??.json"), reverse=True)
    days = [json.loads(path.read_text()) for path in paths]
    return days + [json.loads((HERE / "stories.json").read_text())]


def card(row):
    url = escape(row["url"], quote=True)
    d = date.fromisoformat(row["date"])
    dt = f"{d:%b} {d.day}, {d.year}"
    return f'''<article class="news-card">
  <div class="news-meta"><span>{escape(row["category"])}</span><time datetime="{d.isoformat()}">{dt}</time></div>
  <h3>{escape(row["headline"])}</h3>
  <p>{escape(row["summary"])}</p>
  <p class="news-context">{escape(row["context"])}</p>
  <a class="text-link news-source" href="{url}" aria-label="Read the {escape(row['source'])} release on {escape(row['headline'], quote=True)}">Source · {escape(row["source"])}</a>
</article>'''


def carousel(rows):
    cards = "\n".join(card(row) for row in rows)
    return f'''<div class="news-carousel" role="region" aria-roledescription="carousel" aria-label="Latest market briefs">
      <div class="news-controls" hidden>
        <button type="button" data-step="-1" aria-label="Previous story">Previous</button>
        <button type="button" data-play>Pause</button>
        <button type="button" data-step="1" aria-label="Next story">Next</button>
      </div>
      <div class="news-track" tabindex="0" aria-label="Scroll through market news">{cards}</div>
    </div>'''


def render():
    latest, *older = editions()
    reel = carousel(latest)
    home = ROOT / "index.html"
    start, end = "<!-- NEWS:START -->", "<!-- NEWS:END -->"
    before, rest = home.read_text().split(start)
    _, after = rest.split(end)
    home.write_text(before + start + "\n" + reel + "\n" + end + after)
    archive = [row for day in older for row in day]
    template = (HERE / "page.template").read_text()
    pages = max(1, (len(archive) + PAGE_SIZE - 1) // PAGE_SIZE)
    def filename(page):
        return "news.html" if page == 1 else f"news-{page}.html"
    for page in range(1, pages + 1):
        rows = archive[(page-1)*PAGE_SIZE:page*PAGE_SIZE]
        content = reel if page == 1 else ""
        if rows:
            content += '<h2 class="archive-title">Earlier coverage</h2><div class="news-grid">'
            content += "\n".join(card(r) for r in rows) + "</div>"
        links = []
        if page > 1:
            links.append(f'<a class="text-link" href="{filename(page-1)}">Newer briefs</a>')
        if page < pages:
            links.append(f'<a class="text-link" href="{filename(page+1)}">Older briefs</a>')
        title = "Latest edition" if page == 1 else f"Archive · Page {page}"
        (ROOT / filename(page)).write_text(template.replace("{{CARDS}}",content).replace("{{PAGING}}"," ".join(links)).replace("{{EDITION}}",title))
    for old in ROOT.glob("news-*.html"):
        match = re.fullmatch(r"news-(\d+)\.html", old.name)
        if match and int(match[1]) > pages:
            old.unlink()


if __name__ == "__main__":
    render()
