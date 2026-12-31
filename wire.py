#!/usr/bin/env python3
"""Pulls music, entertainment and business headlines from data/feeds.json into data/wire.json.

Headline, outlet, time and link only: no article text and no photos are
copied. Crime, death and court stories are skipped (skip_words), because this
is an artist's site. Standard library only. Run build.py afterwards.
"""
import html, json, re, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

UA = "Mozilla/5.0 (compatible; DJMatariNewsroom/1.0; +https://djmatari.com)"
ATOM = "{http://www.w3.org/2005/Atom}"


def when(text):
    try:
        d = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat((text or "").replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def parse(raw, source):
    root, out = ET.fromstring(raw), []
    for e in list(root.iter("item")) + list(root.iter(ATOM + "entry")):
        title = e.findtext("title") or e.findtext(ATOM + "title") or ""
        link = e.findtext("link") or ""
        if not link and e.find(ATOM + "link") is not None:
            link = e.find(ATOM + "link").get("href", "")
        d = when(e.findtext("pubDate") or e.findtext(ATOM + "published") or e.findtext(ATOM + "updated"))
        title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", title))).strip()
        link = link.strip()
        if title and d and re.match(r"https?://", link):
            out.append({"title": title, "url": link, "source": source, "time": d.astimezone(timezone.utc).isoformat(timespec="minutes")})
    return out


def pick(items, skip, now, seen, limit=12, per=4, days=4):
    bad = re.compile(r"\b(?:%s)" % "|".join(map(re.escape, skip)), re.I)
    cut, count, out = (now - timedelta(days=days)).isoformat(), {}, []
    ahead = (now + timedelta(minutes=10)).isoformat()
    for i in sorted(items, key=lambda x: x["time"], reverse=True):
        key = i["title"].lower()
        if not cut < i["time"] < ahead or key in seen or bad.search(i["title"]) or count.get(i["source"], 0) >= per:
            continue
        seen.add(key)
        count[i["source"]] = count.get(i["source"], 0) + 1
        out.append(i)
    return out[:limit]


def main():
    cfg = json.load(open("data/feeds.json", encoding="utf-8"))
    last, now, seen, wire = json.load(open("data/wire.json", encoding="utf-8")), datetime.now(timezone.utc), set(), []
    for section in ("business", "music", "entertainment"):  # a story in two feeds goes to the narrower section
        items = []
        for name, url in cfg["sections"][section]:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                got = parse(urllib.request.urlopen(req, timeout=20).read(), name)
                items += got
                print("ok  ", section, name, len(got))
            except Exception as e:
                print("skip", section, name, type(e).__name__)
        kept = pick(items, cfg["skip_words"], now, seen, days=9 if section == "business" else 4) or [i for i in last if i.get("section") == section]
        wire += [dict(i, section=section) for i in kept]
        print("kept", section, len(kept))
    json.dump(wire, open("data/wire.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
