#!/usr/bin/env python3
"""Find memes, GIFs, stickers and meme templates through official or semi-official APIs.

Standard library only (Pillow, when installed, adds perceptual-hash dedupe and contact
sheets). Every provider that fails, is rate limited or has no key is reported under
`tried`, never guessed, and the next provider in the chain is used.

Usage:
    python3 meme_fetch.py search 我真的会谢 [--limit 8] [--download DIR] [--min-size 300] [--sheet]
    python3 meme_fetch.py batch 就这 真香 佩服 --download DIR      # many words at once, in parallel
    python3 meme_fetch.py batch --file words.txt --download DIR
    python3 meme_fetch.py search "this is fine" --lang en
    python3 meme_fetch.py trending [--kind gifs|stickers] [--region us]
    python3 meme_fetch.py hot                      # Chinese trending words (B站 / 微博 via RSSHub)
    python3 meme_fetch.py templates [--query drake]
    python3 meme_fetch.py make drake "上班" "摸鱼"   # memegen.link URL, no key

With --download (or --min-size), candidates are downloaded in parallel with retries,
named by their real format, filtered by size, and near-duplicates are dropped.

Environment variables (all optional; providers without one are skipped):
    GIPHY_API_KEY, KLIPY_API_KEY, APIHZ_ID + APIHZ_KEY, ALAPI_TOKEN, RSSHUB_BASE,
    CHINESEBQB_INDEX (local copy of ChineseBQB catalog/search.json; default: fetch it, cached a day),
    MEME_RATING (GIPHY rating, default pg), KLIPY_CONTENT_FILTER (default medium),
    APIHZ_RPM (requests per minute to apihz, default 10), MEME_RATE_WAITS (seconds, default "8,20"),
    MEME_CACHE_DIR, MEME_CACHE_TTL (seconds, default 3600)
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import struct
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = "meme-finder/0.2 (+https://github.com/milesradford99/agent-skills)"
TIMEOUT = 20
APIHZ_PUBLIC = "88888888"  # shared demo id/key on apihz.cn: everyone shares its rate limit; tests only
CHINESEBQB_BASE = "https://zhaoolee.com/ChineseBQB/"
CJK = re.compile(r"[㐀-鿿]")
DOWNLOAD_WORKERS = 8
DUP_DISTANCE = 10  # max Hamming distance between 64-bit dHashes to call two images the same

ATTRIBUTION = {
    "giphy": "Powered By GIPHY",
    "klipy": "Powered by KLIPY",
}  # required by their API terms; Imgflip and memegen ask for none (memegen stamps its own mark)


class SkipProvider(Exception):
    """Provider not configured (no key); not an error."""


class RateLimited(RuntimeError):
    """Provider says we are calling too often."""


# ---------------------------------------------------------------- HTTP, throttle, cache

_throttle_lock = threading.Lock()
_next_slot: dict[str, float] = {}


def throttle(host: str, per_minute: float) -> None:
    """Space calls to one host so parallel searches stay under its per-minute limit."""
    if per_minute <= 0:
        return
    gap = 60.0 / per_minute
    with _throttle_lock:
        now = time.monotonic()
        slot = max(now, _next_slot.get(host, 0.0))
        _next_slot[host] = slot + gap
    if slot > now:
        time.sleep(slot - now)


def cache_dir() -> Path:
    return Path(os.environ.get("MEME_CACHE_DIR") or Path.home() / ".cache" / "meme-finder")


def _fetch(url: str, headers: dict | None, retries: int) -> bytes:
    """GET with retries on dropped connections, 429 and 5xx (1s, 3s, 7s ...)."""
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == retries:
                raise
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError):
            if attempt == retries:
                raise
        time.sleep(2 ** (attempt + 1) - 1)
    raise AssertionError("unreachable")


def http_get(url: str, headers: dict | None = None, use_cache: bool = True,
             retries: int = 2, ttl: int | None = None) -> bytes:
    """GET with a short-lived cache, so repeated asks stay inside hourly quotas."""
    ttl = int(os.environ.get("MEME_CACHE_TTL", "3600")) if ttl is None else ttl
    path = cache_dir() / hashlib.sha256(url.encode()).hexdigest()
    if use_cache and ttl > 0 and path.exists() and time.time() - path.stat().st_mtime < ttl:
        return path.read_bytes()
    body = _fetch(url, headers, retries)
    if use_cache and ttl > 0:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
        except OSError:
            pass
    return body


def get_json(url: str, headers: dict | None = None, **kw):
    return json.loads(http_get(url, headers, **kw))


def q(s: str) -> str:
    return urllib.parse.quote(s, safe="")


def item(url: str, source: str, **extra) -> dict:
    out = {"url": url, "source": source}
    if source in ATTRIBUTION:
        out["attribution"] = ATTRIBUTION[source]
    out.update({k: v for k, v in extra.items() if v not in (None, "")})
    return out


def rate_waits() -> list[float]:
    raw = os.environ.get("MEME_RATE_WAITS", "8,20")
    return [float(x) for x in raw.split(",") if x.strip()]


# ---------------------------------------------------------------- providers

def chinesebqb_index() -> list[dict]:
    local = os.environ.get("CHINESEBQB_INDEX")
    if local:
        return json.loads(Path(local).read_text(encoding="utf-8"))
    return get_json(CHINESEBQB_BASE + "catalog/search.json", ttl=86400)


def chinesebqb(query: str, limit: int, min_size: int = 0) -> list[dict]:
    """Tagged, sized, unthrottled: ChineseBQB's open catalog (file names carry the caption)."""
    words = [w for w in re.split(r"[\s,，、]+", query) if w]
    out = []
    for e in chinesebqb_index():
        hay = f"{e.get('label', '')} {e.get('categoryTitle', '')} {e.get('folder', '')}"
        if not all(w in hay for w in words):
            continue
        if min_size and min(e.get("width") or 0, e.get("height") or 0) < min_size:
            continue
        out.append(item(urllib.parse.urljoin(CHINESEBQB_BASE, e["src"]), "chinesebqb",
                        title=e.get("label"), category=e.get("categoryTitle"),
                        width=e.get("width"), height=e.get("height"), animated=e.get("animated")))
    # captions that match the query exactly come first ("罗翔00041-就这" before "就这样吧")
    out.sort(key=lambda r: (not str(r.get("title", "")).endswith(query), len(str(r.get("title", "")))))
    return out[:limit]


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


def apihz_public() -> bool:
    return not (os.environ.get("APIHZ_ID") and os.environ.get("APIHZ_KEY"))


def apihz(query: str, limit: int, variant: str = "sougou") -> list[dict]:
    public = apihz_public()
    uid, key = (APIHZ_PUBLIC, APIHZ_PUBLIC) if public else (os.environ["APIHZ_ID"], os.environ["APIHZ_KEY"])
    base = "https://cn.apihz.cn/api/img/"
    if variant == "bqb":
        url = f"{base}apihzbqb.php?id={uid}&key={key}&type=2&words={q(query)}&limit={min(limit, 20)}"
    else:
        url = f"{base}apihzbqb{variant}.php?id={uid}&key={key}&words={q(query)}&page=1"
    waits = rate_waits()
    for attempt in range(len(waits) + 1):
        throttle("apihz", float(os.environ.get("APIHZ_RPM", "10")))
        body = get_json(url, use_cache=attempt == 0)
        if str(body.get("code")) == "200":
            break
        msg = str(body.get("msg") or body.get("code"))
        if not re.search(r"频次|频繁|过快|上限", msg):
            raise RuntimeError(f"apihz {variant}: {msg}")
        if attempt == len(waits):
            raise RateLimited(f"apihz {variant}: {msg} (waited {sum(waits):.0f}s)")
        time.sleep(waits[attempt])
    note = "公共演示 ID，与所有人共享频次，仅限测试" if public else None
    return [item(u, f"apihz-{variant}", note=note) for u in (body.get("res") or [])[:limit]]


def alapi(query: str, limit: int) -> list[dict]:
    token = os.environ.get("ALAPI_TOKEN")
    if not token:
        raise SkipProvider("ALAPI_TOKEN not set")
    url = f"https://v3.alapi.cn/api/doutu?keyword={q(query)}&page=1"
    body = get_json(url, headers={"token": token})
    if body.get("code") == 429:
        raise RateLimited(f"alapi: {body.get('message')}")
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
    return [item(m["url"], "imgflip", id=m.get("id"), name=m.get("name"), boxes=m.get("box_count"),
                 width=m.get("width"), height=m.get("height")) for m in memes]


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
    shared_limit_hit = False
    for name, fn in steps:
        if len(results) >= want:
            break
        if shared_limit_hit and name.startswith("apihz"):
            tried.append({"provider": name, "ok": False,
                          "skipped": "same apihz ID already rate limited; set APIHZ_ID/APIHZ_KEY for your own quota"})
            continue
        try:
            got = fn()
            fresh = [r for r in got if r.get("url", r.get("word")) not in seen]
            seen.update(r.get("url", r.get("word")) for r in fresh)
            results.extend(fresh)
            tried.append({"provider": name, "ok": True, "count": len(fresh)})
        except SkipProvider as e:
            tried.append({"provider": name, "ok": False, "skipped": str(e)})
        except RateLimited as e:
            shared_limit_hit = shared_limit_hit or name.startswith("apihz")
            tried.append({"provider": name, "ok": False, "rate_limited": str(e)})
        except (urllib.error.URLError, OSError, ValueError, RuntimeError, ET.ParseError, KeyError, TypeError) as e:
            tried.append({"provider": name, "ok": False, "error": f"{type(e).__name__}: {e}"})
    return results[:want], tried


def search_steps(query: str, lang: str, kind: str, limit: int, min_size: int = 0):
    if lang.startswith("zh"):
        return [
            ("chinesebqb", lambda: chinesebqb(query, limit, min_size)),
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


# ---------------------------------------------------------------- image checks

def sniff(data: bytes) -> str | None:
    """Real format from the file header, not the URL."""
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:2] == b"BM":
        return "bmp"
    if data[4:8] == b"ftyp":
        return "mp4"
    return None


def image_size(data: bytes) -> tuple[int, int] | None:
    """(width, height) from the header for jpg, png, gif, webp and bmp; None if unknown."""
    kind = sniff(data)
    try:
        if kind == "png":
            return struct.unpack(">II", data[16:24])
        if kind == "gif":
            return struct.unpack("<HH", data[6:10])
        if kind == "bmp":
            w, h = struct.unpack("<ii", data[18:26])
            return w, abs(h)
        if kind == "webp":
            chunk = data[12:16]
            if chunk == b"VP8X":
                return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
            if chunk == b"VP8 ":
                w, h = struct.unpack("<HH", data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if chunk == b"VP8L":
                b = int.from_bytes(data[21:25], "little")
                return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
        if kind == "jpg":
            i = 2
            while i + 9 < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
                    i += 1 if marker == 0xFF else 2
                    continue
                seg = struct.unpack(">H", data[i + 2:i + 4])[0]
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w, h
                i += 2 + seg
    except struct.error:
        return None
    return None


def trim_border(g):
    """Crop the flat margin (same colour as the top-left pixel), so padded copies hash alike."""
    from PIL import Image, ImageChops
    bg = Image.new("L", g.size, g.getpixel((0, 0)))
    diff = ImageChops.difference(g, bg).point(lambda v: 255 if v > 60 else 0)
    box = diff.getbbox()
    return g.crop(box) if box and (box[2] - box[0]) * (box[3] - box[1]) > 64 else g


def dhash(data: bytes) -> int | None:
    """64-bit difference hash; needs Pillow. Survives resizing and recompression."""
    try:
        import io
        import warnings
        from PIL import Image
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with Image.open(io.BytesIO(data)) as im:
                im.seek(0)
                rgba = im.convert("RGBA")
                g = Image.alpha_composite(Image.new("RGBA", rgba.size, "white"), rgba).convert("L")
                g = trim_border(g).resize((9, 8))
                px = list(g.get_flattened_data() if hasattr(g, "get_flattened_data") else g.getdata())
    except Exception:  # Pillow missing or image unreadable
        return None
    bits = 0
    for row in range(8):
        for col in range(8):
            bits = (bits << 1) | (px[row * 9 + col] > px[row * 9 + col + 1])
    return bits


def _download_one(r: dict, dest_stem: Path) -> dict:
    try:
        data = http_get(r["url"], use_cache=False, retries=3)
    except (urllib.error.URLError, OSError) as e:
        r["download_error"] = f"{type(e).__name__}: {e}"
        return r
    kind = sniff(data)
    if kind is None:
        r["download_error"] = "not an image (unknown file header)"
        return r
    path = dest_stem.with_suffix("." + kind)
    path.write_bytes(data)
    r.update(file=str(path), format=kind, bytes=len(data))
    size = image_size(data)
    if size:
        r["width"], r["height"] = size
    r["_sha"] = hashlib.sha256(data).hexdigest()
    r["_dhash"] = dhash(data)
    return r


def finalize(results: list[dict], limit: int, folder: str | None, min_size: int, dedupe: bool) -> dict:
    """Download in parallel, drop broken, small and duplicate images, keep the best `limit`."""
    tmp = None
    if not folder:
        tmp = tempfile.mkdtemp(prefix="meme-")
        folder = tmp
    Path(folder).mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(DOWNLOAD_WORKERS) as pool:
        list(pool.map(lambda ir: _download_one(ir[1], Path(folder) / f"{ir[0]:02d}-{ir[1]['source']}"),
                      enumerate(results, 1)))
    kept, dropped = [], {"download_failed": 0, "too_small": 0, "duplicate": 0}
    for r in results:
        if "file" not in r:
            dropped["download_failed"] += 1
            continue
        w, h = r.get("width") or 0, r.get("height") or 0
        if min_size and w and h and min(w, h) < min_size:
            dropped["too_small"] += 1
            Path(r["file"]).unlink(missing_ok=True)
            continue
        twin = None
        if dedupe:
            for k in kept:
                if k["_sha"] == r["_sha"] or (
                        k["_dhash"] is not None and r["_dhash"] is not None
                        and bin(k["_dhash"] ^ r["_dhash"]).count("1") <= DUP_DISTANCE):
                    twin = k
                    break
        if twin is None:
            kept.append(r)
            continue
        dropped["duplicate"] += 1
        if w * h > (twin.get("width") or 0) * (twin.get("height") or 0):  # keep the larger copy
            Path(twin["file"]).unlink(missing_ok=True)
            kept[kept.index(twin)] = r
        else:
            Path(r["file"]).unlink(missing_ok=True)
    for r in kept[limit:]:
        Path(r["file"]).unlink(missing_ok=True)
    kept = kept[:limit]
    failed = [r for r in results if "download_error" in r][:5]
    for r in kept:
        r.pop("_sha", None)
        r.pop("_dhash", None)
        if tmp:
            r.pop("file", None)
    if tmp:
        for f in Path(tmp).iterdir():
            f.unlink(missing_ok=True)
        os.rmdir(tmp)
    return {"results": kept, "dropped": dropped,
            "download_errors": [{"url": r["url"], "error": r["download_error"]} for r in failed],
            "dedupe": "perceptual (Pillow)" if dedupe and dhash_available() else ("exact bytes" if dedupe else "off")}


def dhash_available() -> bool:
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


def contact_sheet(results: list[dict], path: str, cell: int = 200) -> str | None:
    """One numbered grid image of the downloaded results, so they can be checked in one look."""
    files = [r["file"] for r in results if r.get("file")]
    if not files or not dhash_available():
        return None
    from PIL import Image, ImageDraw
    cols = min(4, len(files))
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), "white")
    draw = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        try:
            with Image.open(f) as im:
                im.seek(0)
                th = im.convert("RGB")
                th.thumbnail((cell - 8, cell - 8))
        except Exception:
            continue
        x, y = (i % cols) * cell, (i // cols) * cell
        sheet.paste(th, (x + (cell - th.width) // 2, y + (cell - th.height) // 2))
        draw.rectangle([x, y, x + 26, y + 18], fill="black")
        draw.text((x + 4, y + 3), str(i + 1), fill="white")
    sheet.save(path, quality=85)
    return path


# ---------------------------------------------------------------- commands

def do_search(query: str, a, folder: str | None) -> dict:
    lang = a.lang or ("zh" if CJK.search(query) else "en")
    filtering = bool(folder or a.min_size)
    want = a.limit * 3 if filtering else a.limit  # over-fetch so filters still leave enough
    res, tried = run_chain(search_steps(query, lang, a.kind, want, a.min_size), want)
    out = {"query": query, "lang": lang, "results": res, "tried": tried}
    if filtering and res:
        out.update(finalize(res, a.limit, folder, a.min_size, not a.no_dedupe))
        if folder and a.sheet:
            out["sheet"] = contact_sheet(out["results"], str(Path(folder) / "sheet.jpg"))
    else:
        out["results"] = res[:a.limit]
    if lang.startswith("zh"):
        out["browse_manually"] = "https://fabiaoqing.com/search/bqb/keyword/" + q(query)
        if apihz_public() and any(t["provider"].startswith("apihz") for t in tried):
            out["hint"] = "apihz 用的是公共演示 ID，常被限流；免费注册 apihz.cn 后设置 APIHZ_ID/APIHZ_KEY"
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    b = sub.add_parser("batch", help="search many words in parallel; with --download each gets a subfolder")
    b.add_argument("queries", nargs="*")
    b.add_argument("--file", help="one search word per line")
    b.add_argument("--workers", type=int, default=4)
    for sp in (s, b):
        sp.add_argument("--lang", help="zh or en etc.; default: zh if the query has Chinese characters")
        sp.add_argument("--kind", default="gifs", choices=["gifs", "stickers"])
        sp.add_argument("--min-size", type=int, default=0, help="drop images whose shorter side is below N px")
        sp.add_argument("--no-dedupe", action="store_true")
        sp.add_argument("--sheet", action="store_true", help="also write sheet.jpg, a numbered grid (needs Pillow)")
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
    for sp in (s, b, t, sub.choices["hot"], tp, m):
        sp.add_argument("--limit", type=int, default=8)
        sp.add_argument("--download", metavar="DIR")
    a = p.parse_args(argv)

    if a.cmd == "make":
        out = {"results": [item(memegen_url(a.template, a.lines, a.ext, a.font), "memegen")], "tried": []}
    elif a.cmd == "search":
        out = do_search(a.query, a, a.download)
    elif a.cmd == "batch":
        queries = list(a.queries)
        if a.file:
            queries += [ln.strip() for ln in Path(a.file).read_text(encoding="utf-8").splitlines() if ln.strip()]
        queries = list(dict.fromkeys(queries))
        if not queries:
            p.error("batch needs words or --file")

        def one(word):
            sub_dir = str(Path(a.download) / re.sub(r'[\\/:*?"<>|\s]+', "_", word)) if a.download else None
            return do_search(word, a, sub_dir)

        with cf.ThreadPoolExecutor(max(1, a.workers)) as pool:
            per_word = list(pool.map(one, queries))
        empty = [o["query"] for o in per_word if not o["results"]]
        out = {"searches": per_word, "results": [r for o in per_word for r in o["results"]],
               "empty": empty}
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

    if a.download and out["results"] and a.cmd in ("trending", "templates", "make"):
        out.update(finalize(out["results"], a.limit, a.download, 0, True))
    attributions = sorted({r["attribution"] for r in out["results"] if r.get("attribution")})
    if attributions:
        out["must_show"] = attributions
    try:
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        print()
    except BrokenPipeError:
        pass
    return 0 if out["results"] else 1


if __name__ == "__main__":
    sys.exit(main())
