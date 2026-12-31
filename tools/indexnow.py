"""Tell Bing, Yandex and the other IndexNow engines which pages exist. Free, no account."""
import json, re, urllib.request
S = json.load(open("data/site.json"))
urls = re.findall(r"<loc>(.*?)</loc>", open("docs/sitemap.xml").read())
host = urls[0].split("/")[2]
body = json.dumps({"host": host, "key": S["indexnow_key"], "keyLocation": f"https://{host}/{S['indexnow_key']}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=30) as r:
    print("IndexNow", r.status, len(urls), "pages")
