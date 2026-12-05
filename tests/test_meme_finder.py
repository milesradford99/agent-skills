"""Offline tests for the meme-finder fetcher. Run with: python3 -m unittest discover -s tests"""

import io
import json
import os
import sys
import unittest
import urllib.error
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "meme-finder" / "references"))

import meme_fetch as mf  # noqa: E402


def fake_web(routes):
    """Patch http_get: the first route whose key is in the URL answers; others raise URLError."""
    calls = []

    def _get(url, headers=None, use_cache=True):
        calls.append(url)
        for key, body in routes.items():
            if key in url:
                if isinstance(body, Exception):
                    raise body
                return body if isinstance(body, bytes) else json.dumps(body).encode()
        raise urllib.error.URLError("offline")

    return mock.patch.object(mf, "http_get", side_effect=_get), calls


CLEAN_ENV = {k: "" for k in ("GIPHY_API_KEY", "KLIPY_API_KEY", "APIHZ_ID", "APIHZ_KEY", "ALAPI_TOKEN", "RSSHUB_BASE")}


class MemegenTest(unittest.TestCase):
    def test_escaping(self):
        self.assertEqual(mf.memegen_escape("new way?"), "new_way~q")
        self.assertEqual(mf.memegen_escape("a_b-c"), "a__b--c")
        self.assertEqual(mf.memegen_escape("50% #1 a/b"), "50~p_~h1_a~sb")
        self.assertEqual(mf.memegen_escape(""), "_")

    def test_url_and_cjk_font(self):
        self.assertEqual(mf.memegen_url("drake", ["old way", "new way"]),
                         "https://api.memegen.link/images/drake/old_way/new_way.png")
        url = mf.memegen_url("drake", ["上班", "摸鱼"])
        self.assertIn("%E4%B8%8A%E7%8F%AD", url)
        self.assertTrue(url.endswith("?font=hgminchob"))


class ChainTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, CLEAN_ENV)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_chinese_falls_back_and_records_attempts(self):
        p, calls = fake_web({
            "apihzbqbsougou": {"code": 400, "msg": "频次超限"},
            "apihzbqbbaidu": {"code": 200, "res": ["https://img0.baidu.com/a.jpg", "https://img0.baidu.com/b.jpg"]},
        })
        with p:
            res, tried = mf.run_chain(mf.search_steps("猫猫", "zh", "gifs", 2), 2)
        self.assertEqual([r["source"] for r in res], ["apihz-baidu", "apihz-baidu"])
        self.assertIn("公共演示", res[0]["note"])
        states = {t["provider"]: t for t in tried}
        self.assertIn("error", states["apihz-sougou"])
        self.assertIn("skipped", states["alapi"])
        self.assertNotIn("apihz-bqb", states)  # stopped once it had enough
        self.assertIn("id=88888888", calls[0])

    def test_own_apihz_key_has_no_demo_note(self):
        p, calls = fake_web({"apihzbqbsougou": {"code": 200, "res": ["https://x/1.jpg"]}})
        with p, mock.patch.dict(os.environ, {"APIHZ_ID": "123", "APIHZ_KEY": "abc"}):
            res = mf.apihz("猫", 5)
        self.assertNotIn("note", res[0])
        self.assertIn("id=123&key=abc", calls[0])

    def test_giphy_parsing_and_rating(self):
        body = {"data": [{"title": "fine", "url": "https://giphy.com/x", "username": "u", "rating": "g",
                          "images": {"fixed_height": {"url": "https://media.giphy.com/1.gif"}}}]}
        p, calls = fake_web({"api.giphy.com": body})
        with p, mock.patch.dict(os.environ, {"GIPHY_API_KEY": "k", "MEME_RATING": "g"}):
            res = mf.giphy("this is fine", "gifs", 5, "en")
        self.assertEqual(res[0]["url"], "https://media.giphy.com/1.gif")
        self.assertEqual(res[0]["attribution"], "Powered By GIPHY")
        self.assertIn("rating=g", calls[0])
        self.assertIn("/v1/gifs/search?", calls[0])

    def test_klipy_native_and_tenor_shapes(self):
        native = {"file": {"md": {"gif": {"url": "https://static.klipy.com/m.gif"}}}}
        tenor = {"media_formats": {"tinygif": {"url": "https://static.klipy.com/t.gif"}}}
        self.assertEqual(mf.klipy_pick(native), "https://static.klipy.com/m.gif")
        self.assertEqual(mf.klipy_pick(tenor), "https://static.klipy.com/t.gif")
        p, calls = fake_web({"api.klipy.com": {"result": True, "data": {"data": [dict(native, slug="s")]}}})
        with p, mock.patch.dict(os.environ, {"KLIPY_API_KEY": "kk"}):
            res = mf.klipy(None, "stickers", 3, "us")
        self.assertEqual(res[0]["attribution"], "Powered by KLIPY")
        self.assertIn("/api/v1/kk/stickers/trending?", calls[0])
        self.assertIn("content_filter=medium", calls[0])

    def test_alapi_accepts_list_shapes(self):
        for data in (["https://a/1.gif"], {"list": [{"url": "https://a/1.gif"}]}, [{"image": "https://a/1.gif"}]):
            p, _ = fake_web({"alapi.cn": {"success": True, "code": 200, "data": data}})
            with p, mock.patch.dict(os.environ, {"ALAPI_TOKEN": "t"}):
                self.assertEqual(mf.alapi("熊猫头", 3)[0]["url"], "https://a/1.gif")

    def test_alapi_error_raises(self):
        p, _ = fake_web({"alapi.cn": {"success": False, "code": 10010, "message": "每日请求次数已使用完"}})
        with p, mock.patch.dict(os.environ, {"ALAPI_TOKEN": "t"}), self.assertRaises(RuntimeError):
            mf.alapi("熊猫头", 3)

    def test_english_without_keys_uses_templates(self):
        p, _ = fake_web({
            "memegen.link/templates": [{"id": "drake", "name": "Drakeposting", "lines": 2,
                                        "blank": "https://api.memegen.link/images/drake.jpg", "keywords": ["Drake"]}],
            "imgflip.com/get_memes": {"data": {"memes": [{"id": "1", "name": "Two Buttons", "url": "https://i.imgflip.com/a.jpg"}]}},
        })
        with p:
            res, tried = mf.run_chain(mf.search_steps("drake", "en", "gifs", 5), 5)
        self.assertEqual([r["id"] for r in res], ["drake"])
        self.assertEqual(tried[0], {"provider": "giphy", "ok": False, "skipped": "GIPHY_API_KEY not set"})

    def test_hot_words_from_bilibili_and_fabiaoqing(self):
        html = ('<a href="//fabiaoqing.com/search/bqb/keyword/%E6%89%93%E5%B7%A5%E4%BA%BA">'
                '<a href="//fabiaoqing.com/search/bqb/keyword/%E6%89%93%E5%B7%A5%E4%BA%BA">').encode()
        p, _ = fake_web({
            "s.search.bilibili.com": {"code": 0, "list": [{"keyword": "韩立", "show_name": "韩立获得庚精"}]},
            "fabiaoqing.com/": html,
        })
        with p:
            res, tried = mf.run_chain([("bili", lambda: mf.bilibili_hot(5)),
                                       ("fbq", lambda: mf.fabiaoqing_home_tags(5))], 10)
        self.assertEqual([r["word"] for r in res], ["韩立", "打工人"])

    def test_rsshub_parses_rss_titles(self):
        rss = (b"<rss><channel><title>chan</title><item><title>A</title></item>"
               b"<item><title>B</title></item></channel></rss>")
        p, calls = fake_web({"/weibo/search/hot": rss})
        with p, mock.patch.dict(os.environ, {"RSSHUB_BASE": "http://rss.local/"}):
            res = mf.rsshub_titles("/weibo/search/hot", 5, "weibo")
        self.assertEqual([r["word"] for r in res], ["A", "B"])
        self.assertEqual(calls[0], "http://rss.local/weibo/search/hot")


class CliTest(unittest.TestCase):
    def test_make_prints_url_and_no_attribution_needed(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = mf.main(["make", "drake", "a", "b"])
        out = json.loads(buf.getvalue())
        self.assertEqual(rc, 0)
        self.assertEqual(out["results"][0]["url"], "https://api.memegen.link/images/drake/a/b.png")
        self.assertNotIn("must_show", out)

    def test_trending_without_keys_exits_1(self):
        buf = io.StringIO()
        with mock.patch.dict(os.environ, CLEAN_ENV), redirect_stdout(buf):
            rc = mf.main(["trending"])
        self.assertEqual(rc, 1)
        self.assertEqual(len(json.loads(buf.getvalue())["tried"]), 2)


if __name__ == "__main__":
    unittest.main()
