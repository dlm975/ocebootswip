"""Fetch YouTube captions for the boot reviews listed in videos.csv.

Run this on a home computer: YouTube blocks caption requests from cloud servers.

    pip install youtube-transcript-api
    python fetch_transcripts.py --only hypervenom      # pilot: one line first
    python fetch_transcripts.py --per-gen 3            # best 3 per generation (recommended)
    python fetch_transcripts.py --per-gen 3 --browser chrome   # signed in: YouTube limits it far less
                                                       # (needs: pip install -U "yt-dlp[default]")
    python fetch_transcripts.py                        # everything (can be re-run; it resumes)

It goes slowly on purpose (15-30 seconds between videos, a 5-minute break every 20)
so YouTube doesn't block your connection. If YouTube pauses it anyway, it waits an
hour and carries on by itself. On a Mac, start it with "caffeinate -i" in front so
the laptop doesn't sleep:  caffeinate -i python fetch_transcripts.py --per-gen 3

When done it writes out/review-transcripts.zip: upload that file to Claude.
"""
import argparse, csv, json, random, sys, time, zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api import (IpBlocked, RequestBlocked, NoTranscriptFound,
                                        TranscriptsDisabled, VideoUnavailable, CouldNotRetrieveTranscript)
except ImportError:  # fine with --browser, which uses yt-dlp instead
    YouTubeTranscriptApi = None
    class _Missing(Exception):
        pass
    IpBlocked = RequestBlocked = NoTranscriptFound = TranscriptsDisabled = VideoUnavailable = CouldNotRetrieveTranscript = _Missing


class Blocked(Exception):
    """YouTube paused us (either method)."""


class NoCaptions(Exception):
    """The video has no English captions, or is gone (either method)."""


HERE = Path(__file__).parent
LANGS = ["en", "en-GB", "en-US"]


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


class Captions:
    """What the main loop needs from a fetched transcript, whichever method fetched it."""
    def __init__(self, language_code, is_generated, snippets):
        self.language_code, self.is_generated, self.snippets = language_code, is_generated, snippets


class Snip:
    def __init__(self, start, text):
        self.start, self.text = start, text


class YtdlpCaptions:
    """Captions through yt-dlp, signed in with the browser's YouTube login (limited far less)."""
    BLOCK_HINTS = ("sign in to confirm", "http error 429", "429: too many", "too many requests",
                   "rate-limit", "rate limit")
    GONE_HINTS = ("private video", "video unavailable", "has been removed", "this video is not available",
                  "members-only", "join this channel")

    def __init__(self, browser):
        try:
            import yt_dlp
        except ImportError:
            sys.exit('Install it first:  pip install -U "yt-dlp[default]"')
        self.yt_dlp = yt_dlp
        self.ydl = yt_dlp.YoutubeDL({
            "skip_download": True, "quiet": True, "no_warnings": True,
            "cookiesfrombrowser": (browser,),
            # only the captions are wanted: don't fail when no video format can be picked
            "ignore_no_formats_error": True,
        })

    def fetch(self, vid):
        url = f"https://www.youtube.com/watch?v={vid}"
        try:
            info = self.ydl.extract_info(url, download=False)
        except self.yt_dlp.utils.DownloadError as e:
            msg = str(e).lower()
            if "cookie" in msg and ("could not" in msg or "failed" in msg or "not find" in msg):
                sys.exit(f"Couldn't read your browser's login: {e}\n"
                         "Chrome: allow the keychain prompt. Safari: give Terminal Full Disk Access "
                         "(System Settings > Privacy & Security). Or try --browser chrome / safari / firefox.")
            if any(h in msg for h in self.BLOCK_HINTS):
                raise Blocked(str(e))
            if any(h in msg for h in self.GONE_HINTS):
                raise NoCaptions(str(e))
            raise
        manual = {k: v for k, v in (info.get("subtitles") or {}).items() if k.startswith("en")}
        auto = info.get("automatic_captions") or {}
        auto = {k: v for k, v in auto.items() if k in ("en-orig", "en", "en-GB", "en-US")}
        for tracks, generated in ((manual, False), (auto, True)):
            for lang in sorted(tracks, key=lambda k: (k != "en-orig", k != "en", k)):
                fmt = next((f for f in tracks[lang] if f.get("ext") == "json3"), None)
                if not fmt:
                    continue
                try:
                    raw = self.ydl.urlopen(fmt["url"]).read()
                except Exception as e:
                    if any(h in str(e).lower() for h in self.BLOCK_HINTS):
                        raise Blocked(str(e))
                    raise
                snippets = parse_json3(raw)
                if snippets:
                    return Captions(lang, generated, snippets)
        raise NoCaptions("no English captions")


def parse_json3(raw):
    data = json.loads(raw)
    out = []
    for ev in data.get("events", []):
        text = "".join(seg.get("utf8", "") for seg in ev.get("segs") or []).replace("\n", " ").strip()
        if text:
            out.append(Snip(ev.get("tStartMs", 0) / 1000, text))
    return out


class ApiCaptions:
    """Captions through youtube-transcript-api (no login; YouTube pauses it after a dozen or so)."""
    def __init__(self):
        if YouTubeTranscriptApi is None:
            sys.exit("Install the library first:  pip install -U youtube-transcript-api")
        self.api = YouTubeTranscriptApi()

    def fetch(self, vid):
        try:
            return fetch(self.api, vid)
        except (IpBlocked, RequestBlocked) as e:
            raise Blocked(str(e))
        except (NoTranscriptFound, TranscriptsDisabled, VideoUnavailable, StopIteration) as e:
            raise NoCaptions(type(e).__name__)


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
    ap.add_argument("--browser", help="fetch signed in with this browser's YouTube login: chrome, safari, firefox, edge, brave")
    ap.add_argument("--per-gen", type=int, default=0, help="at most this many videos per generation (0 = all)")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many new videos")
    ap.add_argument("--delay", type=float, nargs=2, default=(15.0, 30.0), metavar=("MIN", "MAX"))
    ap.add_argument("--rest-every", type=int, default=20, help="take a break after this many videos")
    ap.add_argument("--rest", type=float, default=5, help="minutes per break")
    ap.add_argument("--block-wait", type=float, default=60, help="minutes to wait when YouTube pauses us")
    ap.add_argument("--max-waits", type=int, default=8, help="give up after this many pauses in a row")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args()

    out = Path(a.out)
    tdir = out / "transcripts"
    tdir.mkdir(parents=True, exist_ok=True)
    status_path = out / "status.csv"
    status = load_status(status_path)
    done_ids = {f.stem for f in tdir.glob("*.json")}
    # "unavailable" from a format error was a bug in an earlier version, not a missing video: retry those
    dead_ids = {k for k, v in status.items() if v.get("status") == "unavailable"
                and "format is not available" not in v.get("detail", "")}
    videos = load_rows(a.only, a.per_gen, done_ids, dead_ids)
    todo = [v for v in videos if v["video_id"] not in done_ids]
    print(f"{len(videos)} videos selected, {len(videos) - len(todo)} already done, {len(todo)} to fetch")

    def make_source():
        return YtdlpCaptions(a.browser) if a.browser else ApiCaptions()
    if a.browser and a.delay == (15.0, 30.0):
        a.delay = (6.0, 12.0)  # signed in, YouTube allows a quicker pace
    source = make_source()
    done = 0
    waits = 0
    i = 0
    while i < len(todo):
        v = todo[i]
        vid = v["video_id"]
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            t = source.fetch(vid)
            snippets = [{"t": round(s.start, 1), "text": s.text} for s in t.snippets]
            doc = {
                "video_id": vid, "url": v["url"], "channel": v["channel"], "title": v["title"],
                "generations": v["generations"], "seconds": v["seconds"],
                "language": t.language_code, "auto_generated": t.is_generated,
                "fetched": now, "snippets": snippets,
            }
            (tdir / f"{vid}.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            status[vid] = {"video_id": vid, "status": "ok", "detail": f"{len(snippets)} lines", "when": now}
            print(f"[{i + 1}/{len(todo)}] ok    {v['channel']:8} {v['title'][:70]}")
            done += 1
            waits = 0
        except Blocked as e:
            print(f"\n   reason: {str(e).strip()[:300]}")
            save_status(status_path, status)
            write_zip(out, tdir, status_path)
            waits += 1
            if waits > a.max_waits:
                print("\nStill paused after several tries. Run the same command later to carry on.")
                break
            back = datetime.now() + timedelta(minutes=a.block_wait)
            print(f"\nYouTube has paused requests. Waiting {a.block_wait:.0f} min, then trying again "
                  f"(at {back:%H:%M}, try {waits} of {a.max_waits}). Leave this window open; "
                  f"what's fetched so far is already in the zip.")
            time.sleep(a.block_wait * 60)
            source = make_source()
            continue  # same video again
        except NoCaptions as e:
            status[vid] = {"video_id": vid, "status": "unavailable", "detail": str(e)[:120], "when": now}
            print(f"[{i + 1}/{len(todo)}] skip  {v['channel']:8} {v['title'][:60]}  (no captions)")
        except Exception as e:  # retried next run
            status[vid] = {"video_id": vid, "status": "error", "detail": f"{type(e).__name__}: {str(e)[:120]}", "when": now}
            print(f"[{i + 1}/{len(todo)}] error {v['channel']:8} {v['title'][:60]}  ({type(e).__name__})")
        save_status(status_path, status)
        i += 1
        if a.limit and done >= a.limit:
            break
        if i < len(todo):
            if a.rest_every and i % a.rest_every == 0:
                write_zip(out, tdir, status_path)
                print(f"   ...{a.rest:.0f} min break (helps avoid YouTube's limit)")
                time.sleep(a.rest * 60)
            else:
                time.sleep(random.uniform(*a.delay))

    n = write_zip(out, tdir, status_path)
    print(f"\n{n} transcripts saved. Upload this file to Claude:\n  {(out / 'review-transcripts.zip').resolve()}")


def write_zip(out, tdir, status_path):
    files = sorted(tdir.glob("*.json"))
    with zipfile.ZipFile(out / "review-transcripts.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f"transcripts/{f.name}")
        if status_path.exists():
            z.write(status_path, "status.csv")
        z.write(HERE / "videos.csv", "videos.csv")
    return len(files)


if __name__ == "__main__":
    main()
