#!/usr/bin/env python3
"""把「卡諾國家銀行」Artifact 的頁面與後台設定轉成 GitHub 版。

用法：python tools/build_site.py <index.html> <data.json>
  index.html：Artifact 的頁面
  data.json：{"cfg": site/config 的內容（沒有就 {}）, "events": [events 裡的所有文件]}
每天的匯率由頁面自己計算，不需要更新；後台新增或修改事件、平常水準後才要重跑。
後台在 Artifact，GitHub 版只有讀者頁面。
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent
URL = "https://xavier71212.github.io/canal-national-bank/"
DESK = "https://claude.ai/artifact/YYF35gqv6fzBhLEqKt6Qpa"
s = Path(sys.argv[1]).read_text(encoding="utf-8")
data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))


def r(a, b):
    global s
    if s.count(a) != 1:
        raise SystemExit(f"頁面已改版，找不到要替換的內容（{s.count(a)} 處）：{a[:80]}")
    s = s.replace(a, b)


desc = "卡諾國家銀行 National Bank of Canal：虛構世界「文明區域」14種貨幣的每日參考匯率、走勢圖與換算，有中文、英文與托拉語。"
s, n = re.subn(r'<meta name="claude:search"[^>]*>', lambda _: f'''<meta name="description" content="{desc}">
<link rel="canonical" href="{URL}">
<link rel="icon" type="image/svg+xml" href="logo.svg">
<link rel="apple-touch-icon" href="icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="卡諾國家銀行"><meta property="og:title" content="卡諾國家銀行 National Bank of Canal">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{URL}"><meta property="og:image" content="{URL}cover.png">
<meta name="twitter:card" content="summary_large_image">''', s)
if n != 1:
    raise SystemExit("找不到 claude:search")

events = []
for e in data.get("events", []):
    e = {k: v for k, v in e.items() if k != "updated"}
    if e.get("pub") is False:  # 不公告的事件只留數字，標題與說明不放進公開檔案
        e = {**e, "title": "", "note": "", "tr": {}}
    events.append(e)
snap = json.dumps({"cfg": data.get("cfg") or {}, "events": events}, ensure_ascii=False).replace("<", "\\u003c")
r('<script type="application/json" id="snap">{"cfg":{},"events":[]}</script>', f'<script type="application/json" id="snap">{snap}</script>')
r("const ADMIN_URL='';", f"const ADMIN_URL='{DESK}';")
r("l.href=a?'#home':'#admin'", "l.href=a?'#home':ADMIN_URL+'#admin'")
r('<main id="pub">', '<noscript><p class="w">請開啟 JavaScript 以查看匯率。Please turn on JavaScript to see the rates.</p></noscript>\n<main id="pub">')
(OUT / "index.html").write_text(s, encoding="utf-8")
print(f"完成：{len(events)} 個事件")
