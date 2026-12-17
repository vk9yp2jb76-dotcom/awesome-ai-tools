"""Social Radar runner: free Google Alerts RSS only; no model API or LinkedIn scraping."""
import json
import logging
import os
from pathlib import Path
from dataclasses import asdict
from urllib.parse import urlsplit

from social_radar.config import Config, Watch
from social_radar.radar import run
from social_radar.store import Store
from social_radar.collectors.rss import RSSCollector

# Do not print subscription URLs, watchlist or retrieved content to job logs.
logging.disable(logging.CRITICAL)
out = Path("radar-result")
out.mkdir(exist_ok=True)

def main():
    raw = os.environ.get("RADAR_WATCHLIST_JSON", "").strip()
    if not raw:
        print("Not configured: set private repository secret RADAR_WATCHLIST_JSON.")
        (out / "status.json").write_text(json.dumps({"status": "not_configured"}))
        return
    try:
        items = json.loads(raw)
        if not isinstance(items, list) or not 1 <= len(items) <= 60:
            raise ValueError()
        watches, feeds = [], []
        for row in items:
            name = row["name"]
            terms = row["terms"]
            url = urlsplit(row["feed"])
            if not isinstance(name, str) or not name.strip() or len(name) > 100:
                raise ValueError()
            if not isinstance(terms, list) or not 1 <= len(terms) <= 12 or not all(isinstance(t, str) and 0 < len(t) <= 100 for t in terms):
                raise ValueError()
            if url.scheme != "https" or url.netloc not in {"www.google.com", "google.com"} or not url.path.startswith("/alerts/feeds/"):
                raise ValueError()
            if name in {w.name for w in watches}:
                raise ValueError()
            watches.append(Watch(name=name, terms=terms, type="company", sources=["rss"]))
            feeds.append({"url": row["feed"], "label": "google-alerts", "watch": name})
    except (ValueError, KeyError, TypeError, AttributeError):
        raise SystemExit("Invalid private watchlist configuration; see README.")
    cfg = Config(watches=watches, sources={"rss": {"feeds": feeds}},
        notify={"mode": "digest", "max_alerts_per_run": 10000},
        classifier={"enabled": False}, lookback_hours=96,
        db_path="radar-state/radar.db")
    Path("radar-state").mkdir(exist_ok=True)
    rows = []
    class Capture:
        name = "artifact"
        def send(self, title, body, mentions):
            for m in mentions:
                u = urlsplit(m.url)
                if u.scheme == "https" and (u.hostname == "linkedin.com" or (u.hostname or "").endswith(".linkedin.com")):
                    rows.append({"brand": m.watch, "source": "Google Alerts indexed LinkedIn",
                        "url": m.url, "title": m.title, "snippet": m.snippet(500),
                        "indexed_feed_date": m.published.isoformat() if m.published else None,
                        "verification": "Search index only; original post and publication date not verified"})
            (out / "mentions.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    store = Store(cfg.db_path)
    try:
        stats = run(cfg, store=store, collectors={"rss": RSSCollector(cfg.sources["rss"])}, notifiers=[Capture()])
    finally:
        store.close()
    if not (out / "mentions.json").exists():
        (out / "mentions.json").write_text("[]")
    (out / "status.json").write_text(json.dumps({"status": "ran", "configured_feeds": len(feeds),
        "stats": asdict(stats), "linkedin_matches": len(rows),
        "note": "RSS failures or indexing delays may cause missed items; no matches is not proof of no posts."}))
    print("Private artifact created; see status.json and mentions.json.")

if __name__ == "__main__":
    main()
