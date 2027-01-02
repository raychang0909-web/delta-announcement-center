#!/usr/bin/env python3
"""Daily updater: Garena《三角洲行動》official announcements.

Checks both the system (系統公告) and event (活動公告) lists.
- Existing items missing an official link get backfilled by date + title match.
- Only announcements newer than the newest stored date are added, so old
  pinned/promotional event posts do not flood the archive.
- Every stored item keeps its official sourceUrl ("點一下看完整資料").
"""
import json, re
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "announcements.json"
CATEGORIES = ["system", "event"]
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DeltaAnnouncementCenter/1.0)"}
DATE_RE = re.compile(r"(20\d{2})[年/.-](\d{1,2})[月/.-](\d{1,2})日?")

def fetch(url):
    with urlopen(Request(url, headers=HEADERS), timeout=25) as r:
        return r.read()

def clean(v):
    return re.sub(r"\s+", " ", v or "").strip()

def parse_date(v):
    m = DATE_RE.search(v or "")
    return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}" if m else None

def norm(s):
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]", "", (s or "").lower())

def listing_cards(category):
    list_url = f"https://deltaforce.garena.com/zh_tw/news/{category}"
    soup = BeautifulSoup(fetch(list_url), "html.parser")
    cards, seen = [], set()
    for a in soup.select(f'a[href*="/zh_tw/news/{category}/"]'):
        url = urljoin(list_url, a.get("href", ""))
        if url in seen:
            continue
        seen.add(url)
        node, card_text = a, ""
        for _ in range(6):
            if node is None:
                break
            text = clean(node.get_text(" ", strip=True))
            if DATE_RE.search(text):
                card_text = text
                break
            node = node.parent
        date = parse_date(card_text)
        if date:
            cards.append({"date": date, "cardText": card_text, "sourceUrl": url})
    return cards

def article_title_and_summary(url):
    soup = BeautifulSoup(fetch(url), "html.parser")
    title = clean(soup.title.get_text() if soup.title else "")
    title = re.sub(r"\s*[|｜]\s*三角洲行動.*$", "", title).strip()
    sections, seen = [], set()
    for el in soup.select("h1,h2,h3"):
        v = clean(el.get_text(" ", strip=True))
        if len(v) >= 2 and v not in seen:
            seen.add(v)
            sections.append(v)
    if sections:
        summary = "本次公告涵蓋：" + "、".join(sections[:12]) + "。詳細內容與時間請看官方原文。"
    else:
        summary = "詳細內容與時間請看官方原文。"
    return title, summary[:420]

def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    items = data.setdefault("announcements", [])
    cards = []
    for cat in CATEGORIES:
        try:
            cards += listing_cards(cat)
        except Exception as exc:
            print(f"List fetch failed ({cat}): {exc}")
    known_urls = {i.get("sourceUrl") for i in items if i.get("sourceUrl")}
    newest = max((i.get("date", "") for i in items), default="0000-00-00")
    added = backfilled = 0
    for card in cards:
        if card["sourceUrl"] in known_urls:
            continue
        # Backfill a missing official link on an existing item (same date, similar title).
        same_date = [i for i in items if i.get("date") == card["date"] and not i.get("sourceUrl")]
        if same_date:
            best = max(same_date, key=lambda i: SequenceMatcher(None, norm(i["title"]), norm(card["cardText"])).ratio())
            best["sourceUrl"] = card["sourceUrl"]
            known_urls.add(card["sourceUrl"])
            backfilled += 1
            continue
        # Only add genuinely new announcements.
        if card["date"] <= newest:
            continue
        try:
            title, summary = article_title_and_summary(card["sourceUrl"])
        except Exception as exc:
            print(f"Skip article fetch error {card['sourceUrl']}: {exc}")
            continue
        if not title:
            continue
        items.append({"date": card["date"], "title": title, "summary": summary, "sourceUrl": card["sourceUrl"]})
        known_urls.add(card["sourceUrl"])
        added += 1
    items.sort(key=lambda x: (x.get("date", ""), x.get("title", "")), reverse=True)
    now = datetime.now(ZoneInfo("Asia/Taipei"))
    data["lastCheckedAt"] = now.strftime("%Y-%m-%d %H:%M:%S")
    if added or backfilled:
        data["updatedAt"] = now.strftime("%Y-%m-%d")
    data["source"] = "Garena《三角洲行動》台灣官方公告"
    data["sourceNote"] = "每天台灣時間 17:00 檢查 Garena 官方公告（系統公告與活動公告）。每則附官方原文連結，完整內容以官方公告為準。"
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added {added}; backfilled links {backfilled}; total {len(items)}; Taiwan time {data['lastCheckedAt']}")

if __name__ == "__main__":
    main()
