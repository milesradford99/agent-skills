# 公开信源清单

核对日期：2026-12-09。「自动访问」一列记录的是从智能体环境访问的结果：**可用**表示能直接取数；**拦截**表示返回 403 或超时，这类来源要改用搜索拿媒体转述，并把结果标为 [E]。这些都是公开来源，网址和接口随时可能变化，引用任何数字都要写数据日期。

标签沿用 SKILL.md 第 2 步的定义：[D] 一手或可复算，[E] 第三方估计或转述，[R] 传闻。

## 1. 流动性与利率

| 数据 | 来源 | 标签 | 自动访问 | 说明 |
|---|---|---|---|---|
| 美债名义收益率曲线 | [美国财政部 Daily Treasury Par Yield Curve](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve) | D | 可用 | CSV 接口格式：`https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{年}/all?type=daily_treasury_yield_curve&field_tdr_date_value={年}&page&_format=csv` |
| 美债实际收益率（TIPS） | 同上，`type=daily_treasury_real_yield_curve` | D | 可用 | 实际利率是黄金和长久期成长股的关键分母 |
| 盈亏平衡通胀、信用利差、美元、金融条件 | [FRED](https://fred.stlouisfed.org/)：`T10YIE`（10 年盈亏平衡通胀）、`BAMLC0A0CM`（投资级利差）、`BAMLH0A0HYM2`（高收益利差）、`DTWEXBGS`（广义美元）、`NFCI`（芝加哥联储金融条件指数）、`WALCL`（美联储资产负债表）、`RRPONTSYD`（逆回购）、`WTREGEN`（财政部 TGA 账户） | D | 慢或超时 | CSV：`https://fred.stlouisfed.org/graph/fredgraph.csv?id={代码}`。超时就搜索代码名加月份 |
| 美债拍卖结果 | [Fiscal Data auctions_query 接口](https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?sort=-auction_date&page[size]=10) | D | 可用（curl 要加 `-g`） | 看投标倍数、尾差（tail）、间接认购比例 |
| SOFR 和回购利率 | [纽约联储参考利率](https://www.newyorkfed.org/markets/reference-rates/sofr) | D | 可用 | 回购利率异常上跳是美元流动性紧张的早期信号 |
| FOMC 日程、声明、点阵图 | [美联储 FOMC 日历](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) | D | 可用 | 议息前后 5 个交易日内会触发置信度封顶 |
| 加息或降息隐含概率 | [CME FedWatch](https://www.cmegroup.com/markets/interest-rates/cme-fedwatch-tool.html) | E | 拦截 | 搜索 `FedWatch {月份} rate hike probability`；不同媒体的口径要对上日期 |
| 美国 CPI、PCE、非农 | [BLS](https://www.bls.gov/)、[BEA](https://www.bea.gov/) | D | BLS 拦截 | 搜索 `CPI {月份} core month over month`；记录环比，不只记同比 |
| 欧央行、日央行 | [欧央行会议日历](https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html)、[日本银行](https://www.boj.or.jp/en/) | D | 欧央行可用 | 判断「是不是只有美国在收紧」 |
| 期货持仓结构 | [CFTC 持仓报告（COT）](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm) | D | 可用 | 每周五发布周二数据；看美债、黄金、原油的投机净头寸 |
| 黄金 ETF 流量、央行购金 | [世界黄金协会 Goldhub](https://www.gold.org/goldhub/data/gold-etfs-holdings-and-flows) | D/E | 可用 | 央行购金是季度数据，滞后较多 |
| 原油库存 | [EIA 周度石油报告](https://www.eia.gov/petroleum/supply/weekly/) | D | 可用 | 地缘冲突期间同时看运价和保险费 |
| 油运运价 | [上海航运交易所](https://www.sse.net.cn/)（中国进口原油运价等指数） | D | 可用 | 波罗的海交易所、克拉克森的数据收费，只能拿媒体转述 [E] |
| 基本金属库存 | [上海期货交易所](https://www.shfe.com.cn/)（周度库存）、[LME](https://www.lme.com/) | D | 上期所可用，LME 拦截 | LME 库存和注销仓单搜索媒体转述 |

## 2. 信用

| 数据 | 来源 | 标签 | 自动访问 | 说明 |
|---|---|---|---|---|
| 投资级和高收益利差 | FRED `BAMLC0A0CM`、`BAMLH0A0HYM2` | D | 慢 | 看趋势和速度，单日跳动不算扩散 |
| 单个发行人的 CDS | 没有免费的一手来源 | E | — | 只能用媒体转述（彭博、路透、财联社），标 [E]，记下期限和单位（基点还是百分比，前付费还是利差） |
| 公司债收益率和价格 | [FINRA TRACE 查询](https://www.finra.org/finra-data/fixed-income) | D | 未测 | 用来交叉核对媒体说的「某债收益率 X%」 |
| 财报里的融资和承诺 | [SEC EDGAR 全文检索](https://efts.sec.gov/LATEST/search-index?q=%22purchase%20obligations%22&forms=10-Q) | D | 全文检索接口可用，公司页拦截 | 检索 `purchase obligations`、`remaining performance obligations`、`non-cancelable` 等字段 |
| ABS 和私募信贷发行推迟 | 媒体 | E/R | — | 搜索 `ABS postponed data center {月份}`、`private credit {月份} redemption` |
| 评级变动 | 标普、穆迪、惠誉新闻稿 | D | 未测 | 负面观察和展望下调也算信号 |

## 3. 杠杆与仓位

| 数据 | 来源 | 标签 | 自动访问 | 说明 |
|---|---|---|---|---|
| A 股两融余额（汇总） | [东方财富 RPTA_RZRQ_LSHJ 接口](https://datacenter-web.eastmoney.com/api/data/v1/get?reportName=RPTA_RZRQ_LSHJ&columns=ALL&source=WEB&sortColumns=dim_date&sortTypes=-1&pageNumber=1&pageSize=5) | D | 可用 | 比价格晚一个交易日 |
| 沪市两融明细 | [上交所融资融券](https://www.sse.com.cn/market/othersdata/margin/sum/) | D | 可用 | 深交所网站从本环境连接超时 |
| 平均维持担保比例、强平规则 | 中证金融、证监会、交易所公告；券商月报 | D/E | — | 搜索 `平均维持担保比例 {月份}` |
| 指数、成交额 | [中证指数](https://www.csindex.com.cn/)、交易所行情 | D | 可用 | 成交额要和自身近一年中位数比，不看绝对数 |
| ETF 份额和成交 | 上交所 ETF 规模数据、东方财富 | D | 可用 | 份额变化反映申赎，成交放大不等于净流入 |
| 基金规模和申赎 | [中国基金业协会](https://www.amac.org.cn/)、基金定期报告 | D | 可用 | 季度数据，滞后 |
| 限售股解禁 | 东方财富「限售解禁」数据、交易所公告 | D | — | 看未来两周的规模和集中度 |
| 韩国信用融资余额、投资者预托金 | [韩国金融投资协会 KOFIA](https://freesis.kofia.or.kr/) | D | 超时 | 搜索 `신용거래융자 잔고 {月份}`、`투자자예탁금 {月份}` 或英文 `Korea margin loans` |
| 韩国市场数据、杠杆 ETF 成交 | [韩国交易所 KRX 数据](https://data.krx.co.kr/) | D | 可用 | 杠杆 ETF 成交占比高，是被动去杠杆放大波动的前兆 |
| 对冲基金净杠杆和行业买卖 | 高盛、摩根士丹利主经纪商（prime brokerage）报告 | E | — | 不公开，只能拿媒体转述；不同机构的口径不能相加 |
| 期权到期和季末再平衡 | 交易所日历、媒体估算 | E | — | 估算的到期规模和再平衡金额差异很大，只作背景 |

## 4. 政策

| 数据 | 来源 | 标签 | 自动访问 | 说明 |
|---|---|---|---|---|
| 国务院常务会议、政策文件 | [中国政府网](https://www.gov.cn/) | D | 可用 | 优先读原文，不读二次解读 |
| 央行货币政策、金融数据 | [中国人民银行](https://www.pbc.gov.cn/) | D | 可用 | 社融和信贷数据每月中旬发布 |
| 统计数据 | [国家统计局数据](https://www.stats.gov.cn/sj/) | D | 可用 | CPI、PPI、工业、地产 |
| 债券收益率 | [中债收益率](https://yield.chinabond.com.cn/)、[中国货币网](https://www.chinamoney.com.cn/) | D | 可用 | 国内实际利率用名义利率减 CPI 或 PPI，两个口径都算 |
| 证监会规则 | [证监会](https://www.csrc.gov.cn/) | D | 未测 | 两融、减持、IPO 节奏 |
| 美国出口管制规则 | [Federal Register 接口（BIS）](https://www.federalregister.gov/api/v1/documents.json?conditions[agencies][]=industry-and-security-bureau&per_page=10) | D | 可用（curl 要加 `-g`） | 记下 RIN 编号、生效日、适用范围和豁免条件 |
| 美国财政和债务上限 | [Fiscal Data](https://fiscaldata.treasury.gov/) | D | 可用 | 临时拨款到期、债务上限节点 |

## 5. 产业供需

| 数据 | 来源 | 标签 | 自动访问 | 说明 |
|---|---|---|---|---|
| A 股公告、投资者关系活动记录 | [巨潮资讯](https://www.cninfo.com.cn/) | D | 可用 | 调研纪要以公司发布的记录表为准，网传版本标 [R] |
| 互动问答 | [深交所互动易](https://irm.cninfo.com.cn/)、[上证 e 互动](https://sns.sseinfo.com/) | D | 可用 | 公司回答常常模糊，只记明确表述 |
| 台湾上市公司月营收 | [公开资讯观测站 MOPS](https://mops.twse.com.tw/mops/web/t21sc04_ifrs) | D | 可用 | 台积电、覆铜板、电子布、被动元件厂的月营收，是跟踪产业链最快的公开数据 |
| 美股财报、电话会 | 公司投资者关系网站、SEC EDGAR | D | EDGAR 公司页拦截 | 指引、在手订单、采购承诺、毛利率 |
| 存储现货和合约价 | [TrendForce 新闻中心](https://www.trendforce.com/presscenter/news)、[DRAMeXchange](https://www.dramexchange.com/) | E | 可用 | 免费部分只有新闻稿和部分现货价 |
| 全球半导体销售 | [WSTS](https://www.wsts.org/)、SIA、SEMI | D/E | WSTS 可用，SIA 和 SEMI 拦截 | 设备出货数据搜索媒体转述 |
| 韩国出口（半导体） | [韩国关税厅](https://www.customs.go.kr/) 每月 1 日、11 日、21 日的旬度出口数据 | D | 可用 | 韩国半导体出口是全球存储景气的高频指标 |
| 中国 PMI | 国家统计局；财新/标普 PMI | D/E | 标普页面拦截 | 两个口径的样本不同，并读 |
| 农产品（如生猪） | [农业农村部](https://www.moa.gov.cn/)、[大连商品交易所](https://www.dce.com.cn/) | D | 农业农村部可用，大商所超时 | 能繁母猪存栏是月度数据 |
| 卖方研报 | 券商研究所公众号、发现报告、慧博等平台 | E | 多数收费 | 先找原文，再看摘要；摘要里的数字要回到原文核对 |
| 行业价格（化工、金属、电子材料） | 百川盈孚、卓创、上海有色网（SMM） | E | 多数收费 | 只能拿免费快讯和媒体转述 |
| 专家交流、渠道调研 | 不公开 | R | — | 除非有公司公告或数据印证，否则一律按传闻处理 |

## 6. 隐含波动率

`references/vol_study.py` 会下载 Cboe 的数据，算出当前分位、VIX 期限结构、实现波动与隐含波动的对比，以及历史基准率。用法见 `references/frameworks.md` 的「隐含波动率」一节。

| 数据 | 来源 | 标签 | 自动访问 | 说明 |
|---|---|---|---|---|
| 美股和跨资产波动率指数 | [Cboe 历史数据 CSV](https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv)。把文件名里的 `VIX` 换成其他代码即可：`VIX9D`、`VIX3M`、`VXN`（纳指 100）、`VXFXI`（美股上市中国大盘股 ETF）、`VXEEM`（新兴市场 ETF）、`OVX`（原油）、`GVZ`（黄金）、`SPX`（标普 500 本身） | D | 可用（会重定向，curl 要加 `-L`） | VIX 从 1990 年开始，SPX 从 1975 年开始，其余大多从 2009–2011 年开始。SPX 是价格指数，不含股息 |
| 美债隐含波动率（MOVE） | ICE 编制，没有免费的一手来源 | E | — | 搜索 `MOVE index {日期}`；股票、原油、黄金、美债的隐含波动率同时飙升是抽流动性的佐证 |
| 港股隐含波动率（VHSI） | [港交所恒指波幅指数介绍页](https://www.hkex.com.hk/Products/Listed-Derivatives/Equity-Index/Hang-Seng-Index-(HSI)/HSI-Volatility-Index-Futures?sc_lang=zh-HK) | D/E | 未测 | 2011 年 2 月起计算。批量历史数据需要付费（如 Barchart），Investing.com 的数据条款禁止转载；只取当日读数，标 [E] |
| 韩股隐含波动率（VKOSPI） | 韩国交易所 [KRX 数据](https://data.krx.co.kr/) | D | 未找到可确认的下载入口 | 搜索 `VKOSPI {日期}` |
| A 股期权隐含波动率 | 上证 50ETF 波动率指数（iVX）已于 2018 年 2 月停发；清华五道口编制过基于沪深 300 期权的 CIMV，是否仍在更新未确认；券商期权周报会给出沪深 300、上证 50、中证 1000 股指期权的隐含波动率 | E | — | A 股没有可长期回测的公开隐含波动率序列，这一项只能看当期读数，不能做基准率 |
| 美股上市中国资产的替代读数 | Cboe `VXFXI` | D | 可用 | 衡量的是美股市场对中国大盘股的波动预期，不等于 A 股本土期权的隐含波动率 |

## 搜索关键词

每条都加上当月月份，能用中英文的都用。结果太旧时，换更深的搜索模式。

- **流动性**：`美债 10年 收益率 {日期}`、`10-year Treasury yield {date}`、`dollar index {date}`、`TIPS real yield {month}`
- **利率预期**：`FedWatch {month}`、`美联储 加息概率 {月份}`、`OIS pricing Fed {month}`
- **信用**：`{发行人} CDS {月份}`、`high yield spread {month}`、`AI data center debt {month}`、`private credit {month}`
- **杠杆**：`两融余额 {日期}`、`平均维持担保比例 {月份}`、`强平 {月份}`、`Korea margin debt {month}`、`leveraged ETF Korea {month}`
- **仓位**：`hedge fund net leverage Goldman prime {month}`、`股票型ETF 成交额 {日期}`、`固收+ 赎回 {月份}`
- **政策**：`国常会 {月份} 资本市场`、`政治局会议 {月份}`、`BIS rule {month} semiconductor`、`Treasury refunding {month}`
- **产业**：`{产品} 涨价函 {月份}`、`{产品} 交期 {月份}`、`{产品} 稼动率 {月份}`、`{公司} 月营收 {月份}`、`{product} contract price {month} TrendForce`
- **估值**：`沪深300 市盈率 分位 {月份}`、`S&P 500 forward PE {month}`、`EPS revisions {month}`
- **波动率**：`MOVE index {date}`、`VHSI {日期}`、`VKOSPI {date}`、`股指期权 隐含波动率 周报 {月份}`、`50ETF期权 隐含波动率 {月份}`

## 数据陷阱

- **转载链**：很多网站转同一条匿名消息，十条结果可能只有一个来源。追到最早的出处再计数。
- **旧文混入**：搜索引擎常把往年的文章排在前面。逐条检查发布日期。
- **盘中和收盘**：很多「著名点位」是盘中价。判断阶段用收盘价。
- **滞后**：两融晚一个交易日；基金规模和央行购金按季度；PMI、社融按月。写清每个数字的数据日期。
- **单位**：CDS 有基点和百分比（含前付费）两种写法；韩国数据单位常是万亿韩元；ETF 份额常以万份计。换算前先确认单位。
- **口径不可加总**：不同投行的资金流、仓位估算口径不同，不能相加，也不能直接比较。
- **年化收入**：ARR 和 run-rate 由公司自定义，不同公司之间不可比，也不等于确认收入。
- **会计变化**：资本开支或自由现金流的「下调」，有时来自会计规则变化，要看是否有剔除后的口径。
- **不合理的数字**：先问它在量级上是否可能成立，例如某类产品「一周跌 90%」、某行业「订单增长 10 倍」。不合理的先放进「未采纳」一栏。
