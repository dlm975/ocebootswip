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


def page_config(html):
    """Merge every ytcfg.set({...}) block on the page: the settings the page itself sends with."""
    cfg = {}
    dec = json.JSONDecoder()
    for m in re.finditer(r"ytcfg\.set\(\s*\{", html):
        try:
            obj, _ = dec.raw_decode(html, m.end() - 1)
        except ValueError:
            continue
        if isinstance(obj, dict):
            cfg.update(obj)
    return cfg


def panel_transcript(s, sapisid, vid):
    """Returns [(seconds, text)], or raises RuntimeError with what went wrong."""
    r = s.get(f"https://www.youtube.com/watch?v={vid}&hl=en", headers={"Accept-Language": "en"})
    if r.status_code != 200:
        raise RuntimeError(f"video page: HTTP {r.status_code}")
    html = r.text
    cfg = page_config(html)
    key = cfg.get("INNERTUBE_API_KEY")
    context = cfg.get("INNERTUBE_CONTEXT")
    params = re.search(r'"getTranscriptEndpoint":\{"params":"([^"]+)"', html)
    if not (key and context):
        raise RuntimeError("video page didn't look normal (no settings block): YouTube may want a consent or bot check")
    if not params:
        raise RuntimeError("no transcript panel on this video")
    client = context.get("client", {})
    headers = auth_headers(sapisid)
    headers.update({
        "X-Youtube-Client-Name": str(cfg.get("INNERTUBE_CONTEXT_CLIENT_NAME", 1)),
        "X-Youtube-Client-Version": client.get("clientVersion", cfg.get("INNERTUBE_CLIENT_VERSION", "")),
        "Referer": f"https://www.youtube.com/watch?v={vid}",
    })
    visitor = client.get("visitorData") or cfg.get("VISITOR_DATA")
    if visitor:
        headers["X-Goog-Visitor-Id"] = visitor
    if cfg.get("DELEGATED_SESSION_ID"):
        headers["X-Goog-PageId"] = cfg["DELEGATED_SESSION_ID"]
    context.setdefault("client", {})["originalUrl"] = f"https://www.youtube.com/watch?v={vid}"
    body = {"context": context, "params": params.group(1)}
    r = s.post(f"https://www.youtube.com/youtubei/v1/get_transcript?key={key}&prettyPrint=false",
               json=body, headers=headers)
    if r.status_code != 200:
        try:
            err = r.json().get("error", {})
            detail = f"{err.get('message')} ({', '.join(e.get('reason', '') for e in err.get('errors', []))})"
        except Exception:
            detail = r.text[:200]
        raise RuntimeError(f"transcript panel: HTTP {r.status_code} {detail}")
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
