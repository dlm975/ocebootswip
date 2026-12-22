"""One-video test: fetch a transcript the way YouTube's "Show transcript" panel does.

    python panel_test.py                    # test video, signed in with Chrome
    python panel_test.py VIDEO_ID safari    # another video / browser ("none" = not signed in)
"""
import hashlib, json, re, sys, time

try:
    from curl_cffi import requests
except ImportError:
    sys.exit('Install first:  pip install -U "yt-dlp[default,curl-cffi]"')


def session(browser):
    s = requests.Session(impersonate="chrome")
    sapisid = None
    if browser != "none":
        from yt_dlp.cookies import extract_cookies_from_browser
        for c in extract_cookies_from_browser(browser):
            if c.domain.endswith("youtube.com"):
                s.cookies.set(c.name, c.value, domain=c.domain, path=c.path or "/")
                if c.name in ("SAPISID", "__Secure-3PAPISID") and not sapisid:
                    sapisid = c.value
    return s, sapisid


def auth_headers(sapisid):
    h = {"Origin": "https://www.youtube.com", "X-Origin": "https://www.youtube.com",
         "Referer": "https://www.youtube.com/"}
    if sapisid:  # what a signed-in browser sends with these requests
        ts = str(int(time.time()))
        digest = hashlib.sha1(f"{ts} {sapisid} https://www.youtube.com".encode()).hexdigest()
        h["Authorization"] = f"SAPISIDHASH {ts}_{digest}"
        h["X-Goog-AuthUser"] = "0"
    return h


def find_all(node, key):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == key:
                yield v
            yield from find_all(v, key)
    elif isinstance(node, list):
        for v in node:
            yield from find_all(v, key)


def panel_transcript(s, sapisid, vid):
    """Returns [(seconds, text)], or raises RuntimeError with what went wrong."""
    r = s.get(f"https://www.youtube.com/watch?v={vid}&hl=en", headers={"Accept-Language": "en"})
    if r.status_code != 200:
        raise RuntimeError(f"video page: HTTP {r.status_code}")
    html = r.text
    key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html)
    ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html)
    params = re.search(r'"getTranscriptEndpoint":\{"params":"([^"]+)"', html)
    if not (key and ver):
        raise RuntimeError("video page didn't look normal (no API key): YouTube may want a consent or bot check")
    if not params:
        raise RuntimeError("no transcript panel on this video")
    body = {"context": {"client": {"clientName": "WEB", "clientVersion": ver.group(1), "hl": "en"}},
            "params": params.group(1)}
    r = s.post(f"https://www.youtube.com/youtubei/v1/get_transcript?key={key.group(1)}&prettyPrint=false",
               json=body, headers=auth_headers(sapisid))
    if r.status_code != 200:
        raise RuntimeError(f"transcript panel: HTTP {r.status_code} {r.text[:200]}")
    out = []
    for seg in find_all(r.json(), "transcriptSegmentRenderer"):
        text = "".join(run.get("text", "") for run in seg.get("snippet", {}).get("runs", [])).strip()
        if text:
            out.append((int(seg.get("startMs", 0)) / 1000, text))
    if not out:
        raise RuntimeError("transcript panel answered but held no lines")
    return out


if __name__ == "__main__":
    vid = sys.argv[1] if len(sys.argv) > 1 else "rfHXEpp9TPs"
    browser = sys.argv[2] if len(sys.argv) > 2 else "chrome"
    s, sapisid = session(browser)
    print(f"signed in: {'yes' if sapisid else 'no'}")
    try:
        lines = panel_transcript(s, sapisid, vid)
    except RuntimeError as e:
        sys.exit(f"FAILED: {e}")
    print(f"WORKS: {len(lines)} lines. First few:")
    for t, text in lines[:5]:
        print(f"  [{int(t) // 60}:{int(t) % 60:02d}] {text}")
