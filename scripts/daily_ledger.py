#!/usr/bin/env python3
"""已见台账工具：每日搜集防重复抓。

台账文件 data-src/daily/seen-urls.txt，一行一个原帖 URL（# 开头为注释）。
用法：
  python3 scripts/daily_ledger.py seed          # 用现有站内条目的 source_url 初始化/补齐台账
  python3 scripts/daily_ledger.py check URL...  # 打印每个 URL 是否已见（seen/new）
  python3 scripts/daily_ledger.py add URL...    # 把 URL 追加进台账（去重）
每日搜集流程：候选先 check，只抓 new；写完增量文件后把本批原帖 URL 全部 add
（包括被过滤掉的，避免明天重复评估）。
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "data-src", "daily", "seen-urls.txt")

def load():
    seen = set()
    if os.path.exists(LEDGER):
        for line in open(LEDGER, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                seen.add(line.rstrip("/"))
    return seen

def save_new(urls):
    seen = load()
    fresh = [u.rstrip("/") for u in urls if u and u.rstrip("/") not in seen]
    if fresh:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "a", encoding="utf-8") as f:
            for u in fresh:
                f.write(u + "\n")
    return fresh

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "seed":
        urls = set()
        for path in glob.glob(os.path.join(ROOT, "site", "data", "*.json")):
            if path.endswith("meta.json"):
                continue
            for e in json.load(open(path, encoding="utf-8")):
                u = (e.get("source_url") or "").strip()
                # 只登记具体帖子/作品页，仓库根链接不算已见帖子
                if u.startswith("http") and u.count("/") >= 4:
                    urls.add(u)
        fresh = save_new(sorted(urls))
        print(f"seed: {len(urls)} urls from site data, {len(fresh)} new, ledger total {len(load())}")
    elif cmd == "check":
        seen = load()
        for u in args:
            print(("seen " if u.rstrip("/") in seen else "new  ") + u)
    elif cmd == "add":
        fresh = save_new(args)
        print(f"added {len(fresh)}, ledger total {len(load())}")
    else:
        print(__doc__); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
