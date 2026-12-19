#!/usr/bin/env python3
"""يسحب أخبار Blox Fruits من خلاصات RSS ويكتبها في data/auto.json (بدون مكتبات خارجية)."""
import json, re, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "auto.json"

# (الاسم، الرابط، هل نفلتر بالكلمات المفتاحية؟)
FEEDS = [
    ("Google News", "https://news.google.com/rss/search?q=%22Blox+Fruits%22+when:14d&hl=en-US&gl=US&ceid=US:en", True),
    ("Beebom", "https://beebom.com/tag/roblox/feed/", True),
    # لإضافة قناة يوتيوب: خذ channel_id للقناة وأضف سطراً مثل:
    # ("YouTube: اسم القناة", "https://www.youtube.com/feeds/videos.xml?channel_id=XXXXXXXX", False),
]
KEYWORDS = ("blox fruits", "blox fruit", "bloxfruits", "blox bulletin")
SKIP = ("codes",)          # نتجاهل مقالات الأكواد لأنها كثيرة ومكررة
MAX_ITEMS = 40
ATOM = "{http://www.w3.org/2005/Atom}"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (blox-news-bot)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def to_dt(text):
    if not text:
        return datetime.now(timezone.utc)
    try:
        d = parsedate_to_datetime(text)
    except Exception:
        try:
            d = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except Exception:
            return datetime.now(timezone.utc)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def kind(title):
    t = title.lower()
    if "bulletin" in t:
        return "bulletin"
    if any(w in t for w in ("leak", "rumor", "rumour", "datamine")):
        return "leak"
    if any(w in t for w in ("update", "patch", "event", "rework")):
        return "update"
    return "news"


def parse(name, url, use_filter):
    root = ET.fromstring(get(url))
    rows = []
    for it in root.iter("item"):                                  # RSS
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        desc = re.sub(r"<[^>]+>", " ", it.findtext("description") or "")
        src = (it.findtext("source") or name).strip()
        rows.append((title, link, desc, src, to_dt(it.findtext("pubDate"))))
    for e in root.iter(ATOM + "entry"):                           # Atom / YouTube
        l = e.find(ATOM + "link")
        rows.append(((e.findtext(ATOM + "title") or "").strip(),
                     l.get("href", "") if l is not None else "",
                     e.findtext(ATOM + "summary") or "", name,
                     to_dt(e.findtext(ATOM + "published"))))
    out = []
    for title, link, desc, src, dt in rows:
        blob = (title + " " + desc).lower()
        if not title or not link.startswith("https://"):
            continue
        if use_filter and not any(k in blob for k in KEYWORDS):
            continue
        if any(s in title.lower() for s in SKIP):
            continue
        out.append({"title": title, "link": link, "source": src,
                    "date": dt.strftime("%Y-%m-%d"), "ts": dt.timestamp(), "kind": kind(title)})
    return out


def main():
    items, ok = [], 0
    for name, url, flt in FEEDS:
        try:
            items += parse(name, url, flt)
            ok += 1
        except Exception as ex:
            print(f"تحذير: فشل جلب {name}: {ex}")
    if not ok:
        print("كل الخلاصات فشلت، نبقي الملف القديم كما هو.")
        return
    seen, final = set(), []
    for it in sorted(items, key=lambda x: x["ts"], reverse=True):
        key = re.sub(r"\W+", "", it["title"].lower())[:60]
        if key in seen:
            continue
        seen.add(key)
        it.pop("ts")
        final.append(it)
    final = final[:MAX_ITEMS]
    old = json.loads(OUT.read_text("utf-8")) if OUT.exists() else {}
    if old.get("items") == final:
        print("ما فيه جديد.")
        return
    OUT.write_text(json.dumps({"updated": datetime.now(timezone.utc).isoformat(timespec="minutes"),
                               "items": final}, ensure_ascii=False, indent=1), "utf-8")
    print(f"تم تحديث {len(final)} خبر.")


if __name__ == "__main__":
    main()
