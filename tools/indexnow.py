"""Tell Bing, Yandex and the other IndexNow engines which pages exist, and tell news readers
(through the WebSub hub named in feed.xml) that there is something new. Free, no account."""
import json, re, urllib.parse, urllib.request
S = json.load(open("data/site.json"))
urls = re.findall(r"<loc>(.*?)</loc>", open("docs/sitemap.xml").read())
host = urls[0].split("/")[2]
body = json.dumps({"host": host, "key": S["indexnow_key"], "keyLocation": f"https://{host}/{S['indexnow_key']}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=30) as r:
    print("IndexNow", r.status, len(urls), "pages")
hub = urllib.parse.urlencode({"hub.mode": "publish", "hub.url": f"https://{host}/feed.xml"}).encode()
with urllib.request.urlopen("https://pubsubhubbub.appspot.com/", hub, timeout=30) as r:
    print("WebSub", r.status)
