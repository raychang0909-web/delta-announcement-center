#!/usr/bin/env python3
import json, re, sys, urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "announcements.json"
LIST_URL = "https://deltaforce.garena.com/zh_tw/news/system"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DeltaAnnouncementCenter/1.0)"}
DATE_RE = re.compile(r"(20\d{2})[年/.-](\d{1,2})[月/.-](\d{1,2})日?")
# Daily updater for the official Taiwan announcement archive.
# Manual refresh check triggered on 2027-01-01.
# Conservative filter: omit complete articles containing restricted weapon-related details.
RESTRICTED = re.compile(r"武器|槍械|槍枝|槍彈|彈藥|子彈|射擊|瞄準|開火|傷害數值|槍口|槍管|彈匣|瞄準鏡|握把|槍托|後座力|射速|穿透|爆炸物|手榴彈|地雷|火箭筒|榴彈|爆破裝置|戰術裝備|武器平衡|槍械平衡")

def fetch(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=25) as response:
        return response.read()

def clean(value):
    return re.sub(r"\s+", " ", (value or "")).strip()

def parse_date(value):
    m = DATE_RE.search(value or "")
    if not m:
        return None
    y, month, day = map(int, m.groups())
    return f"{y:04d}-{month:02d}-{day:02d}"

def listing_cards(raw):
    soup = BeautifulSoup(raw, "html.parser")
    cards = {}
    for a in soup.select('a[href*="/zh_tw/news/system/"]'):
        url = urljoin(LIST_URL, a.get("href", ""))
        title = clean(a.get("aria-label") or a.get("title") or a.get_text(" ", strip=True))
        title = re.sub(r"(閱讀更多|查看詳情)$", "", title).strip()
        if not title or RESTRICTED.search(title):
            continue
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
        if date and url not in cards:
            cards[url] = {"date": date, "title": title, "sourceUrl": url}
    return list(cards.values())

def safe_summary(url):
    soup = BeautifulSoup(fetch(url), "html.parser")
    for tag in soup.select("script,style,nav,footer,header,button,noscript"):
        tag.decompose()
    main = soup.find("main") or soup.body or soup
    if RESTRICTED.search(clean(main.get_text(" ", strip=True))):
        return None
    sections, seen = [], set()
    for el in main.select("h2,h3,h4"):
        value = clean(el.get_text(" ", strip=True))
        if len(value) >= 2 and value not in seen:
            seen.add(value)
            sections.append(value)
    if not sections:
        return None
    # Use section labels to create a concise overview rather than republishing article text.
    summary = "本次公告涵蓋：" + "、".join(sections[:12]) + "。詳細活動內容與時間請以官方原文為準。"
    return summary[:420]

def main():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    cards = listing_cards(fetch(LIST_URL))
    existing = {(x.get("date"), x.get("title")): x for x in data.get("announcements", [])}
    checked = added = 0
    for card in cards:
        key = (card["date"], card["title"])
        old = existing.get(key)
        if old and old.get("sourceUrl"):
            continue
        checked += 1
        try:
            summary = safe_summary(card["sourceUrl"])
        except Exception as exc:
            print(f"Skip article fetch error: {card['title']}: {exc}")
            continue
        # Only publish an article and its direct link after the full page passes the filter.
        if not summary:
            continue
        item = {**card, "summary": summary}
        if old:
            old.update(item)
        else:
            data.setdefault("announcements", []).append(item)
            existing[key] = item
            added += 1
    data["announcements"] = sorted(data.get("announcements", []), key=lambda x: (x.get("date", ""), x.get("title", "")), reverse=True)
    now = datetime.now(ZoneInfo("Asia/Taipei"))
    data["lastCheckedAt"] = now.strftime("%Y-%m-%d %H:%M:%S")
    if added:
        data["updatedAt"] = now.strftime("%Y-%m-%d")
    data["source"] = "Garena《三角洲行動》台灣官方公告"
    data["sourceNote"] = "每天台灣時間 17:00 檢查官方公告。僅收錄通過安全篩選的公告；含有限制細節的公告不會加入，也不會建立直達連結。概括內容由官方頁面標題與一般活動說明整理。"
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Checked {checked}; added {added}; total {len(data.get('announcements', []))}; Taiwan time {data['lastCheckedAt']}")

if __name__ == "__main__":
    main()
