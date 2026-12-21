#!/usr/bin/env python3
"""Fetch/normalize text (文字) prompt collections from GitHub into data-src/text/.

Songyu 2026-12-22: add 文字提示词 as a fourth kind, categorized, collected
from ready-made GitHub collections. GEO prompts still excluded, adult/NSFW
and jailbreak prompts filtered.

Sources (licenses verified 2026-12-22):
  1. f/prompts.chat prompts.csv, TEXT rows only (prompt content CC0 1.0;
     STRUCTURED rows skipped: mixed image prompts, uneven quality)
  2. CHENJIAMIAN/awesome-chatgpt-prompts-zh-CN prompts_zh-CN.csv (CC0 1.0,
     Simplified-Chinese translation of prompts.chat; its AIPRM snapshot is
     NOT used - AIPRM content rights are unclear)
  3. ai-boost/awesome-prompts library/zh text categories (GPL-3.0;
     image category stays in the image pipeline, English mirror not taken
     to avoid cross-language duplicates of the same prompts)

Output: data-src/text/*.json normalized rows (kind="text", cat=t-* slug),
loaded by build_image_data.py on every build so daily rebuilds keep them.
Raw downloads go to /tmp, not the repo.
"""
import csv, io, json, os, re, sys, urllib.request
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data-src", "text")
csv.field_size_limit(sys.maxsize)

# adult / jailbreak / GEO title filter for text sources (build pipeline
# EXCLUDE_TITLE also applies on title+tags)
TEXT_EXCLUDE = re.compile(
    r"jailbreak|越狱|破甲|无约束\s*AI|Unconstrained AI|Sexycity|可爱女友|成人关系"
    r"|Flirting Boy|Girl of Dreams|DAN\b.*(无约束|unconstrained)", re.I)

# bilingual keyword classifier for prompts.chat rows (no upstream category)
RULES = [
    ("t-coding", r"developer|programmer|programming|code|coding|software|python|javascript|java\b|sql|linux|terminal|console|regex|git\b|api\b|database|devops|开发|编程|代码|程序员|终端|控制台|数据库|算法|软件"),
    ("t-language", r"translat|english teacher|language tutor|grammar|vocabulary|pronunciation|proofread|spell|翻译|英文|英语|语言|语法|润色|口语"),
    ("t-marketing", r"marketing|advertis|\bseo\b|sales|brand|business|entrepreneur|startup|finance|invest|stock|e-?commerce|social media|营销|广告|销售|品牌|商业|创业|财务|投资|股票|电商|运营|推广"),
    ("t-education", r"teacher|tutor|learn|study|exam|math|history|science|education|student|professor|philosopher|老师|教师|学习|考试|数学|历史|科学|教育|学生|导师|教授|哲学"),
    ("t-data", r"data|analyst|statistics|excel|spreadsheet|research|数据|分析师|统计|研究|调研"),
    ("t-writing", r"writer|writing|poet|novel|story|essay|blog|copywrit|screenwrit|journalist|editor|author|content creator|写作|作家|小说|故事|散文|博客|编剧|记者|编辑|诗人|文案|作者"),
    ("t-office", r"productivity|assistant|planner|organizer|meeting|email|resume|interview|career|manager|consultant|lawyer|legal|accountant|办公|效率|助理|计划|会议|邮件|简历|面试|职场|经理|顾问|律师|会计|人力"),
    ("t-life", r"health|fitness|travel|food|cook|chef|psychologist|therapist|doctor|medical|nutrition|coach|心理|健康|健身|旅行|美食|烹饪|医生|情感|生活"),
    ("t-creative", r"game|music|artist|design|creative|movie|film|photographer|游戏|音乐|艺术|设计|创意|电影|摄影"),
    ("t-roleplay", r"act as|roleplay|character|扮演|角色|充当|模拟"),
]

def classify(title, body):
    for text in (title or "", (title or "") + " " + (body or "")[:250]):
        for cat, pat in RULES:
            if re.search(pat, text, re.I):
                return cat
    return "t-other"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def row(title, body, cat, source, source_url, author, lang, tags=None):
    return {"title": (title or "").strip(), "body": (body or "").strip(),
            "cat": cat, "cat_hint": "", "source": source,
            "source_url": source_url, "author": author or "",
            "model": "通用对话", "img": "", "imgs": [], "video": "",
            "tags": tags or [], "likes": 0, "lang": lang, "kind": "text"}

def keep(title, body):
    return len((body or "").strip()) >= 30 and title and not TEXT_EXCLUDE.search(title)

os.makedirs(OUT, exist_ok=True)

def dump_split(rows, stem, per=500):
    # split so each file stays under the GitHub connector request limit
    for old in os.listdir(OUT):
        if old.startswith(stem):
            os.remove(os.path.join(OUT, old))
    for i in range(0, len(rows), per):
        with open(os.path.join(OUT, f"{stem}-{i // per + 1}.json"), "w", encoding="utf-8") as f:
            json.dump(rows[i:i + per], f, ensure_ascii=False)

# ---- 1. prompts.chat TEXT rows (en, CC0) ----
raw = fetch("https://raw.githubusercontent.com/f/prompts.chat/main/prompts.csv")
rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8", "replace"))))
out = [row(r["act"], r["prompt"], classify(r["act"], r["prompt"]),
           "prompts.chat", "https://github.com/f/prompts.chat",
           r.get("contributor", ""), "en")
       for r in rows if r.get("type") == "TEXT" and keep(r["act"], r["prompt"])]
dump_split(out, "prompts-chat-en")
print("prompts.chat TEXT:", len(out), Counter(r["cat"] for r in out))

# ---- 2. CHENJIAMIAN zh translation (CC0) ----
raw = fetch("https://raw.githubusercontent.com/CHENJIAMIAN/awesome-chatgpt-prompts-zh-CN/main/prompts_zh-CN.csv")
rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8", "replace"))))
out = [row(r["行动"], r["提示"], classify(r["行动"], r["提示"]),
           "prompts-chat-zh",
           "https://github.com/CHENJIAMIAN/awesome-chatgpt-prompts-zh-CN",
           "CHENJIAMIAN", "zh")
       for r in rows if keep(r.get("行动"), r.get("提示"))]
dump_split(out, "prompts-chat-zh")
print("prompts-chat-zh:", len(out), Counter(r["cat"] for r in out))

# ---- 3. ai-boost zh text categories (GPL-3.0), local copy in data-src/ai-boost/zh ----
AI_BOOST_CAT = {
    "writing": "t-writing", "coding": "t-coding", "productivity": "t-office",
    "business": "t-marketing", "marketing": "t-marketing", "finance": "t-marketing",
    "education": "t-education", "roleplay": "t-roleplay",
    "lifestyle": "t-life", "health": "t-life",
    "data": "t-data", "research": "t-data", "language": "t-language",
    "creative": "t-creative", "games": "t-creative", "prompting": "t-prompting",
}
out = []
zh_dir = os.path.join(ROOT, "data-src", "ai-boost", "zh")
for fn in sorted(os.listdir(zh_dir)):
    m = re.match(r"([a-z]+)(-\d+)?\.md$", fn)
    if not m or m.group(1) not in AI_BOOST_CAT:
        continue
    text = open(os.path.join(zh_dir, fn), encoding="utf-8", errors="replace").read()
    for mm in re.finditer(r"<details><summary><b>(.*?)</b>(.*?)</summary>\s*```[a-zA-Z]*\n(.*?)```", text, re.S):
        title, body = mm.group(1).strip(), mm.group(3).strip()
        if keep(title, body):
            out.append(row(title, body, AI_BOOST_CAT[m.group(1)], "ai-boost-text",
                           f"https://github.com/ai-boost/awesome-prompts/blob/main/library/zh/{fn}",
                           "ai-boost", "zh", tags=[m.group(1)]))
dump_split(out, "ai-boost-zh-text")
print("ai-boost zh text:", len(out), Counter(r["cat"] for r in out))
for fn in sorted(os.listdir(OUT)):
    print(fn, os.path.getsize(os.path.join(OUT, fn)))
