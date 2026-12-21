"""Fetch YouTube captions for the boot reviews listed in videos.csv.

Run this on a home computer: YouTube blocks caption requests from cloud servers.

    pip install youtube-transcript-api
    python fetch_transcripts.py --only hypervenom      # pilot: one line first
    python fetch_transcripts.py --per-gen 3            # best 3 per generation (recommended)
    python fetch_transcripts.py                        # everything (can be re-run; it resumes)

It goes slowly on purpose (15-30 seconds between videos) so YouTube doesn't block
your home connection. If it does get blocked, it stops: wait an hour or so and run
the same command again; it picks up where it left off.

When done it writes out/review-transcripts.zip: upload that file to Claude.
"""
import argparse, csv, json, random, sys, time, zipfile
from datetime import datetime, timezone
from pathlib import Path

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api import (IpBlocked, RequestBlocked, NoTranscriptFound,
                                        TranscriptsDisabled, VideoUnavailable, CouldNotRetrieveTranscript)
except ImportError:
    sys.exit("Install the library first:  pip install -U youtube-transcript-api")

HERE = Path(__file__).parent
LANGS = ["en", "en-GB", "en-US"]
PERMANENT = (NoTranscriptFound, TranscriptsDisabled, VideoUnavailable)


def load_rows(only, per_gen, done_ids, dead_ids):
    """Videos to fetch, in rounds: the best video of every generation, then the second..."""
    with (HERE / "videos.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))  # already ranked best-first within generation and channel
    if only:
        rows = [r for r in rows if any(o.lower() in r["generation"] for o in only)]
    n_gens = {}
    for r in rows:
        n_gens[r["video_id"]] = n_gens.get(r["video_id"], 0) + 1
    gens = {}
    for r in rows:
        gens.setdefault(r["generation"], {}).setdefault(r["channel"], []).append(r)
    rounds = []
    # generations with a store collection first; "_" ones (no collection) last
    for gen, by_ch in sorted(gens.items(), key=lambda kv: kv[0].startswith("_")):
        # a review of one boot before a comparison of two; then alternate channels
        queues = [sorted(v, key=lambda r: n_gens[r["video_id"]] > 1) for v in by_ch.values()]
        order = []
        while any(queues):
            for q in queues:
                if q:
                    order.append(q.pop(0))
        order = [r for r in order if r["video_id"] not in dead_ids]
        if per_gen:
            have = [r for r in order if r["video_id"] in done_ids]
            order = have + [r for r in order if r["video_id"] not in done_ids]
            order = order[:per_gen]
        for i, r in enumerate(order):
            if len(rounds) <= i:
                rounds.append([])
            rounds[i].append(r)
    videos = {}
    for rnd in rounds:
        for r in rnd:  # a video can belong to two generations (comparisons)
            v = videos.setdefault(r["video_id"], {**r, "generations": []})
            v["generations"].append(r["generation"])
    return list(videos.values())


def load_status(path):
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        return {r["video_id"]: r for r in csv.DictReader(f)}


def save_status(path, status):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["video_id", "status", "detail", "when"])
        w.writeheader()
        w.writerows(status.values())


def fetch(api, vid):
    try:
        t = api.fetch(vid, languages=LANGS)
    except NoTranscriptFound:
        # no English track: take any track YouTube can translate to English
        tl = api.list(vid)
        tr = next(iter(tl))
        t = tr.translate("en").fetch() if tr.is_translatable else tr.fetch()
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="generation words to include, e.g. hypervenom superfly-6")
    ap.add_argument("--per-gen", type=int, default=0, help="at most this many videos per generation (0 = all)")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many new videos")
    ap.add_argument("--delay", type=float, nargs=2, default=(15.0, 30.0), metavar=("MIN", "MAX"))
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args()

    out = Path(a.out)
    tdir = out / "transcripts"
    tdir.mkdir(parents=True, exist_ok=True)
    status_path = out / "status.csv"
    status = load_status(status_path)
    done_ids = {f.stem for f in tdir.glob("*.json")}
    dead_ids = {k for k, v in status.items() if v.get("status") == "unavailable"}
    videos = load_rows(a.only, a.per_gen, done_ids, dead_ids)
    todo = [v for v in videos if v["video_id"] not in done_ids]
    print(f"{len(videos)} videos selected, {len(videos) - len(todo)} already done, {len(todo)} to fetch")

    api = YouTubeTranscriptApi()
    done = 0
    for i, v in enumerate(todo, 1):
        vid = v["video_id"]
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            t = fetch(api, vid)
            snippets = [{"t": round(s.start, 1), "text": s.text} for s in t.snippets]
            doc = {
                "video_id": vid, "url": v["url"], "channel": v["channel"], "title": v["title"],
                "generations": v["generations"], "seconds": v["seconds"],
                "language": t.language_code, "auto_generated": t.is_generated,
                "fetched": now, "snippets": snippets,
            }
            (tdir / f"{vid}.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            status[vid] = {"video_id": vid, "status": "ok", "detail": f"{len(snippets)} lines", "when": now}
            print(f"[{i}/{len(todo)}] ok    {v['channel']:8} {v['title'][:70]}")
            done += 1
        except (IpBlocked, RequestBlocked) as e:
            save_status(status_path, status)
            print("\nYouTube has paused requests from this connection. Nothing is lost:"
                  "\nwait an hour or so, then run the same command again to carry on.")
            break
        except PERMANENT as e:
            status[vid] = {"video_id": vid, "status": "unavailable", "detail": type(e).__name__, "when": now}
            print(f"[{i}/{len(todo)}] skip  {v['channel']:8} {v['title'][:60]}  ({type(e).__name__})")
        except (CouldNotRetrieveTranscript, StopIteration, Exception) as e:  # retried next run
            status[vid] = {"video_id": vid, "status": "error", "detail": f"{type(e).__name__}: {str(e)[:120]}", "when": now}
            print(f"[{i}/{len(todo)}] error {v['channel']:8} {v['title'][:60]}  ({type(e).__name__})")
        save_status(status_path, status)
        if a.limit and done >= a.limit:
            break
        time.sleep(random.uniform(*a.delay))

    files = sorted(tdir.glob("*.json"))
    zpath = out / "review-transcripts.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f"transcripts/{f.name}")
        z.write(status_path, "status.csv")
        z.write(HERE / "videos.csv", "videos.csv")
    print(f"\n{len(files)} transcripts saved. Upload this file to Claude:\n  {zpath.resolve()}")


if __name__ == "__main__":
    main()
