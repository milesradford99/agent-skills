# 来源手册：端点、返回字段、配额与条款

实测日期 2026-12-05（云端环境，`curl` 直连）。“实测”指本次真的发了请求并看到返回；“文档”指只读了官方文档；“报告”指来自用户提供的 2026-12 调研报告、本次未能独立核实。

## 国际 GIF / 贴纸

### GIPHY（需 key）

- 端点：`https://api.giphy.com/v1/{gifs|stickers}/{search|trending|translate|random}`
- 参数：`api_key`；search 用 `q`、`limit`（beta key 最多 50）、`lang`（ISO 639-1，仅 search）；`rating` = `g` / `pg` / `pg-13` / `r`，不传则返回所有分级。translate 用 `s`，random 用 `tag`，各返回一张。
- 返回：`data[]`，每项取 `images.fixed_height.url`（或 `downsized`、`original`），另有 `title`、`url`（GIPHY 页面）、`username`、`rating`。
- 配额（文档）：所有 key 起步都是 beta key，每小时 100 次；生产 key 需提交截图或录屏审核，收费，价格未公开。
- 条款（文档）：在使用 API 的位置醒目展示 "Powered By GIPHY"；尽量给原作者署名；不得用 GIPHY 内容建数据库、目录或索引（报告引述条款原文）。文档还要求 search/trending 从客户端调用，agent 场景属于灰色地带，量小、带署名即可。
- 实测：无效 key 返回 HTTP 401 `Unauthorized`，端点存活。
- 现成 MCP（报告）：`npx -y mcp-server-giphy`（环境变量 `GIPHY_API_KEY`）、`uvx giphy-mcp-server`。

### KLIPY（需 key）

- 原生端点（文档）：`https://api.klipy.com/api/v1/{app_key}/{gifs|stickers|static-memes|clips|emojis}/{search|trending}`
- 参数：`q`、`page`、`per_page`（8–50，默认 24）、`customer_id`（同一用户保持不变）、`locale`（ISO 3166 alpha-2，如 `us`、`cn`）、`content_filter` = `off` / `low` / `medium` / `high`、`format_filter`。另有 `categories`、`search-suggestions/{q}`、`autocomplete/{q}`。
- 返回：`data.data[]`，每项 `file.{hd,md,sm,xs}.{gif,webp,mp4,...}.url`，另有 `title`、`slug`。脚本按 md → sm → hd → xs 取，也兼容 Tenor 形状的 `media_formats`。
- Tenor 兼容：官方迁移指南说把 `tenor.googleapis.com` 换成 `api.klipy.com` 即可，即 `https://api.klipy.com/v2/search?q=…&key=…`。实测该路径存活（无效 key 返回 `The provided API key is invalid.`）。
- 配额（文档）：“While your key is in Testing mode, it is limited to 100 API requests per hour.” 生产 key 需申请，大规模用量定价不透明，部分层级在内容流里插广告。
- 条款（文档）：必须加 KLIPY 品牌署名（官方提供署名素材）。Partner Panel 可开内容过滤、屏蔽关键词。

### Tenor（不可用）

Google 官方通知：2026-01-13 起停止新 key 注册，2026-06-30 起第三方集成全部下线，之后的 API 请求一律报错。Tenor 网站和 Gboard 等 Google 自家产品仍在运行。来源：9to5Google、Shacknews 2026-06-30 报道。

## 英文梗图模板

### Imgflip（`get_memes` 无需 key）

- `GET https://api.imgflip.com/get_memes` → `data.memes[]`：`id`、`name`、`url`、`width`、`height`、`box_count`、`captions`。实测返回 100 个，按热度排。
- `caption_image` 需账号；`search_memes`、`automeme`、`ai_meme` 需 Premium（报告：$9.99/月起）。脚本不调用这些。

### memegen.link（无需 key，MIT 开源，可自托管）

- 模板：`GET https://api.memegen.link/templates/`（实测约 200 个，每项 `id`、`name`、`lines`、`blank`、`example`、`keywords`、`source`）；单个 `GET /templates/{id}`。
- 生成：`https://api.memegen.link/images/{id}/{行1}/{行2}.{png|jpg|gif|webp}`，实测返回图片。自定义底图：`/images/custom/{行1}/{行2}.png?background={图片URL}`。
- 转义：空格写 `_`；`_`→`__`，`-`→`--`，`?`→`~q`，`&`→`~a`，`%`→`~p`，`#`→`~h`，`/`→`~s`，`\`→`~b`，`<`→`~l`，`>`→`~g`，`"`→`''`，换行→`~n`，空行写 `_`。
- 中文：默认字体不带汉字，会显示方框（实测）。`?font=hgminchob`（日文明朝体）能显示大部分汉字，但简体独有字（如“鱼”）仍是方框（实测）。中文多时下载底图 `blank`，本地用 Pillow + 思源黑体/Noto Sans CJK 自己写字。

## 中文表情包检索

### ChineseBQB 开源表情包库（无需 key，排在中文检索第一位）

- 索引（实测 2026-12-05）：`https://zhaoolee.com/ChineseBQB/catalog/search.json`，约 3.3 MB，5887 条；分类目录 `catalog/index.json`。项目 README 说每次发布自动更新。
- 每条：`label`（文件名，通常是“系列编号-图上文字”，如 `罗翔00041-就这`）、`categoryTitle`、`folder`、`src`（相对 `https://zhaoolee.com/ChineseBQB/`）、`thumb`、`width`、`height`、`animated`、`bytes`。
- 好处：有文字标签可以按字面精确挑，有尺寸可以不下载先筛，没有频次限制。短板：多为 240 px 聊天尺寸，新梗少（例如“我真的会谢”“失业”“熊猫头”本次都搜不到）。
- 脚本把索引缓存一天；`CHINESEBQB_INDEX` 可指向本地的 `search.json` 副本，离线也能搜。整库按分类打包在 GitHub Releases（`bqb-downloads`）。
- 仓库没有 LICENSE 文件，图片是网友收集的，权属同样不清。

### 接口盒子 apihz.cn

- 搜狗版（APIID 208，文档更新于 2026-08-30）：`https://cn.apihz.cn/api/img/apihzbqbsougou.php?id=…&key=…&words=…&page=1`，GET/POST，可选 `dkey`（账号开了动态密钥才要）。备用线路 `vip.apihz.cn`。
  - 返回：`{"code":200,"page":"1","res":[直链…]}`。实测图片直链现为 `lizhicdn.search.qq.com`，直接可下载，无防盗链。
- 百度版：`/api/img/apihzbqbbaidu.php`，参数同上，返回多了 `maxpage`、`count`。实测可用，直链在 `img0.baidu.com`。
- 资源库版（ID 207）：`/api/img/apihzbqb.php?…&type=2&words=…&limit=≤20` 搜索，`type=1` 随机。不带 `type` 会报“type参数不正确”（实测）。直链在 `res.apihz.cn`。
- 配额（文档）：免费；注册用户每分钟 10 次、每日不限；钻石会员每分钟 8000+ 次。公共 ID/KEY `88888888` 与所有人共享频次，只能测试。
- 限流（用户试用 2026-12-05）：公共 ID 共享上限约 329 次/分钟，高峰时实际请求超过它，约三分之一的检索返回“调用频次过快”，隔 20 秒重试 3 次仍失败；三条线路（搜狗、百度、资源库）共用同一 ID 的额度，一条被限流其余也一样。脚本因此在限流后跳过其余接口盒子线路。
- 条款（文档）：“仅限个人开发，测试等场景，商用后果自负”，禁止用于违法用途。

### ALAPI 斗图（API ID 69，需 token）

- 端点（实测存活）：`https://v3.alapi.cn/api/doutu?keyword=…&page=1`，token 放请求头 `token:` 或参数 `token=` 都行；`v2.alapi.cn/api/doutu` 也仍响应。不存在的路径返回 404“接口地址不存在”，`doutu` 返回 token 错误，说明路由在。
- 返回字段未能实测（没有 token）。脚本兼容 `data` 为直链数组、`data.list[]`、或含 `url`/`image`/`img` 的对象数组；拿到真 token 后请核对并更新这里。
- 错误码（文档）：10001 token 为空，10002 token 错误，10004 未申请接口（先在控制台申请），10005 次数用完，10010 当日次数用完，429 请求太频繁。
- 免费会员日额度官方未公开。

### 发表情 fabiaoqing.com（只给人工链接）

- 首页可抓（实测 200），robots.txt 允许，首页的时令标签可做热梗来源（脚本 `hot` 的最后一级）。
- 搜索页 `/search/bqb/keyword/{词}`（旧地址 `/search/search/keyword/…` 会 302 过来）能拿到 HTML，但 robots.txt 对所有非 Google 爬虫 `Disallow: /search/`，图片在 `img.soutula.com`，不带本站 Referer 返回 403。所以：不抓搜索页，不伪造 Referer，只把搜索链接给用户自己打开。

### 不用的中文来源

- 斗图啦 doutula.com：`/api/search` 实测返回空列表 `{"status":0,"data":{"list":[]}}`；报告称内容被 SEO 垃圾和不良标题污染。
- 小红书、抖音：动态签名加风控，有爬虫用户被永久封号的报告（MediaCrawler issue #865）。
- 小鸡词典：2023-01-16 起停运。
- 微信、QQ 表情商店：只面向创作者投稿，没有检索接口。

## 中文热梗来源

- B 站热搜词（实测，无需 key）：`https://s.search.bilibili.com/main/hotword` → `list[]`：`keyword`、`show_name`。另一个 `https://api.bilibili.com/x/web-interface/search/square?limit=10` → `data.trending.list[]` 也可用。
- 微博：官方 `weibo.com/ajax/side/hotSearch` 实测 403（需登录 Cookie），不要带用户 Cookie 去调。用自建 RSSHub 的 `/weibo/search/hot`。
- RSSHub：路由 `/weibo/search/hot`、`/bilibili/hot-search`、`/bilibili/popular/all`、`/zhihu/hot`。公共实例 rsshub.app 实测返回 Cloudflare“Just a moment…” 403，必须自建（Docker 一行即可），地址写进 `RSSHUB_BASE`。
- 付费替代（报告）：今日热榜 `api.tophubdata.com`（¥0.01/次起，¥100 起充）、ALAPI tophub 接口。

## 不用的国际来源

- Know Your Meme：无 API，报告实测被 bot 检测拦截。只适合人工查梗的出处。
- Reddit 与 meme-api.com：meme-api.com 实测仍能返回（数据来自 Reddit），但 Reddit 自 2025-11-11 起公开数据 API 需审批，2026-10-31 起不再受理新申请，2027 年起逐步移除未注册访问（TechRepublic 2026-10-02 报道），随时可能失效。
- Imgur：据报道已停止新应用注册，且自 2025-09-30 起封锁英国访问。
- Hugging Face 静态数据集（`REILX/chinese-meme-description-dataset`、`metchee/u-sticker`）：适合做离线语义检索底库，不能反映最新流行。

## 怎么重新核实

```sh
curl -s https://api.imgflip.com/get_memes | head -c 200
curl -s https://api.memegen.link/templates/drake
curl -s "https://cn.apihz.cn/api/img/apihzbqbsougou.php?id=88888888&key=88888888&words=%E7%8C%AB&page=1" | head -c 200
curl -s https://s.search.bilibili.com/main/hotword | head -c 200
curl -s -o /dev/null -w "%{http_code}\n" "https://api.giphy.com/v1/gifs/trending?api_key=x"   # 401 = 存活
curl -s "https://v3.alapi.cn/api/doutu?keyword=a&token=x"                                     # 10002 = 存活
```
