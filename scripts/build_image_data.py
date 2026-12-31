#!/usr/bin/env python3
"""Build image-prompt dataset for prompt.lyyhome.cv (生图提示词聚合站).

Sources (open / public, attribution kept per entry; GEO prompts excluded):
  1. BaYue-SYJ/shuixian-prompts        data-src/shuixian/shuixian-unified/data/prompts.part*.json
     Custom attribution license: non-commercial use with prominent credit + link back;
     prompt/image copyright belongs to original authors. Adult category （大凶） excluded.
  2. freestylefly/awesome-gpt-image-2 data-src/freestylefly/cases.json (MIT)
  3. YouMind-OpenLab/awesome-gpt-image-2 data-src/youmind/README_zh.md (CC BY 4.0)
  4. RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts data-src/raphael/cms-materials.json (MIT)
  5. VigoZhao/AI-Visual-Prompt-Cookbook data-src/cookbook/{catalog.json,styles/*.json} (MIT)
  6. ai-boost/awesome-prompts image category only, zh+en (GPL-3.0), no images
  7. f/prompts.chat IMAGE rows only (CC0), no images
Skipped: coldxiangyu163/prompt-vault (no LICENSE file in repo; images mostly Civitai
hotlinks with NSFW models mixed in) - license unclear, do not aggregate.
"""
import csv, hashlib, json, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data-src")
OUT = os.path.join(ROOT, "site", "data")
csv.field_size_limit(sys.maxsize)

CATEGORIES = [
    ("portrait", "人像写真", "image"), ("poster", "海报封面", "image"),
    ("anime", "动漫二次元", "image"), ("illustration", "插画艺术", "image"),
    ("product", "产品电商", "image"), ("ui", "UI与信息图", "image"),
    ("character", "角色设定", "image"), ("snapshot", "随手拍生活", "image"),
    ("landscape", "风景建筑", "image"), ("style", "风格模板", "image"),
    ("game", "游戏", "image"), ("other", "其他生图", "image"),
    ("v-film", "电影感运镜", "video"), ("v-anime", "动漫短剧", "video"),
    ("v-ads", "产品广告", "video"), ("v-talk", "人物口播", "video"),
    ("v-scene", "风景场景", "video"), ("v-fx", "特效转场", "video"),
    ("v-character", "角色表演", "video"), ("v-other", "其他视频", "video"),
    ("t-writing", "写作文案", "text"), ("t-coding", "编程开发", "text"),
    ("t-office", "办公效率", "text"), ("t-marketing", "营销商业", "text"),
    ("t-education", "学习教育", "text"), ("t-roleplay", "角色扮演", "text"),
    ("t-life", "生活助手", "text"), ("t-data", "数据分析", "text"),
    ("t-language", "翻译语言", "text"), ("t-creative", "创意娱乐", "text"),
    ("t-prompting", "提示词技巧", "text"), ("t-other", "其他文字", "text"),
    ("remake", "复刻模板", "template"),
]
CAT_NAME = {slug: name for slug, name, _ in CATEGORIES}
CAT_KIND = {slug: kind for slug, _, kind in CATEGORIES}
# expansion source ids that are video-only (filled from verified source reports)
VIDEO_SOURCES = {
    "molyin-ai/awesome-ai-prompts", "ai-boost/awesome-image-video-prompts",
    "LearnPrompt/awesome-seedance", "fujc683/awesome-seedance-2-5-flash-prompts",
    "velokey-ai/awesome-seedance-2.5-prompts", "YouMind-OpenLab/awesome-seedance-2-prompts",
    "LichAmnesia/awesome-ad-video-prompts", "ZeroLu/awesome-seedance",
}

EXCLUDE_TITLE = re.compile(
    r"(?<![A-Za-z])GEO(?![a-z])|AI引用|AI搜索|答案空间|信源|权威化|AI友好|AI答案生成|ERE框架|品牌知识资产|营销范式转型"
    r"|大凶|诱惑|腿比命长|NSFW|nude|naked|erotic|hentai", re.I)

MODEL_RULES = [
    ("Seedance", r"seedance"),
    ("可灵", r"可灵|kling"),
    ("Veo", r"\bveo\b"),
    ("Sora", r"\bsora\b"),
    ("海螺", r"海螺|hailuo|minimax"),
    ("Wan", r"\bwan\s*[0-9]|wanxiang|万相"),
    ("Runway", r"runway|gen-[34]"),
    ("Pika", r"\bpika\b"),
    ("Luma", r"\bluma\b|dream machine"),
    ("Nano Banana", r"nano\s*banana|gemini|香蕉"),
    ("GPT Image", r"gpt[\s-]*image|chatgpt|openai|gpt-?4o|gpt-?5"),
    ("Midjourney", r"midjourney|\bmj\b|--ar\s|--v\s*\d"),
    ("Flux", r"\bflux\b"),
    ("即梦", r"即梦|jimeng|seedream"),
    ("豆包", r"豆包|doubao"),
    ("Stable Diffusion", r"stable diffusion|sdxl"),
]

def norm_hash(text):
    norm = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", (text or "").lower())
    return hashlib.sha1(norm.encode()).hexdigest()

def has_zh(s):
    return bool(re.search(r"[\u4e00-\u9fff]", s or ""))

def detect_model(title, body, default=""):
    text = (title + " " + (body or "")[:400]).lower()
    for name, pat in MODEL_RULES:
        if re.search(pat, text, re.I):
            return name
    return default

entries, stats, dropped = [], Counter(), Counter()

def add(title, body, cat, source, source_url, img="", imgs=None, author="",
        model="", tags=None, likes=0, w=0, h=0, lang=None, kind=None, video=""):
    title = re.sub(r"\s+", " ", (title or "")).strip()[:160]
    body = (body or "").strip()
    if EXCLUDE_TITLE.search(title):
        dropped[source + "-excluded"] += 1
        return
    if len(body) < 10 or not title:
        dropped[source] += 1
        return
    if lang is None:
        lang = "zh" if has_zh(title) else "en"
    imgs = [i for i in (imgs or ([img] if img else [])) if i]
    if kind is None:
        kind = CAT_KIND.get(cat, "video" if video else "image")
    if cat not in CAT_NAME or CAT_KIND.get(cat) != kind:
        cat = {"video": "v-other", "text": "t-other"}.get(kind, "other")
    entries.append({
        "id": norm_hash(source + title + body)[:12],
        "title": title, "body": body, "cat": cat, "kind": kind,
        "video": video or "",
        "lang": lang, "source": source, "source_url": source_url,
        "author": author or "", "model": model or detect_model(title, body),
        "img": imgs[0] if imgs else "", "imgs": imgs[:6],
        "tags": [t for t in (tags or []) if t][:8],
        "likes": likes or 0, "w": w or 0, "h": h or 0,
        "_h": norm_hash(body),
    })

# ---- 1. shuixian （水仙的AI提示词）, zh, with images ----
SHUIXIAN_CAT = {
    "动漫二次元": "anime", "海报广告": "poster", "人物写真": "portrait",
    "随手拍": "snapshot", "插画艺术": "illustration", "产品电商": "product",
    "车辆机械3D": "landscape", "游戏": "game", "建筑空间场景": "landscape",
    "其他/未归类": "other",
}
shui_dir = os.path.join(SRC, "shuixian", "shuixian-unified", "data")
sub_major = {}
cats_file = os.path.join(shui_dir, "categories.json")
if os.path.exists(cats_file):
    for sub, info in json.load(open(cats_file, encoding="utf-8")).items():
        sub_major[sub] = info.get("major", "")
for part in (1, 2, 3):
    path = os.path.join(shui_dir, f"prompts.part{part}.json")
    if not os.path.exists(path):
        continue
    for r in json.load(open(path, encoding="utf-8")):
        stats["shuixian"] += 1
        major = sub_major.get(r.get("category"), "")
        if major == "（大凶）":
            dropped["shuixian-adult"] += 1
            continue
        cat = SHUIXIAN_CAT.get(major, "other")
        if r.get("category") in ("角色板or三视图",):
            cat = "character"
        if r.get("category") in ("logo", "直播画面", "旅游攻略"):
            cat = "ui"
        imgs = []
        for p in [r.get("image")] + (r.get("images") or []):
            if p:
                url = "https://r2.qqsrc.com/" + p.lstrip("/")
                if url not in imgs:
                    imgs.append(url)
        add(r.get("title"), r.get("prompt"), cat, "shuixian",
            "https://github.com/BaYue-SYJ/shuixian-prompts",
            imgs=imgs, likes=r.get("likes", 0), w=r.get("w", 0), h=r.get("h", 0),
            tags=[r.get("category")] + (r.get("styles") or []) + (r.get("themes") or []),
            lang="zh")

# ---- 2. freestylefly awesome-gpt-image-2 (MIT), with images ----
FREE_CAT = {
    "Architecture & Spaces": "landscape", "Brand & Logos": "ui",
    "Characters & People": "character", "Charts & Infographics": "ui",
    "Documents & Publishing": "ui", "History & Classical Themes": "illustration",
    "Illustration & Art": "illustration", "Other Use Cases": "other",
    "Photography & Realism": "portrait", "Posters & Typography": "poster",
    "Products & E-commerce": "product", "Scenes & Storytelling": "illustration",
    "UI & Interfaces": "ui",
}
free_path = os.path.join(SRC, "freestylefly", "cases.json")
if os.path.exists(free_path):
    data = json.load(open(free_path, encoding="utf-8"))
    for c in data.get("cases", []):
        stats["freestylefly"] += 1
        img = c.get("image") or ""
        if img.startswith("/images/"):
            img = "https://raw.githubusercontent.com/freestylefly/awesome-gpt-image-2/main/data" + img
        add(c.get("title"), c.get("prompt"), FREE_CAT.get(c.get("category"), "other"),
            "freestylefly", c.get("sourceUrl") or "https://github.com/freestylefly/awesome-gpt-image-2",
            img=img, author=c.get("sourceLabel", ""), model="GPT Image",
            tags=[c.get("category")] + (c.get("styles") or []))

# ---- 3. YouMind awesome-gpt-image-2 README_zh (CC BY 4.0), with images ----
YOUMIND_CAT = [
    (r"头像|人像|自拍|网红|模特|团体|情侣", "portrait"),
    (r"海报|传单|缩略图|封面", "poster"),
    (r"信息图|教育视觉|App|网页|社交媒体", "ui"),
    (r"产品|电商", "product"), (r"游戏", "game"),
    (r"动漫|漫画|Q版|Q萌", "anime"), (r"角色", "character"),
    (r"3D|等距|像素", "landscape"),
]
ym_path = os.path.join(SRC, "youmind", "README_zh.md")
if os.path.exists(ym_path):
    text = open(ym_path, encoding="utf-8", errors="replace").read()
    for sec in re.split(r"\n### No\.\s*\d+:\s*", text)[1:]:
        stats["youmind"] += 1
        title = sec.split("\n", 1)[0].strip()
        pm = re.search(r"#### 📝 提示词\s*```[a-zA-Z]*\n(.*?)```", sec, re.S)
        imgs = re.findall(r'<img src="(https://cms-assets\.youmind\.com/[^"]+)"', sec)
        src_m = re.search(r"\*\*来源:\*\* \[.*?\]\((https?://[^)]+)\)", sec)
        author_m = re.search(r"\*\*作者:\*\* \[(.*?)\]", sec)
        cat = "illustration"
        for pat, c in YOUMIND_CAT:
            if re.search(pat, title):
                cat = c
                break
        add(title, pm.group(1) if pm else "", cat, "youmind",
            src_m.group(1) if src_m else "https://github.com/YouMind-OpenLab/awesome-gpt-image-2",
            imgs=imgs, author=author_m.group(1) if author_m else "",
            model="GPT Image", lang="zh")

# ---- 4. Raphael cms-materials (MIT), with images ----
RAPHAEL_CAT = {
    "posters-typography": "poster", "characters-consistency": "character",
    "brand-products": "product", "svg-design-assets": "ui",
    "interiors-architecture": "landscape", "infographics": "ui",
    "markup-edits": "ui", "gif-animation": "illustration",
}
rap_path = os.path.join(SRC, "raphael", "cms-materials.json")
if os.path.exists(rap_path):
    data = json.load(open(rap_path, encoding="utf-8"))
    for it in data.get("items", []):
        stats["raphael"] += 1
        add(it.get("title"), it.get("prompt"),
            RAPHAEL_CAT.get(it.get("category"), "other"), "raphael",
            it.get("source_url") or "https://github.com/RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts",
            img=it.get("image_url", ""), author=it.get("author", ""),
            model=detect_model(it.get("title", ""), it.get("notes", ""), "GPT Image"))


# Raphael curated source-cases + prompts (same repo, MIT)
for fname in ("source-cases.json", "prompts.json"):
    path = os.path.join(SRC, "raphael", fname)
    if not os.path.exists(path):
        continue
    for it in json.load(open(path, encoding="utf-8")):
        if it.get("status") != "published":
            continue
        stats["raphael"] += 1
        title = (it.get("title") or {}).get("zh-CN") or (it.get("title") or {}).get("en", "")
        if fname == "source-cases.json":
            entries_p = (it.get("prompt") or {}).get("entries") or []
            body = "\n\n".join(e.get("text", "") for e in entries_p)
            imgs = ["https://raw.githubusercontent.com/RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts/main/" + m["path"]
                    for m in it.get("media", []) if m.get("kind") in ("image", "poster") and m.get("path")]
            src_url = (it.get("source") or {}).get("url") or "https://github.com/RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts"
            author = (it.get("source") or {}).get("author", "")
        else:
            body = it.get("prompt", "")
            prev = (it.get("preview") or {}).get("path", "")
            imgs = ["https://raw.githubusercontent.com/RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts/main/" + prev] if prev else []
            src_url = "https://github.com/RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts"
            author = ""
        add(title, body, RAPHAEL_CAT.get(it.get("category"), "other"), "raphael",
            src_url, imgs=imgs, author=author, model="GPT Image", lang="zh")

# ---- 5. VigoZhao AI-Visual-Prompt-Cookbook styles (MIT), with preview images ----
cook_dir = os.path.join(SRC, "cookbook")
catalog_path = os.path.join(cook_dir, "catalog.json")
if os.path.exists(catalog_path):
    catalog = json.load(open(catalog_path, encoding="utf-8"))
    summaries = {s["slug"]: (s.get("summary_i18n") or {}).get("zh-CN", "")
                 for s in catalog.get("styles", [])}
    styles_dir = os.path.join(cook_dir, "styles")
    for fn in sorted(os.listdir(styles_dir)) if os.path.isdir(styles_dir) else []:
        if not fn.endswith(".json"):
            continue
        stats["cookbook"] += 1
        try:
            d = json.load(open(os.path.join(styles_dir, fn), encoding="utf-8"))
        except Exception:
            dropped["cookbook"] += 1
            continue
        slug = d.get("style_slug") or fn[:-5]
        body = d.get("prompt_template") or ""
        if d.get("negative_prompt"):
            body += "\n\nNegative prompt: " + d["negative_prompt"]
        title = d.get("style_name") or slug
        zh = summaries.get(slug, "")
        if zh:
            title = title + " · " + zh[:40]
        add(title, body, "style", "cookbook",
            f"https://github.com/VigoZhao/AI-Visual-Prompt-Cookbook/tree/main/styles/{slug}",
            img=f"https://raw.githubusercontent.com/VigoZhao/AI-Visual-Prompt-Cookbook/main/assets/cards/{slug}.jpg",
            tags=[d.get("category", "")], lang="en")

# ---- 6. ai-boost image category only (GPL-3.0), no images ----
for lang in ("zh", "en"):
    d = os.path.join(SRC, "ai-boost", lang)
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not re.match(r"image(-\d+)?\.md$", fn):
            continue
        text = open(os.path.join(d, fn), encoding="utf-8", errors="replace").read()
        for m in re.finditer(r"<details><summary><b>(.*?)</b>(.*?)</summary>\s*```[a-zA-Z]*\n(.*?)```", text, re.S):
            stats[f"ai-boost-{lang}"] += 1
            add(m.group(1), m.group(3), "other", "ai-boost",
                f"https://github.com/ai-boost/awesome-prompts/blob/main/library/{lang}/{fn}",
                lang=lang)

# keyword reclassify ai-boost "other" into image subcategories
RECLASS = [
    ("portrait", r"人像|写真|自拍|肖像|美女|少女|贴纸|portrait|selfie|headshot|sticker"),
    ("poster", r"海报|封面|poster|cover|flyer"),
    ("anime", r"动漫|二次元|anime|manga"),
    ("product", r"产品|电商|product|e-?commerce|packaging|包装"),
    ("ui", r"UI|界面|信息图|infographic|dashboard|logo|图标|icon|截图|screenshot"),
    ("character", r"角色|character sheet|三视图|立绘"),
    ("illustration", r"插画|illustration|绘画|水彩|油画|漫画|comic|水墨|书法|涂鸦|拼贴"),
    ("landscape", r"风景|建筑|landscape|architecture|城市|室内|interior"),
    ("game", r"游戏|game|像素|pixel"),
    ("snapshot", r"随手拍|日常|生活照|snapshot"),
]
for e in entries:
    if e["source"] == "ai-boost" and e["cat"] == "other":
        for cat, pat in RECLASS:
            if re.search(pat, e["title"] + " " + e["body"][:300], re.I):
                e["cat"] = cat
                break

# ---- 7. prompts.chat IMAGE rows only (CC0), no images ----
pc_path = os.path.join(SRC, "prompts-chat.csv")
if os.path.exists(pc_path):
    with open(pc_path, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            if row.get("type") != "IMAGE":
                continue
            stats["prompts.chat"] += 1
            add(row["act"], row["prompt"], "other", "prompts.chat",
                "https://github.com/f/prompts.chat",
                author=row.get("contributor", ""), lang="en")


# ---- 8. expansion sources (data-src/expansion/*.json, normalized by source audits) ----
IMG_CAT_RULES = [
    ("portrait", r"人像|写真|自拍|肖像|portrait|selfie|headshot|模特|美女|少女|证件照"),
    ("poster", r"海报|封面|poster|cover|flyer|广告图|宣传"),
    ("anime", r"动漫|二次元|anime|manga|漫画风"),
    ("product", r"产品|电商|product|e-?commerce|包装|商品"),
    ("ui", r"UI|界面|信息图|infographic|dashboard|logo|图标|icon|截图|screenshot|卡片|PPT"),
    ("character", r"角色|character|三视图|立绘|设定图"),
    ("illustration", r"插画|illustration|绘画|水彩|油画|漫画|comic|水墨|艺术|art"),
    ("landscape", r"风景|建筑|landscape|architecture|城市|室内|interior|场景|3D|等距"),
    ("game", r"游戏|game|像素|pixel"),
    ("snapshot", r"随手拍|日常|生活照|snapshot|街拍"),
    ("style", r"风格|style|模板"),
]
VID_CAT_RULES = [
    ("v-anime", r"动漫|二次元|anime|短剧|漫画|动画"),
    ("v-ads", r"广告|产品|电商|带货|宣传|品牌|commercial|product|ads?\b"),
    ("v-talk", r"口播|主播|讲解|访谈|talk|播客|数字人|主持"),
    ("v-fx", r"特效|转场|变身|爆炸|粒子|effect|transition|vfx|魔法"),
    ("v-scene", r"风景|城市|自然|航拍|场景|landscape|city|nature|旅行"),
    ("v-character", r"角色|人物|表演|舞蹈|动作|character|dance|打斗|武侠"),
    ("v-film", r"电影|运镜|镜头|cinematic|film|camera|叙事|剧情|短片"),
]
def map_cat(cat_hint, title, body, kind):
    rules = VID_CAT_RULES if kind == "video" else IMG_CAT_RULES
    text = (cat_hint or "") + " " + (title or "")
    for cat, pat in rules:
        if re.search(pat, text, re.I):
            return cat
    text2 = text + " " + (body or "")[:300]
    for cat, pat in rules:
        if re.search(pat, text2, re.I):
            return cat
    return "v-other" if kind == "video" else "other"

def load_normalized_dir(dir_path, require_source_url=False):
    """Load normalized JSON rows (expansion sources and daily increments).

    Row fields: title/body/cat_hint/source/source_url/author/model/img/imgs/
    video/tags/likes/lang/kind. Daily rows must carry source_url (original post).
    """
    if not os.path.isdir(dir_path):
        return
    for fn in sorted(os.listdir(dir_path)):
        if not fn.endswith(".json"):
            continue
        try:
            rows = json.load(open(os.path.join(dir_path, fn), encoding="utf-8"))
        except Exception as ex:
            print("expansion skip", fn, ex)
            continue
        if not isinstance(rows, list):
            continue
        for r in rows:
            # normalize stringified lists / numeric strings from some audits
            for _k in ("imgs", "tags"):
                if isinstance(r.get(_k), str):
                    try:
                        import ast as _ast
                        r[_k] = _ast.literal_eval(r[_k])
                    except Exception:
                        r[_k] = [r[_k]] if r[_k] else []
            try:
                r["likes"] = int(float(r.get("likes") or 0))
            except Exception:
                r["likes"] = 0
            # normalize model names to filter buckets
            _m = (r.get("model") or "").strip()
            _ml = _m.lower()
            for _pat, _name in [(r"seedance", "Seedance"), (r"kling|可灵", "可灵"),
                                (r"\bveo\b", "Veo"), (r"\bsora\b", "Sora"),
                                (r"hailuo|minimax|海螺", "海螺"), (r"\bwan\b|wanxiang|万相", "Wan"),
                                (r"runway", "Runway"), (r"nano\s*banana|gemini", "Nano Banana"),
                                (r"gpt[\s-]*image|chatgpt", "GPT Image"), (r"midjourney", "Midjourney"),
                                (r"seedream|jimeng|即梦", "即梦"), (r"doubao|豆包", "豆包"),
                                (r"ideogram", "Ideogram"), (r"qwen", "Qwen-Image"),
                                (r"\bflux\b", "Flux"),
                                (r"stable diffusion|sdxl|illustrious|pony|krea", "Stable Diffusion")]:
                if re.search(_pat, _ml):
                    r["model"] = _name
                    break
            source = r.get("source") or fn[:-5]
            stats[source] += 1
            if require_source_url and not (r.get("source_url") or "").startswith("http"):
                dropped[source + "-no-url"] += 1
                continue
            video = r.get("video") or ""
            kind = r.get("kind") or ("video" if (video or source in VIDEO_SOURCES) else "image")
            tags = r.get("tags") or []
            if EXCLUDE_TITLE.search(" ".join(str(t) for t in tags)):
                dropped[source + "-excluded"] += 1
                continue
            add(r.get("title"), r.get("body"),
                r["cat"] if r.get("cat") in CAT_NAME else map_cat(r.get("cat_hint"), r.get("title"), r.get("body"), kind),
                source, r.get("source_url") or "",
                img=r.get("img") or "", imgs=r.get("imgs") or None,
                author=r.get("author") or "", model=r.get("model") or "",
                tags=tags, likes=r.get("likes") or 0,
                lang=r.get("lang") or None, kind=kind, video=video)

load_normalized_dir(os.path.join(SRC, "expansion"))
# ---- 9. daily increments (data-src/daily/YYYY-MM-DD.json, X / L站搜集) ----
# Same normalized format; source is daily-x or daily-linuxdo, source_url is the
# original post and is required. Dedup + GEO/adult/pure-text filters below apply.
load_normalized_dir(os.path.join(SRC, "daily"), require_source_url=True)

# ---- 9b. text prompts (data-src/text/*.json, kind=text) ----
# Songyu 2026-12-22: 文字提示词 as a fourth kind, from GitHub collections
# (prompts.chat CC0 en + CHENJIAMIAN zh translation CC0 + ai-boost zh
# text categories GPL-3.0). Normalized by scripts/fetch_text_prompts.py.
# Text entries have no image by design; GEO/adult/jailbreak filtered there
# and by EXCLUDE_TITLE here.
load_normalized_dir(os.path.join(SRC, "text"))

# ---- 10. Popost 复刻模板目录 (data-src/popost.json, catalog index only) ----
# Songyu 2026-12-17: own-team use, no selling; entries are a directory index
# (name/summary/use-case/platform) linking to Popost via his invite link.
# Template files themselves are NOT hosted or downloadable here.
_popost_path = os.path.join(SRC, "popost.json")
if os.path.exists(_popost_path):
    for r in json.load(open(_popost_path, encoding="utf-8")):
        stats["popost"] += 1
        add(r.get("title"), r.get("body"), "remake", "popost",
            r.get("source_url") or "https://popost.ai/?ref=vpgoItxx",
            author=r.get("author") or "Popost", tags=r.get("tags") or [],
            lang="zh", kind="template")

# ---- dedup: body hash, then image url; insertion order = source priority ----
seen_h, seen_img, seen_vid, kept, dup = {}, set(), set(), [], Counter()
# entries that survive the no-image filter go first, so a no-image image-kind
# row cannot block (then itself be dropped over) a text/with-image duplicate
entries = sorted(entries, key=lambda e: 0 if (e["img"] or e["video"]
                 or e["kind"] in ("template", "text") or "待配图" in e["tags"]) else 1)
for e in entries:
    if e["_h"] in seen_h or (e["img"] and e["img"] in seen_img) or (e["video"] and e["video"] in seen_vid):
        dup[e["source"]] += 1
        # same prompt, extra result images: merge into the kept entry
        if e["_h"] in seen_h:
            host = seen_h[e["_h"]]
            for url in e["imgs"]:
                if url not in host["imgs"] and len(host["imgs"]) < 6:
                    host["imgs"].append(url)
            if not host["img"] and host["imgs"]:
                host["img"] = host["imgs"][0]
            if not host["video"] and e["video"]:
                host["video"] = e["video"]
        continue
    seen_h[e["_h"]] = e
    if e["img"]:
        seen_img.add(e["img"])
    if e["video"]:
        seen_vid.add(e["video"])
    kept.append(e)
for e in kept:
    del e["_h"]

# Songyu 2026-12-16: no pure-text entries; image entries need an image,
# video entries need a preview image or a playable video.
# Exception: Popost 复刻模板 catalog entries (kind=template) are a text
# directory index by design and have no preview images.
# Songyu 2026-12-18 exception: @airekeblz 破甲系列生图被工具安全拦截的条目
# 先上提示词、标「待配图」，图由 Songyu 生成后补上；其余纯文本仍不上站。
# Songyu 2026-12-22: kind=text entries are pure text by design and stay.
no_img = [e for e in kept if not e["img"] and not e["video"]
          and e["kind"] not in ("template", "text") and "待配图" not in e["tags"]]
kept = [e for e in kept if e["img"] or e["video"] or e["kind"] in ("template", "text")
        or "待配图" in e["tags"]]
print("dropped no-image:", len(no_img), Counter(e["source"] for e in no_img))

# sort: with-image first, then likes desc (stable within source order otherwise)
kept.sort(key=lambda e: (0 if e["img"] else 1, -e["likes"]))

# ---- write shards ----
os.makedirs(OUT, exist_ok=True)
for old in os.listdir(OUT):
    os.remove(os.path.join(OUT, old))

by_cat_lang = defaultdict(list)
for e in kept:
    by_cat_lang[(e["cat"], e["lang"])].append(e)

meta_cats = []
chunk_of = {}  # entry id -> shard filename (for search index detail-on-demand)
for slug, name, kind in CATEGORIES:
    chunks, counts = {}, {}
    for lang in ("zh", "en"):
        items = by_cat_lang.get((slug, lang), [])
        counts[lang] = len(items)
        chunks[lang] = []
        for i in range(0, len(items), 200):
            fname = f"{slug}-{lang}-{i // 200}.json"
            with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
                json.dump(items[i:i + 200], f, ensure_ascii=False, separators=(",", ":"))
            chunks[lang].append(fname)
            for e in items[i:i + 200]:
                chunk_of[e["id"]] = fname
    if counts["zh"] + counts["en"]:
        meta_cats.append({"slug": slug, "name": name, "kind": kind, "counts": counts, "chunks": chunks})

source_counts = Counter(e["source"] for e in kept)
SOURCES = [
    ("shuixian", "水仙的AI提示词 shuixian-prompts", "署名使用协议（非商业+署名回链）",
     "https://github.com/BaYue-SYJ/shuixian-prompts"),
    ("freestylefly", "freestylefly/awesome-gpt-image-2", "MIT",
     "https://github.com/freestylefly/awesome-gpt-image-2"),
    ("youmind", "YouMind-OpenLab/awesome-gpt-image-2", "CC BY 4.0",
     "https://github.com/YouMind-OpenLab/awesome-gpt-image-2"),
    ("raphael", "RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts", "MIT",
     "https://github.com/RaphaelAI-OpenLab/awesome-gpt-image-2.6-prompts"),
    ("cookbook", "VigoZhao/AI-Visual-Prompt-Cookbook", "MIT",
     "https://github.com/VigoZhao/AI-Visual-Prompt-Cookbook"),
    ("evolink-gpt-image-2", "EvoLinkAI/awesome-gpt-image-2-API-and-Prompts", "CC0 1.0", "https://github.com/EvoLinkAI/awesome-gpt-image-2-API-and-Prompts"),
    ("evolink-nano-banana-3", "EvoLinkAI/Awesome-Nano-Banana-3-usecases-library", "Apache-2.0", "https://github.com/EvoLinkAI/Awesome-Nano-Banana-3-usecases-library"),
    ("evolink-ideogram", "EvoLinkAI/awesome-ideogram-4.0-prompts", "CC BY 4.0", "https://github.com/EvoLinkAI/awesome-ideogram-4.0-prompts"),
    ("evolink-mai-image", "EvoLinkAI/awesome-mai-image-2.5-prompts", "CC BY 4.0", "https://github.com/EvoLinkAI/awesome-mai-image-2.5-prompts"),
    ("pixmind-gpt-image-2", "Pixmind-io/awesome-gpt-image-2-prompts", "MIT", "https://github.com/Pixmind-io/awesome-gpt-image-2-prompts"),
    ("pixmind-midjourney-v7", "Pixmind-io/awesome-midjourney-v7-example-prompts", "CC0 1.0", "https://github.com/Pixmind-io/awesome-midjourney-v7-example-prompts"),
    ("pixmind-seedream-5-pro", "Pixmind-io/awesome-seedream-5-pro-prompts", "MIT", "https://github.com/Pixmind-io/awesome-seedream-5-pro-prompts"),
    ("nexu-nano-banana-3", "nexu-io/awesome-nano-banana-3-prompts", "CC BY 4.0", "https://github.com/nexu-io/awesome-nano-banana-3-prompts"),
    ("zerolu-nanobanana-pro", "ZeroLu/awesome-nanobanana-pro", "MIT", "https://github.com/ZeroLu/awesome-nanobanana-pro"),
    ("youmind-nano-banana-pro", "YouMind-OpenLab/awesome-nano-banana-pro-prompts", "CC BY 4.0", "https://github.com/YouMind-OpenLab/awesome-nano-banana-pro-prompts"),
    ("picotrex-nano-banana", "PicoTrex/Awesome-Nano-Banana-images", "Apache-2.0", "https://github.com/PicoTrex/Awesome-Nano-Banana-images"),
    ("jamez-gpt4o-images", "jamez-bondos/awesome-gpt4o-images", "CC BY 4.0", "https://github.com/jamez-bondos/awesome-gpt4o-images"),
    ("imgedify-gpt4o", "ImgEdify/Awesome-GPT4o-Image-Prompts", "MIT", "https://github.com/ImgEdify/Awesome-GPT4o-Image-Prompts"),
    ("useneospark-gpt-image-2", "useneospark/awesome-gpt-image-2", "CC BY 4.0", "https://github.com/useneospark/awesome-gpt-image-2"),
    ("changhai-gpt-image-2-5", "Chang-Hai/awesome-gpt-image-2.5-prompts", "CC BY 4.0/MIT（逐条）", "https://github.com/Chang-Hai/awesome-gpt-image-2.5-prompts"),
    ("op7418-guizang", "op7418/guizang-s-prompt", "MIT", "https://github.com/op7418/guizang-s-prompt"),
    ("beatapi-flux-3-1", "BeatAPI/awesome-flux-3-1-prompts", "MIT（媒体权利归原作者）", "https://github.com/BeatAPI/awesome-flux-3-1-prompts"),
    ("fujc-qwen-image", "fujc683/awesome-qwen-image-prompts", "CC BY 4.0", "https://github.com/fujc683/awesome-qwen-image-prompts"),
    ("molyin-ai/awesome-ai-prompts", "molyin-ai/awesome-ai-prompts", "MIT（结构/索引，提示词与媒体归原作者）", "https://github.com/molyin-ai/awesome-ai-prompts"),
    ("ai-boost/awesome-image-video-prompts", "ai-boost/awesome-image-video-prompts", "GPL-3.0", "https://github.com/ai-boost/awesome-image-video-prompts"),
    ("LearnPrompt/awesome-seedance", "LearnPrompt/awesome-seedance", "MIT", "https://github.com/LearnPrompt/awesome-seedance"),
    ("fujc683/awesome-seedance-2-5-flash-prompts", "fujc683/awesome-seedance-2-5-flash-prompts", "CC BY 4.0", "https://github.com/fujc683/awesome-seedance-2-5-flash-prompts"),
    ("velokey-ai/awesome-seedance-2.5-prompts", "velokey-ai/awesome-seedance-2.5-prompts", "CC BY 4.0（提示词归原作者）", "https://github.com/velokey-ai/awesome-seedance-2.5-prompts"),
    ("YouMind-OpenLab/awesome-seedance-2-prompts", "YouMind-OpenLab/awesome-seedance-2-prompts", "CC BY 4.0", "https://github.com/YouMind-OpenLab/awesome-seedance-2-prompts"),
    ("LichAmnesia/awesome-ad-video-prompts", "LichAmnesia/awesome-ad-video-prompts", "CC BY 4.0", "https://github.com/LichAmnesia/awesome-ad-video-prompts"),
    ("ZeroLu/awesome-seedance", "ZeroLu/awesome-seedance", "MIT", "https://github.com/ZeroLu/awesome-seedance"),
    ("civitai", "Civitai 公开 API（作者作品）", "版权归原作者，逐条回链", "https://civitai.com"),
    ("youmind-cms", "YouMind GPT Image 2 提示词库（sitemap 公开页）", "CC BY 4.0", "https://github.com/YouMind-OpenLab/awesome-gpt-image-2"),
    ("ai-boost", "ai-boost/awesome-prompts（生图类）", "GPL-3.0",
     "https://github.com/ai-boost/awesome-prompts"),
    ("prompts.chat", "prompts.chat（f/awesome-chatgpt-prompts，文字类）", "CC0 1.0（提示词内容）",
     "https://github.com/f/prompts.chat"),
    ("prompts-chat-zh", "CHENJIAMIAN/awesome-chatgpt-prompts-zh-CN（中文译本）", "CC0 1.0",
     "https://github.com/CHENJIAMIAN/awesome-chatgpt-prompts-zh-CN"),
    ("ai-boost-text", "ai-boost/awesome-prompts（文字类·中文）", "GPL-3.0",
     "https://github.com/ai-boost/awesome-prompts"),
    ("museaigen", "museaigen/awesome-muse-prompts（Muse AI Generator gallery）", "MIT（提示词与媒体版权归原作者，逐条回链）",
     "https://github.com/museaigen/awesome-muse-prompts"),
    ("stretchcloud-devault", "stretchcloud/awesome-gpt-image-prompt-2.5（Devault 设计规格提示词）", "MIT（提示词）；图片为 Devault 原创预览图，复用回链 figma.com/@devault",
     "https://www.figma.com/@devault"),
    ("surgepix", "SurgePix/awesome-gpt-image-2-free-prompts（surgepix.ai 提示词库）", "MIT（社区提示词与图片版权归原作者，逐条回链原帖）",
     "https://github.com/SurgePix/awesome-gpt-image-2-free-prompts"),
    ("apimodels-gpt-image-2-5", "apimodels/gpt-image-2-5-prompts（apimodels.app gallery）", "MIT（仅策展/元数据；提示词与图片版权归原作者，逐条回链）",
     "https://github.com/apimodels/gpt-image-2-5-prompts"),
    ("scofield-nano-banana-3", "Scofieldfree/awesome-nano-banana-3-prompts（Infera Lab）", "MIT（工具与编辑贡献；第三方提示词与媒体版权归原作者，逐条回链）",
     "https://github.com/Scofieldfree/awesome-nano-banana-3-prompts"),
    ("li-evan-video", "Li-Evan/awesome-ai-video-prompts", "CC BY 4.0（须署名；逐条官方提示词另有各自许可见 tags，提示词与媒体版权归原作者，逐条回链原帖）",
     "https://github.com/Li-Evan/awesome-ai-video-prompts"),
    ("ofoxai-video", "ofoxai/awesome-ai-video-prompts", "CC0 1.0（提示词与媒体版权归原作者，逐条回链原帖）",
     "https://github.com/ofoxai/awesome-ai-video-prompts"),
    ("nicklaunches-video", "nicklaunches/awesome-ai-image-video-prompts", "多来源分层许可（自有文本 CC BY 4.0 / ComfyUI 模板 MIT / Rapidata Apache-2.0 / prompts.chat CC0，逐条许可见 tags；缩略图不在仓内、仅热链预览）",
     "https://github.com/nicklaunches/awesome-ai-image-video-prompts"),
    ("manallen-video", "manallen/awesome-ai-video-prompts", "MIT（上游源逐条标 MIT 并保留 upstreamUrl/upstreamCredit，逐条回链）",
     "https://github.com/manallen/awesome-ai-video-prompts"),
    ("daily-user", "站长投稿", "站长本人投稿", "https://x.com/ailyy888"),
    ("daily-x", "每日搜集 · X 公开帖", "版权归原作者，逐条回链原帖", "https://x.com/ailyy888"),
    ("daily-linuxdo", "每日搜集 · L站 LINUX DO 公开帖", "版权归原作者，逐条回链原帖", "https://linux.do"),
    ("daily-github", "每日搜集 · GitHub 提示词合集", "合集仓库 MIT/CC 等许可照办；提示词与媒体版权归原作者，逐条回链原帖",
     "https://github.com/ZeroLu/awesome-seedance-2.5"),
    ("daily-prompthero", "每日搜集 · PromptHero 公开页", "版权归原作者，逐条回链原页",
     "https://prompthero.com"),
    ("popost", "Popost 复刻模板目录", "Popost License（Apache-2.0+附加条款）；本站只做目录索引，模板在 Popost 使用",
     "https://popost.ai/?ref=vpgoItxx"),
]
# unknown expansion sources: fall back to id as name (refine in SOURCES after audits)
_known = {sid for sid, *_ in SOURCES}
for sid in sorted(source_counts):
    if sid not in _known:
        _url = next((e["source_url"] for e in kept if e["source"] == sid and e["source_url"]), "")
        SOURCES.append((sid, sid, "见原文链接", _url))

# featured: top liked zh with image, mixed categories
def pick_featured(kind, limit):
    out, per_cat = [], Counter()
    for e in kept:
        if e["kind"] == kind and e["lang"] == "zh" and (e["img"] or e["video"]) and per_cat[e["cat"]] < 8:
            out.append(e)
            per_cat[e["cat"]] += 1
        if len(out) >= limit:
            break
    return out
featured = pick_featured("image", 72)
featured_video = pick_featured("video", 72)
# featured text: zh, spread across categories, readable length first
featured_text, _per_cat = [], Counter()
for e in sorted((e for e in kept if e["kind"] == "text" and e["lang"] == "zh"),
                key=lambda e: abs(len(e["body"]) - 600)):
    if _per_cat[e["cat"]] < 8:
        featured_text.append(e)
        _per_cat[e["cat"]] += 1
    if len(featured_text) >= 72:
        break

meta = {
    "total": len(kept),
    "image_total": sum(1 for e in kept if e["kind"] == "image"),
    "video_total": sum(1 for e in kept if e["kind"] == "video"),
    "template_total": sum(1 for e in kept if e["kind"] == "template"),
    "text_total": sum(1 for e in kept if e["kind"] == "text"),
    "with_image": sum(1 for e in kept if e["img"]),
    "with_video": sum(1 for e in kept if e["video"]),
    "selin_total": sum(1 for e in kept if e["author"] == "@Alexvhyn"),
    "zh": sum(1 for e in kept if e["lang"] == "zh"),
    "en": sum(1 for e in kept if e["lang"] == "en"),
    "categories": meta_cats,
    "models": [{"name": k, "count": v,
                "image": sum(1 for e in kept if e["model"] == k and e["kind"] == "image"),
                "video": sum(1 for e in kept if e["model"] == k and e["kind"] == "video"),
                "text": sum(1 for e in kept if e["model"] == k and e["kind"] == "text"),
                "template": sum(1 for e in kept if e["model"] == k and e["kind"] == "template")}
               for k, v in Counter(e["model"] for e in kept if e["model"]).most_common() if v >= 5],
    "sources": [{"id": sid, "name": name, "license": lic, "url": url,
                 "count": source_counts.get(sid, 0),
                 "image": sum(1 for e in kept if e["source"] == sid and e["kind"] == "image"),
                 "video": sum(1 for e in kept if e["source"] == sid and e["kind"] == "video"),
                 "template": sum(1 for e in kept if e["source"] == sid and e["kind"] == "template"),
                 "text": sum(1 for e in kept if e["source"] == sid and e["kind"] == "text")}
                for sid, name, lic, url in SOURCES if source_counts.get(sid, 0)],
    "featured": featured,
    "featured_video": featured_video,
    "featured_text": featured_text,
}
with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))

# 轻量搜索索引（2026-12-29 速度优化）：搜索/筛选先拉这一份（zh 约 1/4 体积、
# 1 个请求，旧路径要拉 79 个分片约 32MB），卡片直接渲染；详情/复制时按
# chunk 下标只拉所在分片拿全文。全文匹配由前端后台补全，不丢召回。
# row: [id,title,cat,kind,source,model,img,video,likes,tags,preview,chunkIdx,author,source_url]
for lang in ("zh", "en"):
    rows, chunk_list, chunk_idx = [], [], {}
    for e in kept:
        if e["lang"] != lang:
            continue
        fname = chunk_of[e["id"]]
        if fname not in chunk_idx:
            chunk_idx[fname] = len(chunk_list)
            chunk_list.append(fname)
        rows.append([e["id"], e["title"], e["cat"], e["kind"], e["source"],
                     e["model"], e["img"], e["video"] if not e["img"] else "",
                     e["likes"], e["tags"],
                     e["body"][:300 if e["kind"] == "text" else 140],
                     chunk_idx[fname], e["author"],
                     e["source_url"] if e["kind"] == "template" else ""])
    with open(os.path.join(OUT, f"search-{lang}.json"), "w", encoding="utf-8") as f:
        json.dump({"chunks": chunk_list, "rows": rows}, f,
                  ensure_ascii=False, separators=(",", ":"))
    print(f"search index {lang}: {len(rows)} rows")

titles = {c["slug"]: [e["title"] for e in kept if e["cat"] == c["slug"]][:120]
          for c in meta_cats}
with open(os.path.join(ROOT, "cat-titles.json"), "w", encoding="utf-8") as f:
    json.dump(titles, f, ensure_ascii=False)

print("raw:", dict(stats))
print("dropped:", dict(dropped))
print("duplicates removed:", dict(dup), "total dup:", sum(dup.values()))
print("kept:", len(kept), dict(source_counts))
print("with_image:", meta["with_image"], "image_total:", meta["image_total"], "video_total:", meta["video_total"], "with_video:", meta["with_video"], "text_total:", meta["text_total"], "zh:", meta["zh"], "en:", meta["en"])
print("models:", meta["models"])
for c in meta_cats:
    print(c["slug"], c["name"], c["counts"], "sum", c["counts"]["zh"] + c["counts"]["en"])
