"""Inspect a proposed news file as data. Run exclusively from trusted main."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

from publish import editions

PUBLISHERS = {
    "statcan.gc.ca": "Statistics Canada", "bankofcanada.ca": "Bank of Canada",
    "cmhc-schl.gc.ca": "CMHC", "crea.ca": "CREA", "trreb.ca": "TRREB",
    "ontario.ca": "Government of Ontario", "canada.ca": "Government of Canada",
    "osfi-bsif.gc.ca": "OSFI", "osc.ca": "Ontario Securities Commission",
    "reuters.com": "Reuters", "theglobeandmail.com": "The Globe and Mail",
    "financialpost.com": "Financial Post", "bnnbloomberg.ca": "BNN Bloomberg",
    "cbc.ca": "CBC",
    "cp24.com": "CP24", "storeys.com": "STOREYS", "renx.ca": "RENX",
    "newswire.ca": "Canada Newswire", "tmx.com": "TMX",
}
LIMITS = {"headline": 108, "summary": 350, "context": 230, "evidence": 200}


def checked_url(value):
    if not isinstance(value, str) or len(value) > 1800 or re.search(r'[\s<>"\\]', value):
        raise ValueError("Invalid source URL")
    u = urlsplit(value)
    if u.scheme != "https" or u.username or u.password or u.port or not u.path.strip("/"):
        raise ValueError("Provide a direct HTTPS article link")
    host = u.hostname or ""
    for domain, publisher in PUBLISHERS.items():
        if host == domain or host.endswith("." + domain):
            query = urlencode(sorted((k,v) for k,v in parse_qsl(u.query) if not k.startswith("utm_")))
            return publisher, urlunsplit(("https", host, u.path.rstrip("/"), query, ""))
    raise ValueError("Publisher is outside the approved source list")


class PublisherRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if checked_url(newurl)[0] != checked_url(req.full_url)[0]:
            raise ValueError("Cross-publisher redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class ArticleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = 0
        self.parts = []
        self.published = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","noscript"): self.hidden += 1
        fields = dict(attrs)
        if tag == "meta" and (fields.get("property") or fields.get("name") or "").lower() in (
            "article:published_time","datepublished","dcterms.issued","dc.date.issued"
        ):
            self.published.append(fields.get("content","")[:10])
        if tag == "time" and fields.get("datetime"):
            self.parts.append(fields["datetime"])
    def handle_endtag(self, tag):
        if tag in ("script","style","noscript"): self.hidden = max(0,self.hidden-1)
    def handle_data(self, text):
        if not self.hidden: self.parts.append(text)


def normalize(text):
    return " ".join(text.casefold().replace("’","'").split())


def verify_source(row):
    client = build_opener(PublisherRedirect())
    req = Request(row["url"], headers={"User-Agent":"HorizonCapitalGroup-News/1.0"})
    with client.open(req, timeout=15) as resp:
        if resp.headers.get_content_type() not in ("text/html","application/xhtml+xml"):
            raise ValueError("Source must be an accessible HTML article")
        raw = resp.read(4_000_001)
        if len(raw) > 4_000_000: raise ValueError("Source page too large")
        parser = ArticleText()
        parser.feed(raw.decode(resp.headers.get_content_charset() or "utf-8",errors="replace"))
    text = normalize(" ".join(parser.parts))
    if normalize(row["evidence"]) not in text:
        raise ValueError("Supporting passage missing from " + row["url"])
    d = date.fromisoformat(row["date"])
    matches = [x for x in parser.published if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x)]
    visible_dates = [d.isoformat()] + [
        form for month in (d.strftime("%B"),d.strftime("%b"),d.strftime("%b.") )
        for form in (f"{month} {d.day}, {d.year}",f"{d.day} {month} {d.year}") ]
    if (matches and d.isoformat() not in matches) or (not matches and not any(normalize(v) in text for v in visible_dates)):
        raise ValueError("Source date could not be confirmed: " + row["url"])
    figures = lambda s: set(re.findall(r"\d+(?:\.\d+)?",s.replace(",","")))
    if figures(" ".join(row[k] for k in ("headline","summary","context"))) - figures(text):
        raise ValueError("A figure in the brief is missing from the source")


def validate(rows, day, history):
    if not isinstance(rows,list) or len(rows) not in (5,6):
        raise ValueError("An edition needs five or six distinct stories")
    urls = {checked_url(r["url"])[1] for r in history}
    headlines = {normalize(r["headline"]) for r in history}
    for row in rows:
        if not isinstance(row,dict) or set(row) != {*LIMITS,"date","category","url","source"}:
            raise ValueError("Unexpected fields")
        for key,limit in LIMITS.items():
            s = row[key]
            if not isinstance(s,str) or not 6 <= len(s.strip()) <= limit or re.search(r"[<>\x00-\x1f]|https?://",s):
                raise ValueError("Invalid plain text in "+key)
        if not 5 <= len(row["evidence"].split()) <= 22:
            raise ValueError("Supply a short, exact supporting passage")
        if row["category"] not in ("Finance","Real estate"): raise ValueError("Invalid category")
        age = (day - date.fromisoformat(row["date"])).days
        if not 0 <= age <= 2: raise ValueError("Story outside the three-date window")
        publisher,url = checked_url(row["url"])
        headline = normalize(row["headline"])
        if publisher != row["source"] or url in urls or headline in headlines:
            raise ValueError("Publisher mismatch or duplicate story: "+row["url"])
        urls.add(url)
        headlines.add(headline)


def git(*args):
    return subprocess.check_output(["git",*args])


def check(head, branch):
    today = datetime.now(ZoneInfo("America/Toronto")).date()
    if not re.fullmatch(r"[0-9a-f]{40}",head): raise ValueError("Invalid PR head")
    if not re.fullmatch(r"grok-news/\d{4}-\d{2}-\d{2}",branch): raise ValueError("Invalid news branch")
    day = date.fromisoformat(branch.split("/")[1])
    if (today-day).days not in (0,1): raise ValueError("Expired or future edition")
    path = "automation/news/editions/"+day.isoformat()+".json"
    diff = git("diff","--no-renames","--name-status","-z",f"HEAD...{head}").split(b"\0")
    if diff != [b"A",path.encode(),b""] or Path(path).exists():
        raise ValueError("A news PR may only add one new edition file")
    if not git("ls-tree",head,"--",path).startswith(b"100644 blob "):
        raise ValueError("Edition must be a regular data file")
    obj = head+":"+path
    if int(git("cat-file","-s",obj)) > 20000: raise ValueError("Edition file too large")
    rows = json.loads(git("show",obj))
    validate(rows,day,[r for batch in editions() for r in batch])
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(verify_source,rows))
    # Only validated JSON is materialized. Execute the renderer from main.
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(rows,ensure_ascii=False))
    from publish import render
    render()
    print(f"Validated {len(rows)} cards and rendered the edition.")


if __name__ == "__main__":
    check(*sys.argv[1:])
