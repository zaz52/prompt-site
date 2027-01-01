# 提示词聚合站（prompt.lyyhome.cv）

公开站，聚合**做图（AI 绘画）+ 做视频（AI 视频）+ 文字提示词**，做图带效果图图库、做视频带预览、文字分好类：
全部/做图/做视频/文字/复刻模板切换、分类/模型/来源筛选、全文搜索、一键复制、变量填空、收藏。
GEO 类提示词不收录；做图/做视频类纯文本无图条目不上站（文字类为纯文本，2026-12-22 Songyu 要求新增）；
成人向与越狱类过滤（2026-12-16 定定位扩容+加视频，2026-12-22 加文字类）。
部署：Cloudflare Worker `prompt-site` + KV namespace `prompt-site-assets`
（cc986acba44848b6bb3fa8fc8a9acf46），自定义域名 prompt.lyyhome.cv
（Workers custom domain API 绑定，未改根域名 lyyhome.cv 的任何记录）。
站长 X：[@ailyy888](https://x.com/ailyy888)（页头右上角、页脚、/about/ 均有链接）
GitHub：https://github.com/zaz52/prompt-site （页头右上角「GitHub 仓库」入口与页脚均有链接；
站点代码 + 脚本 + 规范化数据；原始抓取与生成产物不入库，见 .gitignore。
首页页脚只留站名/条数、站长 X、GitHub 仓库与「来源与许可见关于页」一句，
完整数据源与许可表在本 README 与站内 /about/ 页，2026-12-16 Songyu 定。）
2026-12-16 Songyu 在 github.com 建好空的公开仓库后已按下面「GitHub 同步」推送集入库。）

## 数据（2026-12-22 加文字类后实测）

全站 **20,993 条**：做图 10,715 / 做视频 4,238 / 文字 5,836 / 复刻模板 204（Popost 目录索引，见下）；
带效果图 14,918，带可播视频直链 1,229（其余视频条目带预览图）；
中文 10,247 / English 10,718。跨源按规范化提示词文本去重，同一提示词多图合并。
（注：文字类入管线后去重顺序改为能留下的条目优先，3 条做图/做视频重复条目归到带视频的版本，
做图 10,700→10,697、做视频 4,225→4,228，总量不变。）

文字类来源（2026-12-22 新增，规范化数据在 `data-src/text/*.json`，
由 `scripts/fetch_text_prompts.py` 抓取分类，每日构建自动合并、不会被清掉）：
prompts.chat 英文 TEXT 类 2,810 条（CC0）+ CHENJIAMIAN 中文译本去重后 668 条（CC0；
与 ai-boost 中文版同文的 1,484 条按 ai-boost 计）+ ai-boost 中文文字类 2,358 条（GPL-3.0）。
文字分类：编程开发 1,229 / 其他文字 1,057 / 营销商业 654 / 创意娱乐 634 / 写作文案 395 /
数据分析 362 / 学习教育 342 / 生活助手 341 / 办公效率 301 / 角色扮演 282 / 翻译语言 130 /
提示词技巧 109。跳过：prompts.chat STRUCTURED 类（混生图提示词、质量参差）；
CHENJIAMIAN 仓内 AIPRM 快照（AIPRM 内容权利不清）；L1Xu4n 中文合集（无 LICENSE）；
ai-boost 英文镜像（与中文版同文，避免跨语言重复）。

| 来源 | 许可 | 收录 | 拆分 |
|---|---|---:|---|
| 水仙的AI提示词 shuixian-prompts | 署名使用协议（非商业+署名回链） | 4,901 | 做图 4,901 / 做视频 0 |
| freestylefly/awesome-gpt-image-2 | MIT | 522 | 做图 522 / 做视频 0 |
| YouMind-OpenLab/awesome-gpt-image-2 | CC BY 4.0 | 123 | 做图 123 / 做视频 0 |
| RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts | MIT | 327 | 做图 327 / 做视频 0 |
| VigoZhao/AI-Visual-Prompt-Cookbook | MIT | 344 | 做图 344 / 做视频 0 |
| EvoLinkAI/awesome-gpt-image-2-API-and-Prompts | CC0 1.0 | 441 | 做图 441 / 做视频 0 |
| EvoLinkAI/Awesome-Nano-Banana-3-usecases-library | Apache-2.0 | 69 | 做图 69 / 做视频 0 |
| EvoLinkAI/awesome-ideogram-4.0-prompts | CC BY 4.0 | 16 | 做图 16 / 做视频 0 |
| EvoLinkAI/awesome-mai-image-2.5-prompts | CC BY 4.0 | 19 | 做图 19 / 做视频 0 |
| Pixmind-io/awesome-gpt-image-2-prompts | MIT | 132 | 做图 132 / 做视频 0 |
| Pixmind-io/awesome-midjourney-v7-example-prompts | CC0 1.0 | 62 | 做图 62 / 做视频 0 |
| Pixmind-io/awesome-seedream-5-pro-prompts | MIT | 199 | 做图 199 / 做视频 0 |
| nexu-io/awesome-nano-banana-3-prompts | CC BY 4.0 | 94 | 做图 94 / 做视频 0 |
| ZeroLu/awesome-nanobanana-pro | MIT | 67 | 做图 67 / 做视频 0 |
| YouMind-OpenLab/awesome-nano-banana-pro-prompts | CC BY 4.0 | 120 | 做图 120 / 做视频 0 |
| PicoTrex/Awesome-Nano-Banana-images | Apache-2.0 | 157 | 做图 157 / 做视频 0 |
| jamez-bondos/awesome-gpt4o-images | CC BY 4.0 | 92 | 做图 92 / 做视频 0 |
| ImgEdify/Awesome-GPT4o-Image-Prompts | MIT | 76 | 做图 76 / 做视频 0 |
| useneospark/awesome-gpt-image-2 | CC BY 4.0 | 90 | 做图 90 / 做视频 0 |
| Chang-Hai/awesome-gpt-image-2.5-prompts | CC BY 4.0/MIT（逐条） | 87 | 做图 87 / 做视频 0 |
| op7418/guizang-s-prompt | MIT | 87 | 做图 87 / 做视频 0 |
| BeatAPI/awesome-flux-3-1-prompts | MIT（媒体权利归原作者） | 39 | 做图 39 / 做视频 0 |
| fujc683/awesome-qwen-image-prompts | CC BY 4.0 | 252 | 做图 252 / 做视频 0 |
| molyin-ai/awesome-ai-prompts | MIT（结构/索引，提示词与媒体归原作者） | 1,801 | 做图 0 / 做视频 1,801 |
| ai-boost/awesome-image-video-prompts | GPL-3.0 | 1,264 | 做图 0 / 做视频 1,264 |
| LearnPrompt/awesome-seedance | MIT | 701 | 做图 0 / 做视频 701 |
| fujc683/awesome-seedance-2-5-flash-prompts | CC BY 4.0 | 140 | 做图 0 / 做视频 140 |
| velokey-ai/awesome-seedance-2.5-prompts | CC BY 4.0（提示词归原作者） | 113 | 做图 0 / 做视频 113 |
| YouMind-OpenLab/awesome-seedance-2-prompts | CC BY 4.0 | 102 | 做图 0 / 做视频 102 |
| LichAmnesia/awesome-ad-video-prompts | CC BY 4.0 | 52 | 做图 0 / 做视频 52 |
| ZeroLu/awesome-seedance | MIT | 19 | 做图 0 / 做视频 19 |
| Civitai 公开 API（作者作品） | 版权归原作者，逐条回链 | 1,599 | 做图 1,599 / 做视频 0 |
| YouMind GPT Image 2 提示词库（sitemap 公开页） | CC BY 4.0 | 708 | 做图 708 / 做视频 0 |
| ai-boost/awesome-prompts（生图类） | GPL-3.0 | 3 | 做图 3 / 做视频 0 |
| prompts.chat（f/awesome-chatgpt-prompts，文字类） | CC0 1.0（提示词内容） | 2,810 | 文字 2,810 |
| CHENJIAMIAN/awesome-chatgpt-prompts-zh-CN（中文译本） | CC0 1.0 | 668 | 文字 668（去重后） |
| ai-boost/awesome-prompts（文字类·中文） | GPL-3.0 | 2,358 | 文字 2,358 |
| Popost 复刻模板目录 | Popost License（Apache-2.0+附加条款） | 204 | 复刻模板 204（目录索引） |
| museaigen/awesome-muse-prompts（Muse AI Generator gallery，2026-12-27 Songyu 点名抓取） | MIT（提示词与媒体版权归原作者，逐条回链） | 130 | 做图 12 / 做视频 118（gallery 共 132，2 条与站内重复未收） |
| stretchcloud/awesome-gpt-image-prompt-2.5（Devault，2026-12-28 新增并补完） | MIT（提示词）；图片 Devault 原创预览图，复用回链 figma.com/@devault | 2,363 | 做图 2,363（全库 2,383 条 UI 设计规格提示词；20 条与 apimodels 已收条目同文去重，剩余 1,933 条 2026-12-28 全入；数据拆 stretchcloud-devault.json + -2/-3.json 三份） |
| SurgePix/awesome-gpt-image-2-free-prompts（surgepix.ai，2026-12-28 新增并全入） | MIT（社区提示词与图片版权归原作者，逐条回链原帖） | 8,101 | 做图 8,101（全量 9,329，成人向过滤 377、与站内/台账去重后合格 8,110，管线再去重 9；2026-12-28 Songyu 确认剩余 6,610 一次全入，含 274 条同帖变体按 body 去重保留；数据拆 surgepix.json + surgepix-2..6.json 六份；图床防盗链，前端 referrerpolicy=no-referrer 可加载） |
| apimodels/gpt-image-2-5-prompts（apimodels.app gallery，2026-12-28 新增） | MIT（仅策展/元数据；提示词与图片归原作者，逐条回链） | 189 | 做图 189（全库 238，去重后 189） |
| Scofieldfree/awesome-nano-banana-3-prompts（Infera Lab，2026-12-28 新增） | MIT（工具与编辑贡献；第三方提示词与媒体归原作者，逐条回链） | 49 | 做图 49（全库 49 全收） |
| Li-Evan/awesome-ai-video-prompts（2026-12-28 新增并全入） | CC BY 4.0（须署名，逐条回链原帖） | 4,529 | 做视频 4,529（全库 5,509，合格池 4,530 含仓方复写 remix 档 tags 标 remix-rewrite/creator-full/open-official；2026-12-28 Songyu 确认剩余全部入，数据拆 li-evan-video.json + -2/-3.json，原始仓已删） |
| ofoxai/awesome-ai-video-prompts（2026-12-28 新增） | CC0 1.0 | 184 | 做视频 183 / 做图 1（全库 478，成人向过滤 4，与站内去重后净入 184） |
| nicklaunches/awesome-ai-image-video-prompts（2026-12-28 新增并全入） | 多来源分层（CC BY 4.0/MIT/Apache-2.0/CC0/CDLA-Permissive-2.0 逐条见 tags；缩略图仅热链） | 571 | 做视频 166 / 做图 405（全库 571 全入，剩余 71 条做图 2026-12-28 补入 nicklaunches-video-2.json，原始仓已删） |
| manallen/awesome-ai-video-prompts（2026-12-28 新增） | MIT（上游逐条标 MIT 并保留出处） | 7 | 做视频 7（全库 2,509，合格 878 但绝大多数与站内 LearnPrompt 等重复，净入 7；MiniMax H3 海报相对路径 684 条暂滤） |

Popost 条目（2026-12-17 Songyu 定：自己团队用、不卖钱）：顶部切换新增「🧩 复刻模板」，
数据 `data-src/popost.json`（社区模板 199 + 通用模板 5，中文名/简介/适用场景/平台分类）。
本站只做目录索引，不托管模板文件、不提供下载；每条链接走站长邀请链接
https://popost.ai/?ref=vpgoItxx ，模板在 Popost 使用。页脚与 /about/ 已署名来源。

说明与限制：
- shuixian 成人向大类「（大凶）」853 条及边缘条目已过滤；各新源均做成人向关键词过滤。
- 效果图/视频全部热链原文件，前端图片带 `referrerpolicy="no-referrer"`
  （YouMind 图床带本站 Referer 会 403，不带可加载）。提示词与图片/视频版权归各自原作者，
  每条标注来源/作者并可点回原文；水仙源署名回链在 /about/ 页与本 README
  （非商业+显著署名回链，页脚只留「来源与许可见关于页」链接，不罗列数据源）。
- shuixian 为非商业+显著署名回链协议；molyin 仅结构/索引 MIT、内容归原作者；
  Civitai 为用户作品逐条回链；ai-boost 视频库 GPL-3.0。站点若变现需逐源确认授权。
- YouMind 全量 18,149 条在 CMS 后面（需 API Key/登录，未绕）；本站收的是仓库 123 条
  + sitemap 公开详情页子集 708 条，不是全量。
- 跳过：coldxiangyu163/prompt-vault（无 LICENSE、NSFW 混杂且文本过滤兜不住图像层、
  10% 死链、作者占位过半，整源放弃）；cclank/lanshu 视频库与 jnMetaCode 短片库
  （无预览图/视频，不符合带图规则）；astorie-ai/songguoxs/huntingrin 视频库
  （无许可或明示不授予许可）；gaoren7716 是生图非视频。2026-12-28 十仓复核另跳过：
  Semonxue/awesome-video-prompts（4,479 条带封面视频但全仓无 LICENSE，整源不用，作者补许可后重评）、
  songguoxs（仍无 LICENSE 且 50 案无预览）、jnMetaCode（完整提示词 Mx-Shell All Rights Reserved，
  MIT 模板无预览）、uniqaiapp（CC BY 4.0 但 52 条全无预览）、smartebookshelf（CC BY 4.0 但 30 条全纯文本无预览）。
- fujc-qwen-image 提示词偏模板化（中位约 139 字），已收录，质量弱于其他源。
- molyin 生图部分 1,633 条本轮未产出（只取了视频部分），后续可再扩。
- 做图分类：人像写真 1,989 / 海报封面 1,964 / 动漫二次元 1,307 / 插画艺术 974 / 产品电商 674 / UI与信息图 678 / 角色设定 869 / 随手拍生活 556 / 风景建筑 655 / 风格模板 445 / 游戏 131 / 其他生图 384。
- 做视频分类：电影感运镜 1,346 / 动漫短剧 560 / 产品广告 528 / 人物口播 380 / 风景场景 376 / 特效转场 286 / 角色表演 497 / 其他视频 219。
- 模型筛选（主要）：Seedance 2,928 / GPT Image 2,778 / Flux 775 / Nano Banana 637 / Stable Diffusion 613 / 海螺 598 / Qwen-Image 252 / 即梦 213 / 可灵 210 / Wan 162 / Midjourney 104 / Claude Opus 5.5 72 / GPT-6 Astra 49 / Runway 28。

## 重跑更新（手动）

1. 更新 `data-src/` 各源数据文件（只拉数据文件，别整仓克隆图片仓）：
   - 原有源：shuixian / freestylefly / youmind / raphael / cookbook（路径见 git 历史版 README 说明与 build 脚本注释）
   - 扩容源：`data-src/expansion/<source-id>.json` 为规范化产出（字段 title/body/cat_hint/source/
     source_url/author/model/img/imgs/video/tags/likes/lang），原始数据在 `raw-<source-id>/`；
     视频源 id 在 build_image_data.py 的 VIDEO_SOURCES 里登记，新源许可在 SOURCES 里登记。
2. 文字类更新（不定期）：`python3 scripts/fetch_text_prompts.py`（抓 prompts.chat / 中文译本 / ai-boost 中文文字类，分类后写 `data-src/text/*.json`）
3. `python3 scripts/build_image_data.py`（解析、过滤 GEO/成人向、分类、去重、做图/做视频剔除纯文本、写分片与 meta）
4. `python3 scripts/build_pages.py`（预渲染分类页、/about/、sitemap、robots、llms.txt；清旧分类页）
5. `python3 scripts/deploy.py`（上传 KV、删旧文件、更新 Worker、确认域名绑定）

旧全品类管线 `scripts/build_data.py` 已停用（保留备查，不要再跑）。

## 每日搜集 SOP（多渠道增量，2026-12-16 Songyu 定，2026-12-19 扩渠道）

每天搜集新的做图/做视频提示词，增量入库、部署、同步 GitHub、报告条数。
定时任务负责触发，本节是执行 agent 的操作手册。
2026-12-19 Songyu 明确：不要再抓 @airekeblz 的提示词（整体跳过，已上站保留、待配图不再追）；
来源多找其他地方，不要只盯 X 和 L 站。每天至少覆盖 3 个渠道、轮换。

### 硬规则（与全站一致）

- 每日搜集只收做图 + 做视频提示词；**GEO 不收**。（文字类已于 2026-12-22 上站，
  来自 GitHub 合集批量导入；每日搜集是否加文字类等 Songyu 定，未定前不要往 daily 里写文字条目。）
- 每条必须有效果图；视频条目必须有预览图或可播视频。纯文本不上站（指每日搜集的做图/做视频类）。
- 成人向/NSFW 过滤；每条保留作者与原帖链接（`source_url` 必填，管线会拒绝无链接的每日条目）。
- 单日新增上限 **60 条**，质量优先，宁缺毋滥；同一作者单日最多 5 条防刷屏。
- **整源不用登记（条款禁止，任何轮次都不要收，不要逐条精选绕过）**：
  PromptKite（promptkite.com，条款禁止批量再分发成提示词库）、
  SpacePrompts（spaceprompts.com，禁止聚合再发布）。
  2027-01-01 曾误收 PromptKite 3 条、SpacePrompts 2 条，已删除；
  对应 URL 保留在 `seen-urls.txt` 台账防重抓，后续发现同站条目直接跳过并登记台账。

### 搜集渠道

1. **X**：用 muse-xkit skill（`~/workspace/custom-skills/muse-xkit/SKILL.md`，只读不登录不发帖）
   搜索新帖，关键词中英都搜、轮换组合：
   `GPT Image prompt`、`Nano Banana prompt`、`Seedance prompt`、`Veo prompt`、`Kling prompt`、
   `AI video prompt`、`image prompt`、`即梦提示词`、`可灵提示词`、`生图提示词`、`视频提示词`、
   `AI绘画提示词`。优先带图/带视频、提示词写在正文或跟帖里的帖子；只有图没提示词的不要。
   - **盯号名单（2026-12-28 首抓入库 15 条，每日顺带扫这 7 个号的新帖）**：
     @VoxcatAI（中文插画风格+格斗视频）、@ZunairaSaeedAi（Seedance 奇幻短片，
     提示词在她自己回复里）、@Sairah_0（GPT Image 照片转艺术）、
     @Alina_with_Ai（Seedance 短片）、@Xaroon_x（Seedance 动作片，多数帖是平台推广，
     只收带完整 Prompt 的）、@Alexvhyn（「20000组提示词分享计划」长文连载，
     每期十几二十组成套人像提示词+样图，提示词在 X 长文里、图词顺序可能不一致要逐张对位；
     2026-12-28 Songyu 确认加盯并补抓前 12 期）、
     @rexxarbpk（巴卡虾卡，Grok 迷你讲座+GPT 人像提示词，题材擦边；
     2026-12-29 Songyu 明确破例抓取并加盯，仅此号破例、不改全站成人过滤，
     明显露骨/违规的仍跳过；GPT 帖多为纯提示词无效果图，按 @airekeblz 先例标「待配图」）。
   - **待重试（2026-12-28 时间线通道报错未评估，通道恢复后评估再决定盯不盯）**：
     @AyeshaEvie、@umesh_ai、@LudovicCreator、@yyyole、@laviniavelle。
   - **跳过名单**：@airekeblz（2026-12-19 Songyu 明确整体跳过）、
     @hnrr163487（不发提示词+擦边内衣题材）、@liyue_ai（擦边写真）、
     @azed_ai（只有 Midjourney 风格码、无完整提示词正文）。
2. **L 站（linux.do）**：只读公开帖、不登录。搜「提示词」「生图」「即梦」「可灵」「Seedance」
   「Nano Banana」相关新帖，同样要求带效果图/视频预览 + 完整提示词 + 作者与原帖链接。
   （2026-12-19 实测：search.json 公开接口 403，靠网页搜索找帖；聚合站转述的原帖链接必须
   用 xkit/FxEmbed 回读原帖核对，聚合站有张冠李戴的先例。）
3. **GitHub**：搜新的提示词合集仓库与已有合集的新增内容，写前核实许可证
   （非商业/署名照办、无许可整源不用），挑带效果图/视频的条目，`source` 用 `daily-github`，
   `source_url` 填原帖链接（合集里标注的 X 原帖），tags 记合集仓库名。
4. **Civitai 公开 API / YouMind 公开页**：抓带预览图、提示词完整的公开条目。
   （2026-12-19 实测：Civitai `/api/v1/images` 匿名不再返回 meta 提示词，该渠道暂无可用条目。）
5. **其他公开提示词社区轮换**：Lexica、OpenArt、SeaArt、Liblib、即梦/可灵社区公开页、
   Reddit 相关版块公开帖、HuggingFace 公开数据集。只读公开内容、不登录、不绕付费墙；
   来源页面打不开就换下一个，不要卡住。

### 去重台账（先查再抓）

- 台账：`data-src/daily/seen-urls.txt`（一行一个原帖 URL，已用现有 8,205 个条目原帖链接初始化）。
- 候选先查：`python3 scripts/daily_ledger.py check <URL...>`，只处理 `new` 的。
- 本批处理完把所有评估过的原帖 URL（含被过滤的）登记：
  `python3 scripts/daily_ledger.py add <URL...>`，避免明天重复评估。
- 管线本身还会按提示词文本/图片 URL 跨源去重，台账是第一道防线。

### 增量文件格式

写 `data-src/daily/YYYY-MM-DD.json`（当天日期，已有则合并追加），JSON 数组，
字段与 expansion 规范化格式一致：

```json
[{"title": "简短中文/英文标题", "body": "完整提示词原文",
  "cat_hint": "人像/海报/动漫/电影感运镜/产品广告 等分类提示词",
  "source": "daily-x / daily-linuxdo / daily-github 等（按渠道）",
  "source_url": "原帖链接（必填）", "author": "@作者 或 L站用户名",
  "model": "GPT Image/Nano Banana/Seedance/即梦/可灵/Veo 等（不知道留空）",
  "img": "效果图或视频预览图 URL", "imgs": ["多图时填"],
  "video": "可播视频直链（没有留空）", "tags": [], "likes": 0,
  "lang": "zh 或 en", "kind": "image 或 video"}]
```

### 入库、部署、同步、报告

1. 记录入库前总数：`python3 -c "import json;print(json.load(open('site/data/meta.json'))['total'])"`
2. `python3 scripts/build_image_data.py`（自动合并 daily、跨源去重、GEO/成人向/纯文本过滤）
3. `python3 scripts/build_pages.py`
4. `python3 scripts/deploy.py`（Worker + KV，根域名不动）
5. 验证总数：读本地 `site/data/meta.json`（2026-12-29 起 /data/*.json 有 Turnstile 防护，
   外部直抓 meta.json 会 403，不要用外部 meta 验证）；首页可外部抓取确认新版在。
6. 同步 GitHub 仓库 zaz52/prompt-site（仓库就绪时）：推送变更文件
   （README、scripts、site/index.html、data-src/daily/ 当日增量与台账、data-src/expansion/*.json 规范化数据）。
   绝不推送 token/密码/凭据；原始抓取与生成产物按 .gitignore 排除。
7. 报告：每个渠道各找到几条（写明渠道名）、实际新增几条（做图/做视频拆分）、过滤掉几条及原因、新总数、GitHub 是否同步成功。某渠道查不了如实说明，不编造条数。
   新增为 0 也要如实报告，不灌水。

### GitHub 同步（仓库就绪后）

推送集（连接器实际请求体上限约 5 MB，分小批推）：
`README.md`、`.gitignore`、`site/index.html`、`scripts/*.py`、
`data-src/daily/seen-urls.txt`（及当日增量 JSON）、`data-src/expansion/*.json`（规范化数据文件）、
`data-src/text/*.json`（文字类规范化数据，单文件已拆到 5 MB 以下；
molyin 原单文件 6.45 MB 超连接器上限，已拆为 molyin-1.json + molyin-2.json，
管线按目录加载、入库条数不变）。
不推：原始抓取（data-src 各源目录、expansion/raw-*/、prompt-vault、prompts-chat.csv，约 110 MB，
可从上游重拉）、生成产物（site/data、site/c、site/about、cat-titles.json，build 可重建）、
任何 token/密码/凭据（推前 grep 自查，deploy.py 只用 surrogate、不含真实 token）。

### 上游源同步

除每日搜集外，可不定期拉各开源源数据文件更新（见「重跑更新」），
注意 shuixian 等源的非商业/原作者权利限制，变现需逐源确认授权。

## 反爬防护（2026-12-29 上线）
- `/data/*.json`（含 meta.json）须过 Turnstile：前端勾一次换 30 分钟通行 cookie（ts_pass_prompt，HMAC 签名），无 cookie 直抓返回 403 need_verify；`/api/verify` 校验 token 签发 cookie。
- 限速内存计数：数据接口每 IP 600 次/10 分钟、verify 30 次/10 分钟（单 isolate 近似，不烧 KV）。
- 页面/预渲染分类页/robots/llms 不拦，SEO 面保持开放；数据响应 cache-control 改 private 防共享缓存绕过。
- Turnstile widget lyyhome-sites 已加 prompt.lyyhome.cv 与 workers.dev 域名；secret 只存 Worker secret TURNSTILE_SECRET，deploy.py 已加 keep_bindings secret_text 防部署冲掉。
- 注意：外部脚本直读 meta.json 验证总数会 403，改读本地 site/data/meta.json。
- 空间版内部同步通道（2026-12-29）：空间后端 syncFromSite 动作带 x-space-sync-key 请求头，
  Worker 与 secret SPACE_SYNC_KEY 比对一致才放行 /data/*.json（仍受限速）；无密钥/错密钥照常 403。
  密钥只存 Worker secret、空间后端配置与本机 ~/.secrets/prompt-space-sync-key（600），
  不进前端/GitHub/聊天；轮换时三处同步改（本机文件、Worker secret、空间后端重新编辑）。
