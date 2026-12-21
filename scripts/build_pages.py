#!/usr/bin/env python3
"""Prerender category pages, about page, sitemap.xml, robots.txt, llms.txt (image+video+text prompt site)."""
import shutil
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
BASE = "https://prompt.lyyhome.cv"
meta = json.load(open(os.path.join(SITE, "data", "meta.json"), encoding="utf-8"))
titles = json.load(open(os.path.join(ROOT, "cat-titles.json"), encoding="utf-8"))

CSS = """body{margin:0;background:#0d0b1e;color:#f4f1ff;font:16px/1.7 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:900px;margin:0 auto;padding:36px 20px 70px}a{color:#4de3ff}
h1{font-size:38px;line-height:1.25}.muted{color:#b9b0dd}
.cta{display:inline-block;background:linear-gradient(90deg,#ff5e8a,#ffb347);color:#2a1020;font-weight:900;
padding:13px 30px;border-radius:999px;text-decoration:none;margin:14px 0 26px}
li{margin:7px 0}footer{margin-top:50px;border-top:1px solid #372a6b;padding-top:18px;color:#b9b0dd;font-size:15px}"""

def page(title, desc, body, canonical):
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website"><style>{CSS}</style></head>
<body><div class="wrap">{body}
<footer><a href="/">← 回提示词聚合站首页</a> · <a href="/about/">来源与许可</a> · 站长 X：<a href="https://x.com/ailyy888" target="_blank" rel="noopener">𝕏 @ailyy888</a> · <a href="https://github.com/zaz52/prompt-site" target="_blank" rel="noopener">GitHub 仓库</a></footer>
</div></body></html>"""

shutil.rmtree(os.path.join(SITE, "c"), ignore_errors=True)
urls = [BASE + "/", BASE + "/about/"]
for c in meta["categories"]:
    total = c["counts"]["zh"] + c["counts"]["en"]
    items = "".join(f"<li>{html.escape(t)}</li>" for t in titles.get(c["slug"], []))
    if c.get("kind") == "template":
        body = f"""<h1>{html.escape(c['name'])}目录 · Popost</h1>
<p class="muted">共 {total:,} 条，来源 <a href="https://popost.ai/?ref=vpgoItxx">Popost</a>：把爆款视频和图文帖复刻成自己的内容。本站只做目录索引（名称、简介、适用场景、平台），模板本身在 Popost 使用，不在本站下载。</p>
<a class="cta" href="/?kind=template&cat={c['slug']}">打开{c['name']}目录 →</a>
<h2>精选条目</h2><ul>{items}</ul>"""
        d = os.path.join(SITE, "c", c["slug"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(
            f"{c['name']}目录 · Popost · 提示词聚合站",
            f"Popost 复刻模板目录共 {total} 条，名称、简介、适用场景与平台分类索引，点开到 Popost 使用。",
            body, f"{BASE}/c/{c['slug']}/"))
        urls.append(f"{BASE}/c/{c['slug']}/")
        continue
    if c.get("kind") == "text":
        body = f"""<h1>{html.escape(c['name'])}文字提示词大全</h1>
<p class="muted">共 {total:,} 条（中文 {c['counts']['zh']:,} · English {c['counts']['en']:,}），聚合自 GitHub 开源文字提示词合集，注明来源与许可，填空一键复制，粘进 ChatGPT / Claude / Gemini 等对话模型就能用。</p>
<a class="cta" href="/?kind=text&cat={c['slug']}">打开{c['name']}文字提示词，挑一条复制 →</a>
<h2>精选条目</h2><ul>{items}</ul>"""
        d = os.path.join(SITE, "c", c["slug"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(
            f"{c['name']}文字提示词大全 · 提示词聚合站",
            f"{c['name']}分类共 {total} 条文字提示词，聚合 GitHub 开源合集，分类搜索一键复制。",
            body, f"{BASE}/c/{c['slug']}/"))
        urls.append(f"{BASE}/c/{c['slug']}/")
        continue
    kind_word = "做视频" if c.get("kind") == "video" else "生图"
    body = f"""<h1>{html.escape(c['name'])}{kind_word}提示词大全</h1>
<p class="muted">共 {total:,} 条（中文 {c['counts']['zh']:,} · English {c['counts']['en']:,}），聚合自开源{kind_word}提示词库，带效果图{'与预览视频' if kind_word=='做视频' else ''}，注明来源，一键复制。</p>
<a class="cta" href="/?kind={c.get('kind','image')}&cat={c['slug']}">打开{c['name']}图库，挑图复制 →</a>
<h2>精选条目</h2><ul>{items}</ul>"""
    d = os.path.join(SITE, "c", c["slug"])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(
        f"{c['name']}{kind_word}提示词大全 · 提示词聚合站",
        f"{c['name']}分类共 {total} 条{kind_word}提示词，带效果图，聚合开源库，分类搜索一键复制。",
        body, f"{BASE}/c/{c['slug']}/"))
    urls.append(f"{BASE}/c/{c['slug']}/")

src_rows = "".join(
    f'<li><a href="{s["url"]}">{html.escape(s["name"])}</a> — 许可 {html.escape(s["license"])}，本站收录 {s["count"]:,} 条</li>'
    for s in meta["sources"])
about = f"""<h1>来源与许可</h1>
<p>站长 X：<a href="https://x.com/ailyy888" target="_blank" rel="noopener">𝕏 @ailyy888</a> · GitHub 仓库：<a href="https://github.com/zaz52/prompt-site" target="_blank" rel="noopener">github.com/zaz52/prompt-site</a>（数据源与许可在仓库 README 亦有完整说明）。本站每天从 X 与 L 站（LINUX DO）公开帖搜集新的做图/做视频提示词增量入库，每条保留作者与原帖链接。</p>
<p>本站聚合做图（AI 绘画）、做视频（AI 视频）与文字提示词：公开授权的开源库去重、分类后提供效果图图库、视频预览、文字提示词分类浏览、搜索与一键复制。
付费与闭源站内容不收录，GEO 类提示词不收录，成人向与越狱类提示词过滤。每条都标注来源，可点回原文；提示词与图片版权归各自原作者，请按各自许可使用。</p>
<p>本项目基于「水仙的AI提示词」（<a href="https://github.com/BaYue-SYJ/shuixian-prompts">github.com/BaYue-SYJ/shuixian-prompts</a>）的数据二次开发整理，按其署名使用协议注明来源并回链；该源为非商业使用，商业用途需取得原作者书面授权。</p>
<ul>{src_rows}</ul>
<p class="muted">说明：跨源按规范化提示词文本去重，同一提示词的多张效果图会合并到一条里。
做图/做视频类纯文本无图条目不上站，视频条目带预览图或可播视频；文字类为纯文本提示词，按写作文案、编程开发、办公效率、营销商业、学习教育、角色扮演、生活助手、数据分析、翻译语言、创意娱乐、提示词技巧等分类。效果图与视频均为热链原文件。</p>
<p>「复刻模板」分类为 <a href="https://popost.ai/?ref=vpgoItxx">Popost</a> 模板的目录索引（名称、简介、适用场景、平台），本站不托管模板文件，点开到 Popost 使用。</p>
<p>全站共 {meta['total']:,} 条：做图 {meta.get('image_total',0):,} 条、做视频 {meta.get('video_total',0):,} 条、文字 {meta.get('text_total',0):,} 条、复刻模板 {meta.get('template_total',0):,} 条，{len(meta['categories'])} 个分类。</p>"""
os.makedirs(os.path.join(SITE, "about"), exist_ok=True)
open(os.path.join(SITE, "about", "index.html"), "w", encoding="utf-8").write(page(
    "来源与许可 · 提示词聚合站", "本站聚合的开源做图、做视频与文字提示词库来源、许可与收录条数说明。", about, BASE + "/about/"))

open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8").write(
    f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
_cats = "、".join(c["name"] for c in meta["categories"])
open(os.path.join(SITE, "llms.txt"), "w", encoding="utf-8").write(
    "# 提示词聚合站\n"
    "> AI 提示词库：做图提示词带效果图、做视频提示词带预览、文字提示词分好类，"
    "可搜索、按分类浏览、填空一键复制。"
    f"收录做图 {meta.get('image_total',0):,} 条、做视频 {meta.get('video_total',0):,} 条、"
    f"文字 {meta.get('text_total',0):,} 条、复刻模板 {meta.get('template_total',0):,} 条，"
    f"共 {meta['total']:,} 条，每日更新。\n"
    f"> 分类：{_cats}。\n"
    "- 首页：https://prompt.lyyhome.cv/\n"
    "- 文字提示词：https://prompt.lyyhome.cv/?kind=text\n"
    "- 来源与许可：https://prompt.lyyhome.cv/about/\n"
    "- 作者 X：https://x.com/ailyy888\n")
print("pages:", len(urls))
