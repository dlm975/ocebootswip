"""Build videos.csv: SR4U and Unisport boot reviews, tagged by store generation.

Runs anywhere YouTube search works (listing is not blocked like captions are):
    pip install yt-dlp
    python build_video_list.py
"""
import csv, json, random, re, sys, time
from pathlib import Path

import yt_dlp

from generations import GENERATIONS, normalise, tag, EXCLUDE

CHANNELS = {
    "sr4u": ("UCUU3lMXc6iDrQw4eZen8COQ", "https://www.youtube.com/@Soccerreviewsforyou/videos"),
    "unisport": ("UC5SQGzkWyQSW_fe-URgq7xw", "https://www.youtube.com/@unisport/videos"),
}
SEARCH_NAMES = {"sr4u": "soccer reviews for you", "unisport": "unisport"}
PER_GEN_PER_CHANNEL = 5
MIN_SECONDS = 200
HERE = Path(__file__).parent
# round-ups found by search mention many boots in passing: no use for one generation's fit
GENERIC = re.compile(r"rank|tier list|history|evolution|top \d|\d+ best|every|all the boots|custom|signature boot|what to buy|worst .* of all")
CACHE = HERE / ".cache"


def ydl():
    return yt_dlp.YoutubeDL({"extract_flat": True, "quiet": True, "skip_download": True, "ignoreerrors": True})


def cached(name, fn):
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"{name}.json"
    if f.exists():
        return json.loads(f.read_text())
    data = fn()
    f.write_text(json.dumps(data))
    return data


def uploads(ch):
    def go():
        with ydl() as y:
            r = y.extract_info(CHANNELS[ch][1], download=False) or {}
        return [{"id": e["id"], "title": e.get("title") or "", "duration": e.get("duration") or 0,
                 "views": e.get("view_count") or 0} for e in (r.get("entries") or []) if e]
    return cached(f"uploads-{ch}", go)


def search(handle, ch):
    phrase = GENERATIONS[handle][0]
    def go():
        time.sleep(random.uniform(1.5, 3))
        with ydl() as y:
            r = y.extract_info(f"ytsearch25:{phrase} review {SEARCH_NAMES[ch]}", download=False) or {}
        return [{"id": e["id"], "title": e.get("title") or "", "duration": e.get("duration") or 0,
                 "views": e.get("view_count") or 0} for e in (r.get("entries") or [])
                if e and e.get("channel_id") == CHANNELS[ch][0]]
    return cached(f"search-{ch}-{handle}", go)


def rank(v):
    t = v["title"].lower()
    kind = 0 if "review" in t else 1 if re.search(r"\bvs\b|test|worth|fit|size", t) else 2 if "on feet" in t else 3
    return (kind, -(v["views"] or 0))


def main():
    picked = {}  # (handle, ch) -> {id: video}
    for ch in CHANNELS:
        ups = uploads(ch)
        print(f"{ch}: {len(ups)} uploads", file=sys.stderr)
        for v in ups:
            if (v["duration"] or 0) < MIN_SECONDS:
                continue
            for h in tag(v["title"]):
                picked.setdefault((h, ch), {})[v["id"]] = {**v, "found_by": "title"}
        for i, h in enumerate(GENERATIONS):
            for v in search(h, ch):
                if (v["duration"] or 0) < MIN_SECONDS or EXCLUDE.search(normalise(v["title"])):
                    continue
                tags = tag(v["title"])
                if tags and h not in tags:
                    continue  # title names another generation: it's filed there
                if not tags and not GENERIC.search(v["title"].lower()):  # clickbait title: trust the search for this one
                    picked.setdefault((h, ch), {}).setdefault(v["id"], {**v, "found_by": "search"})
            print(f"  searched {ch} {i + 1}/{len(GENERATIONS)}", end="\r", file=sys.stderr)
        print(file=sys.stderr)

    rows = []
    for (h, ch), vids in sorted(picked.items()):
        title_hits = sorted([v for v in vids.values() if v["found_by"] == "title"], key=rank)
        search_hits = sorted([v for v in vids.values() if v["found_by"] == "search"], key=lambda v: -(v["views"] or 0))
        keep = title_hits[:PER_GEN_PER_CHANNEL] + search_hits[:2]
        for v in keep:
            rows.append({"generation": h, "channel": ch, "video_id": v["id"], "title": v["title"],
                         "seconds": v["duration"], "found_by": v["found_by"],
                         "url": f"https://www.youtube.com/watch?v={v['id']}"})
    out = HERE / "videos.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    gens = {r["generation"] for r in rows}
    print(f"{len(rows)} rows, {len({r['video_id'] for r in rows})} videos, {len(gens)} generations -> {out}", file=sys.stderr)
    missing = [h for h in GENERATIONS if h not in gens]
    if missing:
        print("no videos for: " + ", ".join(missing), file=sys.stderr)


if __name__ == "__main__":
    main()
