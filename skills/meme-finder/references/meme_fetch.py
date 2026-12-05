#!/usr/bin/env python3
"""Find memes, GIFs, stickers and meme templates through official or semi-official APIs.

Standard library only. Every provider that fails or has no key is reported under
`tried`, never guessed, and the next provider in the chain is used.

Usage:
    python3 meme_fetch.py search 熊猫头 [--lang zh] [--limit 8] [--kind gifs|stickers]
    python3 meme_fetch.py search "this is fine" --lang en
    python3 meme_fetch.py trending [--kind gifs|stickers] [--region us]
    python3 meme_fetch.py hot                      # Chinese trending words (B站 / 微博 via RSSHub)
    python3 meme_fetch.py templates [--query drake]
    python3 meme_fetch.py make drake "上班" "摸鱼"   # memegen.link URL, no key
    add --download DIR to save images so you can look at them before sending.

Environment variables (all optional; providers without one are skipped):
    GIPHY_API_KEY, KLIPY_API_KEY, APIHZ_ID + APIHZ_KEY, ALAPI_TOKEN, RSSHUB_BASE,
    MEME_RATING (GIPHY rating, default pg), MEME_CACHE_DIR, MEME_CACHE_TTL (seconds, default 3600)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = "meme-finder/0.1 (+https://github.com/milesradford99/agent-skills)"
TIMEOUT = 20
APIHZ_PUBLIC = "88888888"  # shared demo id/key on apihz.cn: everyone shares its rate limit; tests only
CJK = re.compile(r"[㐀-鿿]")

ATTRIBUTION = {
    "giphy": "Powered By GIPHY",
    "klipy": "Powered by KLIPY",
}  # required by their API terms; Imgflip and memegen ask for none (memegen stamps its own mark)


class SkipProvider(Exception):
    """Provider not configured (no key); not an error."""


# ---------------------------------------------------------------- HTTP and cache

def cache_dir() -> Path:
    return Path(os.environ.get("MEME_CACHE_DIR") or Path.home() / ".cache" / "meme-finder")


def http_get(url: str, headers: dict | None = None, use_cache: bool = True) -> bytes:
    """GET with a short-lived cache, so repeated asks stay inside hourly quotas."""
    ttl = int(os.environ.get("MEME_CACHE_TTL", "3600"))
    path = cache_dir() / hashlib.sha256(url.encode()).hexdigest()
    if use_cache and ttl > 0 and path.exists() and time.time() - path.stat().st_mtime < ttl:
        return path.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        body = resp.read()
    if use_cache and ttl > 0:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
        except OSError:
            pass
    return body


def get_json(url: str, headers: dict | None = None):
    return json.loads(http_get(url, headers))


def q(s: str) -> str:
    return urllib.parse.quote(s, safe="")


def item(url: str, source: str, **extra) -> dict:
    out = {"url": url, "source": source}
    if source in ATTRIBUTION:
        out["attribution"] = ATTRIBUTION[source]
    out.update({k: v for k, v in extra.items() if v not in (None, "")})
    return out


# ---------------------------------------------------------------- providers

def giphy(query: str | None, kind: str, limit: int, lang: str | None = None) -> list[dict]:
    key = os.environ.get("GIPHY_API_KEY")
    if not key:
        raise SkipProvider("GIPHY_API_KEY not set")
    rating = os.environ.get("MEME_RATING", "pg")
    params = {"api_key": key, "limit": min(limit, 50), "rating": rating}
    if query:
        params["q"] = query
        if lang:
            params["lang"] = lang
    url = f"https://api.giphy.com/v1/{kind}/{'search' if query else 'trending'}?" + urllib.parse.urlencode(params)
    data = get_json(url).get("data") or []
    out = []
    for d in data:
        images = d.get("images") or {}
        img = images.get("fixed_height") or images.get("downsized") or images.get("original") or {}
        if img.get("url"):
            out.append(item(img["url"], "giphy", title=d.get("title"), page=d.get("url"),
                            author=d.get("username"), rating=d.get("rating")))
    return out


def klipy_pick(entry: dict) -> str | None:
    """KLIPY items carry file.{hd,md,sm,xs}.{gif,webp,mp4,png}.url; take a mid size."""
    files = entry.get("file") or {}
    for size in ("md", "sm", "hd", "xs"):
        fmt = files.get(size) or {}
        for kind in ("gif", "webp", "png", "jpg", "mp4"):
            url = (fmt.get(kind) or {}).get("url")
            if url:
                return url
    # Tenor-compatible shape: media_formats.{gif,tinygif}.url
    for kind in ("gif", "tinygif", "mediumgif", "webp"):
        url = ((entry.get("media_formats") or {}).get(kind) or {}).get("url")
        if url:
            return url
    return None


def klipy(query: str | None, kind: str, limit: int, region: str | None = None) -> list[dict]:
    key = os.environ.get("KLIPY_API_KEY")
    if not key:
        raise SkipProvider("KLIPY_API_KEY not set")
    path = {"gifs": "gifs", "stickers": "stickers", "memes": "static-memes"}.get(kind, "gifs")
    params = {"page": 1, "per_page": max(8, min(limit, 50)), "customer_id": "meme-finder",
              "content_filter": os.environ.get("KLIPY_CONTENT_FILTER", "medium")}
    if region:
        params["locale"] = region
    if query:
        params["q"] = query
    url = (f"https://api.klipy.com/api/v1/{q(key)}/{path}/{'search' if query else 'trending'}?"
           + urllib.parse.urlencode(params))
    body = get_json(url)
    data = body.get("data")
    rows = data.get("data") if isinstance(data, dict) else data
    out = []
    for d in rows or []:
        url_ = klipy_pick(d) if isinstance(d, dict) else None
        if url_:
            out.append(item(url_, "klipy", title=d.get("title"), slug=d.get("slug")))
    return out[:limit]


def apihz(query: str, limit: int, variant: str = "sougou") -> list[dict]:
    uid, key = os.environ.get("APIHZ_ID"), os.environ.get("APIHZ_KEY")
    public = not (uid and key)
    if public:
        uid = key = APIHZ_PUBLIC
    base = "https://cn.apihz.cn/api/img/"
    if variant == "bqb":
        url = f"{base}apihzbqb.php?id={uid}&key={key}&type=2&words={q(query)}&limit={min(limit, 20)}"
    else:
        url = f"{base}apihzbqb{variant}.php?id={uid}&key={key}&words={q(query)}&page=1"
    body = get_json(url)
    if str(body.get("code")) != "200":
        raise RuntimeError(f"apihz {variant}: {body.get('msg') or body.get('code')}")
    note = "公共演示 ID，与所有人共享频次，仅限测试" if public else None
    return [item(u, f"apihz-{variant}", note=note) for u in (body.get("res") or [])[:limit]]


def alapi(query: str, limit: int) -> list[dict]:
    token = os.environ.get("ALAPI_TOKEN")
    if not token:
        raise SkipProvider("ALAPI_TOKEN not set")
    url = f"https://v3.alapi.cn/api/doutu?keyword={q(query)}&page=1"
    body = get_json(url, headers={"token": token})
    if not body.get("success", True) or body.get("code") not in (200, None):
        raise RuntimeError(f"alapi {body.get('code')}: {body.get('message')}")
    data = body.get("data")
    rows = data.get("list") if isinstance(data, dict) else data
    out = []
    for r in rows or []:
        u = r if isinstance(r, str) else (r.get("url") or r.get("image") or r.get("img") if isinstance(r, dict) else None)
        if u:
            out.append(item(u, "alapi"))
    return out[:limit]


def imgflip_templates() -> list[dict]:
    memes = (get_json("https://api.imgflip.com/get_memes").get("data") or {}).get("memes") or []
    return [item(m["url"], "imgflip", id=m.get("id"), name=m.get("name"), boxes=m.get("box_count"))
            for m in memes]


def memegen_templates() -> list[dict]:
    rows = get_json("https://api.memegen.link/templates/")
    return [item(t.get("blank"), "memegen", id=t.get("id"), name=t.get("name"), lines=t.get("lines"),
                 keywords=", ".join(t.get("keywords") or [])) for t in rows if t.get("blank")]


def memegen_escape(text: str) -> str:
    """memegen.link path escaping (see its README): reserved characters become ~codes."""
    if text == "":
        return "_"
    out = text.replace("_", "__").replace("-", "--")
    for ch, code in (("~", "~t"), ("?", "~q"), ("&", "~a"), ("%", "~p"), ("#", "~h"),
                     ("/", "~s"), ("\\", "~b"), ("<", "~l"), (">", "~g"), ('"', "''"), ("\n", "~n")):
        out = out.replace(ch, code)
    return q(out.replace(" ", "_")).replace("%7E", "~")


def memegen_url(template: str, lines: list[str], ext: str = "png", font: str | None = None) -> str:
    path = "/".join(memegen_escape(t) for t in lines) or "_"
    url = f"https://api.memegen.link/images/{q(template)}/{path}.{ext}"
    if font is None and any(CJK.search(t) for t in lines):
        font = "hgminchob"  # the only hosted font with CJK glyphs; simplified-only glyphs may show as boxes
    return url + (f"?font={font}" if font else "")


def bilibili_hot(limit: int) -> list[dict]:
    body = get_json("https://s.search.bilibili.com/main/hotword")
    return [{"word": r.get("keyword"), "label": r.get("show_name"), "source": "bilibili"}
            for r in (body.get("list") or [])[:limit]]


def rsshub_titles(route: str, limit: int, source: str) -> list[dict]:
    base = os.environ.get("RSSHUB_BASE")
    if not base:
        raise SkipProvider("RSSHUB_BASE not set (self-hosted RSSHub; the public rsshub.app sits behind a bot check)")
    root = ET.fromstring(http_get(base.rstrip("/") + route))
    titles = [t.text.strip() for t in root.iter("title") if t.text][1:]  # first title is the channel's
    return [{"word": t, "source": source} for t in titles[:limit]]


def fabiaoqing_home_tags(limit: int) -> list[dict]:
    """Seasonal tags from fabiaoqing.com's home page (robots.txt allows /, disallows /search/)."""
    html = http_get("https://fabiaoqing.com/").decode("utf-8", "ignore")
    words = re.findall(r'href="//fabiaoqing\.com/search/bqb/keyword/([^"]+)"', html)
    seen, out = set(), []
    for w in words:
        w = urllib.parse.unquote(w)
        if w not in seen:
            seen.add(w)
            out.append({"word": w, "source": "fabiaoqing-home",
                        "browse": "https://fabiaoqing.com/search/bqb/keyword/" + q(w)})
    return out[:limit]


# ---------------------------------------------------------------- chains

def run_chain(steps, want: int):
    """Try providers in order until `want` results; record every attempt."""
    results, tried, seen = [], [], set()
    for name, fn in steps:
        if len(results) >= want:
            break
        try:
            got = fn()
            fresh = [r for r in got if r.get("url", r.get("word")) not in seen]
            seen.update(r.get("url", r.get("word")) for r in fresh)
            results.extend(fresh)
            tried.append({"provider": name, "ok": True, "count": len(fresh)})
        except SkipProvider as e:
            tried.append({"provider": name, "ok": False, "skipped": str(e)})
        except (urllib.error.URLError, OSError, ValueError, RuntimeError, ET.ParseError, KeyError, TypeError) as e:
            tried.append({"provider": name, "ok": False, "error": f"{type(e).__name__}: {e}"})
    return results[:want], tried


def search_steps(query: str, lang: str, kind: str, limit: int):
    zh = lang.startswith("zh")
    if zh:
        return [
            ("apihz-sougou", lambda: apihz(query, limit, "sougou")),
            ("alapi", lambda: alapi(query, limit)),
            ("apihz-baidu", lambda: apihz(query, limit, "baidu")),
            ("apihz-bqb", lambda: apihz(query, limit, "bqb")),
            ("giphy", lambda: giphy(query, kind, limit, "zh-CN")),
            ("klipy", lambda: klipy(query, kind, limit, "cn")),
        ]
    return [
        ("giphy", lambda: giphy(query, kind, limit, lang)),
        ("klipy", lambda: klipy(query, kind, limit)),
        ("memegen-templates", lambda: match_templates(memegen_templates(), query)),
        ("imgflip-templates", lambda: match_templates(imgflip_templates(), query)),
    ]


def match_templates(rows: list[dict], query: str | None) -> list[dict]:
    if not query:
        return rows
    words = [w for w in re.split(r"\W+", query.lower()) if w]
    def hay(r):
        return " ".join(str(r.get(k, "")) for k in ("id", "name", "keywords")).lower()
    return [r for r in rows if all(w in hay(r) for w in words)]


def download(results: list[dict], folder: str) -> None:
    Path(folder).mkdir(parents=True, exist_ok=True)
    for i, r in enumerate(results, 1):
        url = r.get("url")
        if not url:
            continue
        ext = os.path.splitext(urllib.parse.urlparse(url).path)[1][:5] or ".img"
        dest = Path(folder) / f"{i:02d}-{r['source']}{ext}"
        try:
            dest.write_bytes(http_get(url, use_cache=False))
            r["file"] = str(dest)
        except (urllib.error.URLError, OSError) as e:
            r["download_error"] = f"{type(e).__name__}: {e}"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--lang", help="zh or en etc.; default: zh if the query has Chinese characters")
    s.add_argument("--kind", default="gifs", choices=["gifs", "stickers"])
    t = sub.add_parser("trending")
    t.add_argument("--kind", default="gifs", choices=["gifs", "stickers"])
    t.add_argument("--region", help="KLIPY ISO 3166 alpha-2 code, e.g. us, cn")
    sub.add_parser("hot")
    tp = sub.add_parser("templates")
    tp.add_argument("--query")
    m = sub.add_parser("make")
    m.add_argument("template")
    m.add_argument("lines", nargs="*")
    m.add_argument("--ext", default="png", choices=["png", "jpg", "gif", "webp"])
    m.add_argument("--font")
    for sp in (s, t, sub.choices["hot"], tp, m):
        sp.add_argument("--limit", type=int, default=8)
        sp.add_argument("--download", metavar="DIR")
    a = p.parse_args(argv)

    if a.cmd == "make":
        out = {"results": [item(memegen_url(a.template, a.lines, a.ext, a.font), "memegen")], "tried": []}
    elif a.cmd == "search":
        lang = a.lang or ("zh" if CJK.search(a.query) else "en")
        res, tried = run_chain(search_steps(a.query, lang, a.kind, a.limit), a.limit)
        out = {"query": a.query, "lang": lang, "results": res, "tried": tried}
        if lang.startswith("zh"):
            out["browse_manually"] = "https://fabiaoqing.com/search/bqb/keyword/" + q(a.query)
    elif a.cmd == "trending":
        res, tried = run_chain([("giphy", lambda: giphy(None, a.kind, a.limit)),
                                ("klipy", lambda: klipy(None, a.kind, a.limit, a.region))], a.limit)
        out = {"results": res, "tried": tried}
    elif a.cmd == "hot":
        res, tried = run_chain([
            ("rsshub-weibo", lambda: rsshub_titles("/weibo/search/hot", a.limit, "weibo")),
            ("rsshub-bilibili", lambda: rsshub_titles("/bilibili/hot-search", a.limit, "bilibili")),
            ("bilibili-hotword", lambda: bilibili_hot(a.limit)),
            ("fabiaoqing-home", lambda: fabiaoqing_home_tags(a.limit)),
        ], a.limit * 3)
        out = {"results": res, "tried": tried,
               "note": "热搜词不等于梗：先挑出梗类词，再用 search 检索表情包"}
    else:
        res, tried = run_chain([("imgflip", lambda: match_templates(imgflip_templates(), a.query)),
                                ("memegen", lambda: match_templates(memegen_templates(), a.query))], a.limit)
        out = {"results": res, "tried": tried}

    if a.download and out["results"] and a.cmd != "hot":
        download(out["results"], a.download)
    attributions = sorted({r["attribution"] for r in out["results"] if r.get("attribution")})
    if attributions:
        out["must_show"] = attributions
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0 if out["results"] else 1


if __name__ == "__main__":
    sys.exit(main())
