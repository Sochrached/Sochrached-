import json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime

SERIES = [
    {
        "id": "my-bias-last-train",
        "mangadex_id": "984df7d5-ae4c-43c6-aa65-737b9f37e5ef",          # Optional: auto cover/feed if listed
        "rss_url": "",              # Optional: RSS/Atom feed URL if you have one
        "title": "My Bias Gets on the Last Train",
        "altTitle": "Last Train",
        "type": "Manhwa",
        "status": "Ongoing",
        "rating": "9.1",
        "cover": "./covers/last-train.jpg",
        "chapters": [{"num": 92, "title": "Chapter 92", "date": "Nov 16, 2026"}],
    },
    {
        "id": "omniscient-readers-viewpoint",
        "mangadex_id": "9a414441-bbad-43f1-a3a7-dc262ca790a3",          # Paste UUID if using MangaDex feed
        "rss_url": "",
        "title": "Omniscient Reader's Viewpoint",
        "altTitle": "ORV",
        "type": "Manhwa",
        "status": "Ongoing",
        "rating": "9.8",
        "cover": "./covers/orv.jpg",
        "chapters": [{"num": 2, "title": "Chapter 2", "date": "Dec 29, 2026"}],
    },
]

HEADERS = {"User-Agent": "SOCHRACHED/1.0"}

def fetch_text(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", errors="ignore")

def pull_rss_latest(rss_url, existing):
    if not rss_url:
        return existing
    try:
        root = ET.fromstring(fetch_text(rss_url))
        items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
        if not items:
            return existing
        title_el = items[0].find("title")
        if title_el is None:
            title_el = items[0].find("{http://www.w3.org/2005/Atom}title")
        latest_title = (title_el.text or "").strip() if title_el is not None else "Latest Chapter"
        latest_num = latest_title
        merged = list(existing)
        if not any(str(c.get("title")) == latest_title for c in merged):
            merged.append({
                "num": latest_num,
                "title": latest_title,
                "date": datetime.utcnow().strftime("%b %d, %Y"),
            })
        return merged[-15:]
    except Exception:
        return existing

def pull_mangadex_cover(mdx_id, fallback):
    if not mdx_id:
        return fallback
    try:
        data = json.loads(fetch_text(f"https://api.mangadex.org/manga/{mdx_id}?includes[]=cover_art"))
        rels = data.get("data", {}).get("relationships", [])
        cov = next((r for r in rels if r.get("type") == "cover_art"), None)
        fname = (cov or {}).get("attributes", {}).get("fileName")
        return f"https://uploads.mangadex.org/covers/{mdx_id}/{fname}.512.jpg" if fname else fallback
    except Exception:
        return fallback

catalog = []
for s in SERIES:
    chapters = pull_rss_latest(s.get("rss_url", "").strip(), s.get("chapters", []))
    cover = pull_mangadex_cover(s.get("mangadex_id", "").strip(), s["cover"])
    catalog.append({
        "id": s["id"],
        "title": s["title"],
        "altTitle": s["altTitle"],
        "type": s["type"],
        "status": s["status"],
        "rating": s["rating"],
        "updated": "Auto",
        "addedBy": "Bot",
        "popular": True,
        "cover": cover,
        "description": "Automated tracking hub entry.",
        "chapters": chapters,
    })

with open("catalog.json", "w") as f:
    json.dump(catalog, f, indent=2)

