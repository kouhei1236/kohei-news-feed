#!/usr/bin/env python3
"""Merge one news-routine run into news.json.

Usage (from the root of the kohei-news-feed repo):
    python3 update_feed.py incoming.json

incoming.json is what the routine wrote for this run:
    {
      "categories": [{"key": "top", "label": "主要", "icon": "🗞️"}, ...],
      "items": [
        {"title": "...", "url": "https://...", "source": "共同通信",
         "category": "top", "publishedAt": "2026-12-11T07:30:00+09:00",
         "summary": "一行要約（なくてもよい）"},
        ...
      ]
    }

What it does:
  - gives every item a stable id from its URL (so 既読/お気に入り survive)
  - keeps items from earlier runs for KEEP_DAYS days, so a favourite
    doesn't vanish at the next run
  - drops anything without a title, an https URL or a known category
  - writes news.json (newest first) and deletes incoming.json
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone

KEEP_DAYS = 3
MAX_ITEMS = 500
JST = timezone(timedelta(hours=9))
FEED_PATH = "news.json"
FIELDS = ("title", "url", "source", "category", "publishedAt", "summary")


def item_id(url):
    return "f:" + hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]


def parse_time(value):
    try:
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=JST)
    except ValueError:
        return None


def clean(raw, keys, now_iso):
    if not isinstance(raw, dict):
        return None
    it = {k: str(raw.get(k) or "").strip() for k in FIELDS}
    if not it["title"] or not it["url"].startswith("https://") or it["category"] not in keys:
        return None
    if not it["summary"]:
        del it["summary"]
    if not it["publishedAt"]:
        it["publishedAt"] = now_iso
    it["id"] = item_id(it["url"])
    it["collectedAt"] = str(raw.get("collectedAt") or now_iso)
    return it


def main():
    incoming_path = sys.argv[1] if len(sys.argv) > 1 else "incoming.json"
    with open(incoming_path, encoding="utf-8") as f:
        incoming = json.load(f)

    now = datetime.now(JST).replace(microsecond=0)
    now_iso = now.isoformat()

    categories = [
        {"key": c["key"], "label": c.get("label") or c["key"], "icon": c.get("icon") or "•"}
        for c in incoming.get("categories", [])
        if isinstance(c, dict) and c.get("key") and c["key"] != "all"
    ]
    if not categories:
        sys.exit("incoming.json has no categories")
    keys = {c["key"] for c in categories}

    old = {"items": []}
    if os.path.exists(FEED_PATH):
        with open(FEED_PATH, encoding="utf-8") as f:
            old = json.load(f)

    merged = {}
    cutoff = now - timedelta(days=KEEP_DAYS)
    for raw in old.get("items", []):
        it = clean(raw, keys, now_iso)
        t = parse_time(it["collectedAt"]) if it else None
        if it and t and t >= cutoff:
            merged[it["id"]] = it
    added = 0
    for raw in incoming.get("items", []):
        it = clean({**raw, "collectedAt": None}, keys, now_iso)
        if not it:
            continue
        if it["id"] in merged:
            it["collectedAt"] = merged[it["id"]]["collectedAt"]
        else:
            added += 1
        merged[it["id"]] = it

    items = sorted(merged.values(), key=lambda i: i["publishedAt"], reverse=True)[:MAX_ITEMS]
    feed = {
        "version": 1,
        "generatedAt": now_iso,
        "categories": categories,
        "count": len(items),
        "items": items,
    }
    tmp = FEED_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(feed, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, FEED_PATH)
    os.remove(incoming_path)
    print(f"news.json: {len(items)} items ({added} new this run)")


if __name__ == "__main__":
    main()
