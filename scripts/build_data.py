#!/usr/bin/env python3
"""Aggregate open-licensed prompt libraries into sharded JSON for the site.

Sources (all open / public licensed, attribution kept per entry):
  1. yaojingang/yao-open-prompts  (CC BY 4.0)  data-src/yao/**/*.md
  2. ai-boost/awesome-prompts     (GPL-3.0)    data-src/ai-boost/{zh,en}/*.md
  3. f/prompts.chat prompts.csv   (CC0)        data-src/prompts-chat.csv

Note: ai-boost zh/en files are each sorted by title in their own language and
carry no pairing key, so zh and en entries are kept as separate entries with
a lang field instead of being force-paired by position.
"""
import csv, hashlib, json, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data-src")
OUT = os.path.join(ROOT, "site", "data")
csv.field_size_limit(sys.maxsize)

CATEGORIES = [
    ("writing", "写作"), ("coding", "编程"), ("marketing", "营销"),
    ("education", "学习教育"), ("productivity", "办公效率"), ("business", "商业职场"),
    ("data", "数据分析"), ("image", "生图设计"), ("video", "视频音频"),
    ("creative", "创意娱乐"), ("roleplay", "角色扮演"), ("agent", "Agent与系统提示词"),
    ("prompting", "提示词工程"), ("research", "研究分析"), ("language", "语言翻译"),
    ("finance", "财经"), ("health", "健康"), ("games", "游戏"),
    ("lifestyle", "生活"), ("other", "其他"),
]
CAT_NAME = dict(CATEGORIES)

AIBOOST_CAT = {
    "writing": "writing", "coding": "coding", "marketing": "marketing",
    "education": "education", "productivity": "productivity", "business": "business",
    "data": "data", "image": "image", "creative": "creative", "roleplay": "roleplay",
    "prompting": "prompting", "research": "research", "language": "language",
    "lifestyle": "lifestyle", "finance": "finance", "health": "health", "games": "games",
}
YAO_CAT = {
    "01-ai-methods": "prompting", "02-ai-work": "productivity",
    "03-ai-learning": "education", "04-ai-life": "lifestyle",
    "05-ai-education": "education", "06-ai-content": "writing",
    "07-ai-coding": "coding", "08-ai-marketing": "marketing",
    "09-ai-thinking": "research",
}

# keyword rules for uncategorised prompts.chat rows (title+body, first match wins)
RULES = [
    ("image", r"midjourney|stable diffusion|image prompt|generate an image|photo(graph)? prompt|logo design|illustration prompt|生图|绘画提示"),
    ("video", r"video prompt|runway|sora|kling|seedance|short film|视频提示|分镜"),
    ("coding", r"\b(code|coding|programmer|developer|python|javascript|typescript|java\b|sql|regex|debug|linux terminal|git\b|api\b|software|algorithm|leetcode|front[- ]?end|back[- ]?end|full[- ]?stack|devops|kubernetes|docker)\b|编程|代码"),
    ("data", r"\b(data analyst|data science|excel|spreadsheet|statistics|machine learning|dataset|chart|dashboard)\b|数据分析"),
    ("marketing", r"\b(marketing|seo\b|advertis|copywrit|social media|instagram|tiktok|youtube|brand|sales funnel|email campaign)\b|营销|小红书|公众号"),
    ("business", r"\b(business|startup|entrepreneur|product manager|project manager|consultant|ceo\b|hr\b|recruit|interview|resume|cv\b|career|negotiat)\b|职场|创业|面试"),
    ("finance", r"\b(finance|invest|stock|trading|crypto|accountant|budget|tax\b|financial)\b|财经|投资"),
    ("education", r"\b(teacher|tutor|student|learn|study|exam|homework|math|physics|chemistry|history lesson|quiz)\b|学习|老师|考试"),
    ("language", r"\b(translat|english teacher|grammar|vocabulary|pronunciation|language tutor|spell)\b|翻译"),
    ("writing", r"\b(writer|writing|poet|novel|story|essay|blog|screenplay|journalist|editor|proofread|summariz)\b|写作|文案"),
    ("health", r"\b(doctor|medical|health|fitness|nutrition|diet|mental health|therapist|yoga|workout)\b|健康|健身"),
    ("games", r"\b(game|chess|poker|rpg\b|dungeon|video game)\b|游戏"),
    ("roleplay", r"act as|pretend|roleplay|you are a|扮演"),
    ("productivity", r"\b(productivity|planner|organize|schedule|meeting|email assistant|task manager)\b|效率|办公"),
    ("research", r"\b(research|scientist|academic|paper|thesis|philosopher|analyst)\b|研究"),
    ("lifestyle", r"\b(cook|recipe|travel|fashion|interior|garden|pet|relationship|dating|astrolog|tarot|dream)\b|生活|旅行|菜谱"),
]
RULES = [(c, re.compile(p, re.I)) for c, p in RULES]

def classify(title, body, ptype="", for_devs=False):
    if ptype == "IMAGE":
        return "image"
    text = title + "\n" + body[:600]
    for cat, rx in RULES:
        if rx.search(text):
            return cat
    if for_devs:
        return "coding"
    return "other"

def norm_hash(text):
    norm = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", text.lower())
    return hashlib.sha1(norm.encode()).hexdigest()

def clean(s):
    return (s or "").strip().strip('"').strip()

entries = []          # dicts
stats = Counter()     # raw per source
dropped = Counter()

# Songyu 2026-12-16: GEO prompts are not collected on this site.
EXCLUDE_TITLE = re.compile(
    r"GEO|AI引用|AI搜索|答案空间|信源|权威化|AI友好|AI答案生成|ERE框架|品牌知识资产|营销范式转型",
    re.I)

def add(title, body, cat, lang, source, source_url, tags=None):
    title, body = clean(title), (body or "").strip()
    if EXCLUDE_TITLE.search(title):
        dropped[source + "-geo-excluded"] += 1
        return
    if len(body) < 10 or not title:
        dropped[source] += 1
        return
    entries.append({
        "id": norm_hash(title + body)[:12],
        "title": title[:160], "body": body, "cat": cat, "lang": lang,
        "source": source, "source_url": source_url, "tags": tags or [],
        "_h": norm_hash(body),
    })

# ---- 1. Yao Open Prompts (CC BY 4.0), zh ----
yao_dir = os.path.join(SRC, "yao")
for dirpath, _, files in os.walk(yao_dir):
    for fn in sorted(files):
        if not fn.endswith(".md") or fn.lower() == "readme.md":
            continue
        path = os.path.join(dirpath, fn)
        rel = os.path.relpath(path, yao_dir)
        folder = rel.split(os.sep)[0]
        text = open(path, encoding="utf-8", errors="replace").read()
        fm = {}
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if m:
            for line in m.group(1).splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    fm[k.strip()] = clean(v)
            text = text[m.end():]
        # prompt body: code block under ## Prompt, else whole body minus headings
        body = ""
        pm = re.search(r"##\s*Prompt\s*\n+```[a-zA-Z]*\n(.*?)```", text, re.S)
        if pm:
            body = pm.group(1)
        else:
            cm = re.search(r"```[a-zA-Z]*\n(.*?)```", text, re.S)
            body = cm.group(1) if cm else re.sub(r"^#.*$", "", text, flags=re.M)
        title = fm.get("title") or fn[:-3]
        tags = [t.strip() for t in fm.get("tags", "").split(",") if t.strip()]
        stats["yao"] += 1
        add(title, body, YAO_CAT.get(folder, "other"), "zh", "yao",
            "https://github.com/yaojingang/yao-open-prompts/blob/main/prompts/" + rel.replace(os.sep, "/"),
            tags)

# ---- 2. ai-boost/awesome-prompts library (GPL-3.0), zh + en ----
for lang in ("zh", "en"):
    d = os.path.join(SRC, "ai-boost", lang)
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".md"):
            continue
        cat_key = re.sub(r"-\d+$", "", fn[:-3])
        cat = AIBOOST_CAT.get(cat_key, "other")
        text = open(os.path.join(d, fn), encoding="utf-8", errors="replace").read()
        for m in re.finditer(r"<details><summary><b>(.*?)</b>(.*?)</summary>\s*```[a-zA-Z]*\n(.*?)```", text, re.S):
            title, note, body = m.group(1), m.group(2), m.group(3)
            tags = []
            if "机器翻译" in note:
                tags.append("机器翻译")
            stats[f"ai-boost-{lang}"] += 1
            add(title, body, cat, lang, "ai-boost",
                f"https://github.com/ai-boost/awesome-prompts/blob/main/library/{lang}/{fn}", tags)

# ---- 3. prompts.chat (CC0), en ----
with open(os.path.join(SRC, "prompts-chat.csv"), newline="", encoding="utf-8", errors="replace") as f:
    for row in csv.DictReader(f):
        stats["prompts.chat"] += 1
        cat = classify(row["act"], row["prompt"], row.get("type", ""),
                       str(row.get("for_devs", "")).upper() == "TRUE")
        tags = []
        if row.get("contributor"):
            tags.append("by " + row["contributor"])
        add(row["act"], row["prompt"], cat, "en", "prompts.chat",
            "https://github.com/f/prompts.chat", tags)

# ---- dedup by normalised body hash; insertion order = priority (yao > ai-boost zh > en > prompts.chat) ----
seen, kept, dup = set(), [], Counter()
for e in entries:
    if e["_h"] in seen:
        dup[e["source"] + "-" + e["lang"]] += 1
        continue
    seen.add(e["_h"])
    kept.append(e)
for e in kept:
    del e["_h"]

# ---- write shards: data/<cat>-<lang>-<n>.json, 200 entries per chunk ----
os.makedirs(OUT, exist_ok=True)
for old in os.listdir(OUT):
    os.remove(os.path.join(OUT, old))

by_cat_lang = defaultdict(list)
for e in kept:
    by_cat_lang[(e["cat"], e["lang"])].append(e)

meta_cats = []
for slug, name in CATEGORIES:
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
    if counts["zh"] + counts["en"]:
        meta_cats.append({"slug": slug, "name": name, "counts": counts, "chunks": chunks})

source_counts = Counter(e["source"] + "-" + e["lang"] for e in kept)
meta = {
    "total": len(kept),
    "categories": meta_cats,
    "sources": [
        {"id": "yao", "name": "姚金刚 Yao Open Prompts", "license": "CC BY 4.0",
         "url": "https://github.com/yaojingang/yao-open-prompts", "count": source_counts.get("yao-zh", 0)},
        {"id": "ai-boost", "name": "ai-boost/awesome-prompts", "license": "GPL-3.0",
         "url": "https://github.com/ai-boost/awesome-prompts",
         "count": source_counts.get("ai-boost-zh", 0) + source_counts.get("ai-boost-en", 0)},
        {"id": "prompts.chat", "name": "prompts.chat (Awesome ChatGPT Prompts)", "license": "CC0 1.0",
         "url": "https://github.com/f/prompts.chat", "count": source_counts.get("prompts.chat-en", 0)},
    ],
}
with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=1)

# keep a title list per category for prerendered category pages
titles = {c["slug"]: [e["title"] for e in kept if e["cat"] == c["slug"]][:120] for c in meta_cats}
with open(os.path.join(ROOT, "cat-titles.json"), "w", encoding="utf-8") as f:
    json.dump(titles, f, ensure_ascii=False)

print("raw:", dict(stats))
print("dropped(short/empty):", dict(dropped))
print("duplicates removed:", dict(dup), "total dup:", sum(dup.values()))
print("kept:", len(kept), dict(source_counts))
for c in meta_cats:
    print(c["slug"], c["name"], c["counts"], "sum", c["counts"]["zh"] + c["counts"]["en"])
