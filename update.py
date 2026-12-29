import json, urllib.request
from datetime import datetime

# Add MangaDex UUIDs of series you want to auto-track here
SERIES = [
    {"id": "a96676e5-8ae2-425e-b549-7f15dd34a6d8", "title": "Solo Leveling", "type": "Manhwa"},
]

catalog = []

for s in SERIES:
    url = f"https://api.mangadex.org/manga/{s['id']}/feed?translatedLanguage[]=en&order[chapter]=desc&limit=5"
    req = urllib.request.Request(url, headers={"User-Agent": "SOCHRACHED/1.0"})
    try:
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
    except Exception:
        continue

    chapters = []
    for item in data.get("data", []):
        attr = item["attributes"]
        num = attr.get("chapter") or "0"
        pub = attr.get("publishAt", "")[:10]
        date_str = datetime.strptime(pub, "%Y-%m-%d").strftime("%b %d, %Y") if pub else "Recent"
        chapters.append({"num": num, "title": f"Chapter {num}", "date": date_str})

    catalog.append({
        "id": s["id"],
        "title": s["title"],
        "altTitle": s["title"],
        "type": s["type"],
        "status": "Ongoing",
        "rating": "9.0",
        "updated": "Auto",
        "addedBy": "Bot",
        "popular": True,
        "cover": f"https://placehold.co/300x450/27272a/fed7aa?text={urllib.parse.quote(s['title'])}",
        "description": "Auto-updated from MangaDex public API.",
        "officialName": "MangaDex",
        "officialUrl": f"https://mangadex.org/title/{s['id']}",
        "chapters": list(reversed(chapters))
    })

with open("catalog.json", "w") as f:
    json.dump(catalog, f, indent=2)
