"""Evidence-led Instagram discovery and local growth tracking.

Search indexes only, no Instagram login, scraping, automated engagement or sending.
"""
from __future__ import annotations
import argparse
import json
import re
import sqlite3
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

HANDLE = re.compile(r"^[A-Za-z0-9._]{1,30}$")
RESERVED = {"p", "reel", "reels", "stories", "explore", "accounts", "direct",
            "about", "developer", "legal", "api", "web", "challenge", "tv", "share"}
STATUSES = ("To review", "Draft ready", "Contacted manually", "Replied", "Collaboration agreed", "Completed", "Not a fit")
TOKEN = re.compile(r"[^\W_]+", re.UNICODE)
STOP = {"and", "the", "for", "with", "from", "your", "about", "les", "des"}

def normalize_handle(value):
    value = value.strip().lstrip("@").lower()
    if not HANDLE.fullmatch(value) or value in RESERVED:
        raise ValueError("Enter a valid Instagram username.")
    return value

def instagram_link(value):
    """Return canonical public profile or media URL; never visit it automatically."""
    try:
        p = urlsplit(value.strip())
        if p.scheme != "https" or p.netloc.lower() not in {"instagram.com", "www.instagram.com"}:
            return None
        parts = p.path.strip("/").split("/")
        if len(parts) == 1 and HANDLE.fullmatch(parts[0]) and parts[0].lower() not in RESERVED:
            return ("profile", f"https://www.instagram.com/{parts[0].lower()}/")
        if len(parts) == 2 and parts[0] in {"p", "reel"} and re.fullmatch(r"[A-Za-z0-9_-]{5,40}", parts[1]):
            return ("post", f"https://www.instagram.com/{parts[0]}/{parts[1]}/")
    except (ValueError, AttributeError):
        pass
    return None

def words(text):
    return set(TOKEN.findall(text.casefold())) - STOP

def search_queries(niche, audience):
    niche, audience = niche.strip()[:160], audience.strip()[:160]
    if not niche or not audience:
        raise ValueError("Enter a niche and target audience.")
    return [f"site:instagram.com {niche} creator educator {audience}",
            f"site:instagram.com {niche} tutorial creator collaboration",
            f"site:instagram.com/reel/ {niche} tutorial {audience}"]

def assess(url, title, snippet, niche, audience, own_handle):
    parsed = instagram_link(url)
    if not parsed:
        return None
    kind, canonical = parsed
    if canonical == f"https://www.instagram.com/{normalize_handle(own_handle)}/":
        return None
    terms = words(niche + " " + audience)
    matched = sorted(terms & words(title + " " + snippet))
    return {"url": canonical, "kind": kind, "title": str(title)[:200],
            "snippet": str(snippet)[:500], "matched_terms": matched,
            "score": len(matched), "verification": "Unverified search lead",
            "suggested_action": "Review profile for a mutually relevant collaboration" if kind == "profile"
            else "Read/watch and contribute a useful comment if appropriate"}

def discover(handle, niche, audience, search=None, limit=12):
    normalize_handle(handle)
    queries = search_queries(niche, audience)
    if search is None:
        from ddgs import DDGS
        search = DDGS(timeout=10).text
    leads, warnings = {}, []
    for q in queries:
        try:
            for raw in search(q, max_results=10):
                item = assess(raw.get("href", raw.get("url", "")), str(raw.get("title", "")),
                              str(raw.get("body", "")), niche, audience, handle)
                if not item or item["score"] == 0:
                    continue
                old = leads.get(item["url"])
                if old is None or item["score"] > old["score"]:
                    leads[item["url"]] = item
        except Exception:
            warnings.append("One search query could not be completed.")
    return {"leads": sorted(leads.values(), key=lambda x: (-x["score"], x["url"]))[:max(0, min(limit, 30))],
            "warnings": warnings, "queries": queries}

def draft_collaboration(handle, creator, observation, proposal, language="English"):
    """Only draft after the user supplies a verified detail. No sending."""
    handle = normalize_handle(handle)
    creator, observation, proposal = (x.strip() for x in (creator, observation, proposal))
    if not all((creator, observation, proposal)):
        raise ValueError("Enter the creator name, a detail you verified, and a collaboration idea.")
    if language == "Lebanese Arabic":
        return (f"مرحبا {creator}! أنا من @{handle}. شفت محتواك عن {observation} وحبيت الفكرة. "
                f"شو رأيك نعمل collaboration عن {proposal}؟ إذا بتحب/ي الفكرة فينا نحكي بالتفاصيل. يعطيك العافية!")
    return (f"Hi {creator}! I create content at @{handle}. I came across your work on {observation}. "
            f"Would you be interested in collaborating on {proposal}? If it sounds like a good fit, "
            "I'd be happy to discuss a format that brings value to both of our audiences. Thanks!")

def action_plan(niche, audience, leads):
    return [
        {"action": "Review relevant public leads", "target": min(len(leads), 5), "why": "Check real topic fit and creator activity before acting."},
        {"action": "Propose one relevant joint Reel", "target": 1, "why": "Offer a useful original idea for both audiences; only contact a verified fit."},
        {"action": "Contribute thoughtful comments where you have expertise", "target": 3, "why": "Provide real value, not generic promotion; skip unsuitable posts."},
        {"action": f"Publish a useful original {niche} tip for {audience}", "target": 1, "why": "Use a concrete demonstration and a relevant call to follow."},
        {"action": "Record follower count and outcomes", "target": 1, "why": "Track net changes without claiming a causal link."},
    ]

class GrowthStore:
    """Private local SQLite queue, separate per profile. No credentials stored."""
    def __init__(self, path=None):
        path = Path(path) if path else Path.home() / ".marketing-ai-agent" / "growth.sqlite3"
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with sqlite3.connect(path) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS leads(
                    account TEXT, url TEXT, title TEXT, observation TEXT,
                    status TEXT, updated TEXT, PRIMARY KEY(account, url));
                CREATE TABLE IF NOT EXISTS snapshots(
                    account TEXT, day TEXT, count INTEGER, PRIMARY KEY(account, day));
            """)
    def save_lead(self, handle, url, title, observation="", status="To review"):
        account = normalize_handle(handle)
        parsed = instagram_link(url)
        if not parsed or status not in STATUSES:
            raise ValueError("Invalid Instagram link or status.")
        with sqlite3.connect(self.path) as db:
            db.execute("""INSERT INTO leads VALUES(?,?,?,?,?,?) ON CONFLICT(account,url)
                          DO UPDATE SET title=excluded.title, observation=excluded.observation,
                          status=excluded.status, updated=excluded.updated""",
                       (account, parsed[1], title[:200], observation[:1000], status, date.today().isoformat()))
    def leads(self, handle):
        with sqlite3.connect(self.path) as db:
            db.row_factory = sqlite3.Row
            return [dict(r) for r in db.execute("SELECT url,title,observation,status,updated FROM leads WHERE account=? ORDER BY updated DESC,url", (normalize_handle(handle),))]
    def snapshot(self, handle, day, count):
        day = date.fromisoformat(str(day))
        if day > date.today() or not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ValueError("Enter a nonnegative whole follower count and a nonfuture date.")
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT OR REPLACE INTO snapshots VALUES(?,?,?)", (normalize_handle(handle), day.isoformat(), count))
    def history(self, handle):
        with sqlite3.connect(self.path) as db:
            rows = db.execute("SELECT day,count FROM snapshots WHERE account=? ORDER BY day", (normalize_handle(handle),)).fetchall()
        return [{"date": day, "followers": count, "net_change": count - rows[i-1][1] if i else None}
                for i, (day, count) in enumerate(rows)]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--handle", required=True)
    p.add_argument("--niche", required=True)
    p.add_argument("--audience", required=True)
    args = p.parse_args()
    result = discover(args.handle, args.niche, args.audience)
    result["daily_plan"] = action_plan(args.niche, args.audience, result["leads"])
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
