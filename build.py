#!/usr/bin/env python3
"""Builds djmatari.com into docs/ from the files in data/.

Never edit docs/*.html by hand: change data/ (or the templates here) and run
    python3 build.py              the live site
    python3 build.py --preview X  one self-contained preview page in folder X
Standard library only.
"""
import html, json, os, re, shutil, sys
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from urllib.parse import quote
from xml.sax.saxutils import escape as xesc

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
load = lambda n: json.load(open("data/%s.json" % n, encoding="utf-8"))
S, RELEASES, PRODUCTS, BOOKS, STORIES = (load(n) for n in ("site", "releases", "products", "books", "stories"))
PROOF, PACKAGES = load("proof"), load("packages")
WIRE = load("wire") if os.path.exists("data/wire.json") else []
BASE = "https://" + S["domain"] + "/"
SINGLE = RELEASES[0]
OWN = [s for s in STORIES if s.get("slug")]
ELSEWHERE = sorted((s for s in STORIES if s.get("url")), key=lambda s: s["date"], reverse=True)
PT = timezone(timedelta(hours=-8))
NOW = datetime.now(timezone.utc)
e = lambda s: html.escape(str(s), quote=True)
nice = lambda d: "{0:%B} {0.day}, {0.year}".format(datetime.strptime(d, "%Y-%m-%d"))
DESC = ("Official site of DJ Matari, Los Angeles DJ, songwriter and producer. Hear the new single "
        "“Make the Night Move,” shop the merch, read the newsroom and book a show.")
NAV = [("music", "Music"), ("shop", "Shop"), ("newsroom", "Newsroom"), ("books", "Books"), ("about", "About"), ("press", "Press kit")]


def mail(to, subject, body=""):
    return "mailto:%s?subject=%s%s" % (to, quote(subject), "&amp;body=" + quote(body) if body else "")


def ext(url):
    return 'href="%s" target="_blank" rel="noopener"' % e(url)


def rich(text):
    """[label](link) inside story text."""
    out = e(text)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  lambda m: '<a %s>%s</a>' % (ext(html.unescape(m[2])) if m[2].startswith("http") else 'href="%s"' % m[2], m[1]), out)


# ------------------------------------------------------------ shared blocks
def listen(r, n=None, cls=""):
    return '<div class="btns %s">%s</div>' % (cls, "".join(
        '<a class="btn%s" %s>%s</a>' % ("" if i == 0 else " line", ext(u), e(name)) for i, (name, u) in enumerate(r["links"][:n])))


def product_card(p):
    if p["buy"]:
        act = '<a class="btn small" %s>Buy now</a>' % ext(p["buy"])
    else:
        act = '<a class="btn small" href="%s">Reserve yours</a>' % mail(
            S["email_general"], "Reserve: " + p["name"], "Hi, please reserve the %s for me and send the checkout link when it opens.\n\nSize:\nQuantity:\nShip to (city, country):\n" % p["name"])
    price = '<b>%s</b>' % e(p["price"]) if p["price"] else ""
    return ('<article class="item" id="item-%s"><img src="img/merch-%s.jpg" alt="%s: %s" width="1200" height="1200" loading="lazy">'
            '<h3>%s</h3><p>%s</p><div class="row">%s%s</div></article>') % (e(p["id"]), e(p["id"]), e(p["name"]), e(p["detail"]), e(p["name"]), e(p["detail"]), act, price)


def shop_note():
    if all(p["buy"] for p in PRODUCTS):
        return "Printed to order and shipped to your door."
    return ("Every piece is open for reservations. Nothing is charged when you reserve: write to "
            '<a href="%s">%s</a> and you get the checkout link first.' % (mail(S["email_general"], "Merch reservation"), e(S["email_general"])))


def book_card(b):
    return ('<article class="bk"><img src="img/book-%s.jpg" alt="Cover of %s by Terry Bryant" loading="lazy"><div><h3>%s</h3><p>%s</p>'
            '<a class="btn small" %s>Buy ebook, $9.99</a></div></article>') % (e(b["slug"]), e(b["title"]), e(b["title"]), e(b["line"]), ext(b["buy"]))


def story_card(s, big=False):
    return ('<article class="story%s"><a href="%s.html"><img src="img/%s" alt="%s" loading="lazy"></a><div><small>%s · %s</small>'
            '<h3><a href="%s.html">%s</a></h3><p>%s</p></div></article>') % (
        " big" if big else "", s["slug"], e(s["image"]), e(s["alt"]), e(s["kind"]), nice(s["date"]), s["slug"], e(s["title"]), e(s["dek"]))


SECTIONS = [("music", "Music"), ("entertainment", "Entertainment"), ("business", "The business")]


def wire_list(n, section=None):
    """One section's headlines, or a mix that takes turns between the sections."""
    lists = [[w for w in WIRE if w["section"] == k] for k, _ in SECTIONS if section in (None, k)]
    mix = [l[i] for i in range(n) for l in lists if i < len(l)]
    rows = "".join('<li><a %s>%s</a><small>%s · %s</small></li>' % (
        ext(w["url"]), e(w["title"]), e(w["source"]), "{0:%b} {0.day}".format(datetime.fromisoformat(w["time"]).astimezone(PT))) for w in mix[:n])
    return '<ul class="wire">%s</ul>' % (rows or "<li>Headlines are refreshing. Check back within the hour.</li>")


def elsewhere_list():
    return '<ul class="wire">%s</ul>' % "".join('<li><a %s>%s</a><small>%s · %s · %s</small></li>' % (
        ext(s["url"]), e(s["title"]), e(s["kind"]), e(s["source"]), nice(s["date"])) for s in ELSEWHERE)


def singles():
    out = []
    for r in RELEASES:
        art = ('<img src="img/make-the-night-move-700.jpg" alt="Make the Night Move cover art" loading="lazy">'
               if r is SINGLE else '<span class="sleeve s-%s"><i>%s</i></span>' % (r["slug"], e(r["title"])))
        out.append('<article class="single"><a href="%s.html" aria-label="%s">%s</a><h3><a href="%s.html">%s</a></h3><small>%s · %s</small><p>%s</p>%s</article>' % (
            r["slug"], e(r["title"]), art, r["slug"], e(r["title"]), e(r["genre"]), nice(r["date"]), e(r["blurb"]), listen(r, 2, "tight")))
    return '<div class="singles">%s</div>' % "".join(out)


def fan_band():
    """Sign-up box. With no list service yet it writes an email for the fan to send; with one, it posts straight to it."""
    live = S["fan_list_form_action"]
    form = ('<form class="join" %s><label>First name<input name="%s" autocomplete="given-name" required></label>'
            '<label>Email<input name="%s" type="email" autocomplete="email" required></label><button class="btn">Send me the wallpapers</button>'
            '<p class="fine">%s</p><p class="done" role="status" hidden></p></form>') % (
        ('method="post" action="%s"' % e(live)) if live else 'data-to="%s"' % e(S["email_general"]),
        e(S.get("fan_list_name_field") or "name"), e(S.get("fan_list_email_field") or "email"),
        "Unsubscribe any time." if live else "This opens your email app with the message written. Press send and you are on the list.")
    soc = "".join('<a class="btn line" %s>%s</a>' % (ext(u), e(n)) for n, u in S["social"])
    return ('<section class="band rose"><div class="in two"><div><h2>Get on the list</h2><p>Join and get three “Make the Night Move” phone wallpapers, free. New music, show dates and merch drops go to the list first.</p><img class="gift" src="img/wallpapers.jpg" alt="Three phone wallpapers: the Make the Night Move cover, a Night Move lettering and a lyric" width="1200" height="800" loading="lazy">%s</div>'
            '<div><h2>Follow and tag</h2><p>Post your night move to the song with #MakeTheNightMove and tag @djmatari on Instagram or @terrydjmatari on TikTok.</p><div class="btns">%s</div></div></div></section>') % (form, soc)


def proof():
    """The track record. Quotes and past events appear only once real ones are in data/proof.json."""
    out = '<div class="facts">%s</div>' % "".join('<a href="%s"><b>%s</b><span>%s</span></a>' % (u, e(a), e(b)) for a, b, u in PROOF["facts"])
    if PROOF["quotes"]:
        out += '<div class="grid2 quotes">%s</div>' % "".join('<blockquote><p class="lyric">“%s”</p><cite>%s, %s</cite></blockquote>' % (e(q["quote"]), e(q["name"]), e(q["role"])) for q in PROOF["quotes"])
    if PROOF["events"]:
        out += '<div class="grid3 pics">%s</div>' % "".join('<figure><img src="img/%s" alt="%s" loading="lazy"><figcaption>%s, %s, %s</figcaption></figure>' % (
            e(v["image"]), e(v["alt"]), e(v["title"]), e(v["place"]), nice(v["date"])) for v in PROOF["events"])
    return '<section class="band wine"><div class="in"><h2>The work so far</h2>%s</div></section>' % out


def packages():
    return '<div class="grid3 packs">%s</div>' % "".join('<article%s><h3>%s</h3><p>%s</p><ul>%s</ul><b>%s</b><a class="btn small" href="#bookform" data-pack="%s">Choose this</a></article>' % (
        ' class="lead"' if p.get("lead") else "", e(p["name"]), e(p["line"]), "".join("<li>%s</li>" % e(i) for i in p["includes"]),
        "From " + e(p["from"]) if p["from"] else "Price quoted for your date", e(p["type"])) for p in PACKAGES)


# ------------------------------------------------------------ pages
def new_year():
    """New Year's greeting on the home page; drops itself after January 10, 2027 (Los Angeles)."""
    return (datetime.now(timezone.utc) - timedelta(hours=8)).strftime("%Y-%m-%d") <= "2027-01-10"


def p_home():
    if new_year():
        tag, lyric, lead = "Happy New Year from DJ Matari", "Come make this New Year’s night move as we bring in 2027. I saved a little room for you.", "Hear it, then wear it: reserve the 2027 New Year’s drop"
        film = '<p class="more"><a href="bring-in-2027-make-the-night-move.html">Watch the New Year’s video</a></p>'
    else:
        tag, lyric, lead = "The new single, out now worldwide", "“Come make the night move, I saved a little room for you.”", "Hear it, then wear it: see the 2027 drop"
        film = ""
    return f'''
<section class="hero"><div class="say"><p class="tagline">{tag}</p><h1>Make the Night Move</h1>
<p class="lyric">{lyric}</p>{listen(SINGLE, 2)}
<p class="more"><a href="shop.html">{lead}</a></p>{film}<p class="more"><a href="make-the-night-move.html">All streaming links and the story of the song</a></p></div>
<img src="img/make-the-night-move-cover.jpg" alt="Make the Night Move cover: DJ Matari in a rose-embroidered tuxedo under pink neon and a night skyline" width="1400" height="1400"></section>
<section class="band ivory"><div class="in"><div class="head"><h2>The 2027 New Year’s drop</h2><a href="shop.html">See the whole shop</a></div>
<div class="grid3">{"".join(product_card(p) for p in PRODUCTS[:3])}</div><p class="fine">{shop_note()}</p></div></section>
<section class="band"><div class="in"><div class="head"><h2>Newsroom</h2><a href="newsroom.html">All stories</a></div>
<div class="news"><div>{story_card(OWN[0], True)}</div><div>{"".join(story_card(s) for s in OWN[1:3])}</div>
<div class="side"><h3>Industry headlines</h3>{wire_list(6)}</div></div></div></section>
<section class="band ivory"><div class="in"><div class="head"><h2>The music</h2><a href="music.html">Full catalog</a></div>{singles()}</div></section>
{proof()}
<section class="split"><img src="img/dj-matari-coat.jpg" alt="DJ Matari in a rose-embroidered tuxedo with a pink neon glow" loading="lazy"><div><h2>Bring DJ Matari to your city</h2>
<p>Live shows, DJ sets, club nights, festivals, private and corporate events, red carpets, radio and TV. Based in Los Angeles and ready to fly.</p>
<div class="btns"><a class="btn" href="book.html">Request a booking</a><a class="btn line" href="press.html">Press kit</a></div></div></section>
{fan_band()}
<section class="band ivory"><div class="in"><div class="head"><h2>Books by Terry Bryant</h2><a href="books.html">About the series</a></div>
<div class="covers">{"".join(f'<a {ext(b["buy"])}><img src="img/book-{b["slug"]}.jpg" alt="{e(b["title"])}, ebook, $9.99" loading="lazy"></a>' for b in BOOKS)}</div>
<p class="fine">Six ebooks on Hollywood, AI and money, $9.99 each. Tap a cover to buy.</p></div></section>'''


def p_music():
    return f'''<section class="band wine top"><div class="in"><h1>Music</h1><p class="intro">Three singles across R&amp;B, dance and gospel, all streaming now.</p>{singles()}</div></section>
<section class="band"><div class="in two"><div><h2>License a song</h2><p>“Make the Night Move” is available for TV, film, ads, trailers and games, with one contact for the recording and the song.</p>
<div class="btns"><a class="btn" {ext("https://prstarpower.com/dj-matari-sync.html")}>Licensing details</a></div></div>
<div><h2>Use it in your video</h2><p>On TikTok, Instagram or Facebook, search the sound library for “Make the Night Move” by DJ Matari and add it to your post.</p></div></div></section>{fan_band()}'''


def p_release(r):
    art = '<img src="img/make-the-night-move-cover.jpg" alt="Make the Night Move cover art">' if r is SINGLE else '<span class="sleeve s-%s"><i>%s</i></span>' % (r["slug"], e(r["title"]))
    facts = [("Artist", "DJ Matari"), ("Released", nice(r["date"])), ("Genre", r["genre"])] + [(k.upper(), r[k]) for k in ("isrc", "upc") if r.get(k)]
    story = ""
    if r is SINGLE:
        story = '''<section class="band wine"><div class="in two"><div><h2>The hook</h2><p class="lyric">“Come make the night move, I saved a little room for you. Slide into my groove, let me put a little smile on you.”</p></div>
<div><h2>The story</h2><p>Written and produced by DJ Matari in Los Angeles, “Make the Night Move” begins as a slow R&amp;B and hip-hop groove and lifts into house. It is a love song about small moments: a borrowed jacket, a phone screen fading to black, a two-step in the kitchen.</p>
<p>“This song is about the people who make your night. I want everyone, everywhere, to catch the vibe: slow down, pull someone close, and let the night move,” says DJ Matari.</p></div></div></section>
<section class="band ivory"><div class="in"><div class="head"><h2>Wear the song</h2><a href="shop.html">See the whole shop</a></div><div class="grid3">''' + "".join(product_card(p) for p in PRODUCTS[:3]) + '</div></div></section>'
    return f'''<section class="band top"><div class="in release"><div class="art">{art}</div><div><h1>{e(r["title"])}</h1><p class="intro">{e(r["blurb"])}</p>
{listen(r, None, "wide")}<dl>{"".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts)}</dl></div></div></section>{story}{fan_band()}'''


def p_shop():
    return f'''<section class="band ivory top"><div class="in"><h1>The 2027 New Year’s drop</h1><p class="intro">{shop_note()}</p><div class="grid3">{"".join(product_card(p) for p in PRODUCTS if p.get("drop") == "2027")}</div></div></section>
<section class="band ivory"><div class="in"><div class="head"><h2>The first drop</h2></div><div class="grid3">{"".join(product_card(p) for p in PRODUCTS if p.get("drop") != "2027")}</div></div></section>
<section class="band"><div class="in"><div class="head"><h2>Read the author</h2><a href="books.html">About the series</a></div><div class="books">{"".join(map(book_card, BOOKS[:3]))}</div></div></section>{fan_band()}'''


def shop_strip(items):
    return '<section class="band ivory"><div class="in"><div class="head"><h2>From the shop</h2><a href="shop.html">See everything</a></div><div class="grid3">%s</div></div></section>' % "".join(map(product_card, items))


def p_newsroom():
    cols = "".join('<div id="%s"><h2>%s</h2>%s</div>' % (k, t, wire_list(10, k)) for k, t in SECTIONS)
    return f'''<section class="band top"><div class="in"><h1>Newsroom</h1><p class="intro">Music, entertainment and the business of the business. Our own stories first, then the industry's headlines, refreshed every hour.</p>
<div class="news"><div>{story_card(OWN[0], True)}</div><div>{"".join(story_card(s) for s in OWN[1:4])}</div>
<div class="side"><h3>Releases and features</h3>{elsewhere_list()}</div></div></div></section>
<section class="band wine"><div class="in"><div class="desk">{cols}</div><p class="fine">Each headline opens at the outlet that reported it.</p></div></section>
{shop_strip(PRODUCTS[3:6])}{fan_band()}'''


def p_story(s):
    body = "".join("<h2>%s</h2>" % e(p[3:]) if p.startswith("## ") else "<p>%s</p>" % rich(p) for p in s["body"])
    link = BASE + s["slug"] + ".html"
    more = "".join(story_card(o) for o in OWN if o is not s)
    film = '<video controls playsinline preload="none" poster="img/%s" width="1080" height="1920" style="display:block;width:min(100%%,400px);height:auto;margin:0 auto 32px"><source src="video/%s" type="video/mp4"></video>' % (e(s["poster"]), e(s["video"])) if s.get("video") else ""
    cls = "tall" if s["image"].startswith("book-") else ""
    return f'''<article class="band top read"><div class="in"><div class="col"><h1>{e(s["title"])}</h1><p class="intro">{e(s["dek"])}</p><small>DJ Matari Newsroom · {nice(s["date"])}</small></div>
<img class="{cls}" src="img/{e(s["image"])}" alt="{e(s["alt"])}"><div class="col">{film}{body}
<div class="btns share"><a class="btn line" {ext("https://www.facebook.com/sharer/sharer.php?u=" + quote(link, ""))}>Share on Facebook</a><a class="btn line" {ext("https://twitter.com/intent/tweet?url=" + quote(link, "") + "&text=" + quote(s["title"]))}>Post on X</a><a class="btn line" {ext("https://api.whatsapp.com/send?text=" + quote(s["title"] + " " + link))}>WhatsApp</a></div></div></div></article>
<section class="band wine"><div class="in"><h2>More from the newsroom</h2><div class="grid2">{more}</div></div></section>{shop_strip(PRODUCTS[:3])}{fan_band()}'''


def p_books():
    return f'''<section class="band ivory top"><div class="in"><h1>Books by Terry Bryant</h1><p class="intro">The Hollywood Now series: plain-English guides to fame, artificial intelligence and getting paid, from the name behind DJ Matari. Six ebooks out now. Book seven is still under wraps.</p>
<div class="books">{"".join(map(book_card, BOOKS))}</div><p class="fine">Checkout is handled by Stripe.</p></div></section>{fan_band()}'''


def p_about():
    return f'''<section class="split top"><img src="img/dj-matari-rose-tux.jpg" alt="DJ Matari in a rose-embroidered tuxedo and mirrored aviators"><div><h1>About DJ Matari</h1>
<p>DJ Matari is a Los Angeles DJ, songwriter and producer whose music runs from gospel to dance to R&amp;B.</p>
<p>The first single, “Greatness,” came out in 2013. “It Gets Sweeter” followed in January 2025. The newest, “Make the Night Move,” arrived December 12, 2026, the week of DJ Matari's birthday, and is streaming worldwide.</p>
<p>DJ Matari is the stage name of Terry Bryant, a Hollywood celebrity publicist, digital media producer and the author of the Hollywood Now book series.</p>
<div class="btns"><a class="btn" href="make-the-night-move.html">Hear the new single</a><a class="btn line" href="book.html">Book a show</a></div></div></section>
<section class="band wine"><div class="in"><h2>The music so far</h2>{singles()}</div></section>{fan_band()}'''


def p_book():
    f = lambda i, l, t="text", a="": f'<label for="{i}">{l}<input id="{i}" name="{i}" type="{t}" {a}></label>'
    return f'''<section class="band wine top"><div class="in"><h1>Book DJ Matari</h1><p class="intro">Pick a starting point, then tell us about your night.</p>{packages()}</div></section>
<section class="band"><div class="in two book"><div><h2>Your request</h2><p class="intro">Live shows, DJ sets, club nights, festivals, private and corporate events, red carpets, radio, TV and podcasts. Fly-in dates are welcome worldwide.</p>
<p>Fill this in and your email app opens with the request written for you. Or write straight to:</p><p class="addr"><a href="{mail(S["email_booking"], "Booking DJ Matari")}">{e(S["email_booking"])}</a></p>
<img src="img/dj-matari-coat.jpg" alt="DJ Matari in a rose-embroidered tuxedo with a pink neon glow" loading="lazy"></div>
<form id="bookform" data-to="{e(S["email_booking"])}"><label for="bk-type">What are you booking?<select id="bk-type" name="bk-type"><option>The Night Move</option><option>DJ set</option><option>Live show</option><option>Private or corporate event</option><option>Interview or podcast</option><option>Brand partnership</option><option>Something else</option></select></label>
{f("bk-name", "Your name", a='autocomplete="name" required')}{f("bk-mail", "Your email", "email", 'autocomplete="email" required')}{f("bk-date", "Event date", "date")}{f("bk-city", "City and venue")}{f("bk-budget", "Budget")}
<label for="bk-note">Tell us about it<textarea id="bk-note" name="bk-note" rows="5"></textarea></label><button class="btn">Write my request</button><p id="bk-done" role="status"></p></form></div></section>'''


def p_press():
    pics = [("make-the-night-move-cover.jpg", "Cover art, “King of the City”"), ("dj-matari-rose-tux.jpg", "DJ Matari, rose tuxedo"), ("dj-matari-coat.jpg", "DJ Matari, rose tuxedo in neon")]
    return f'''<section class="band top"><div class="in"><h1>Press kit</h1><p class="intro">Everything a station, writer or promoter needs. Interviews and review copies: <a href="{mail(S["email_general"], "Press: DJ Matari")}">{e(S["email_general"])}</a></p>
<div class="two"><div><h2>Short bio</h2><p>DJ Matari is a Los Angeles DJ, songwriter and producer whose singles span gospel (“Greatness,” 2013), dance (“It Gets Sweeter,” 2025) and R&amp;B (“Make the Night Move,” 2026). DJ Matari is the stage name of Terry Bryant, Hollywood celebrity publicist, digital media producer and author, and is represented by PR STARPOWER.</p></div>
<div><h2>The single</h2><dl><div><dt>Title</dt><dd>Make the Night Move</dd></div><div><dt>Released</dt><dd>{nice(SINGLE["date"])}</dd></div><div><dt>Genre</dt><dd>{e(SINGLE["genre"])}</dd></div><div><dt>ISRC</dt><dd>{SINGLE["isrc"]}</dd></div><div><dt>UPC</dt><dd>{SINGLE["upc"]}</dd></div></dl>{listen(SINGLE, 2)}</div></div></div></section>
<section class="band wine"><div class="in"><h2>Photos and artwork</h2><div class="grid3 pics">{"".join(f'<figure><a href="img/{a}"><img src="img/{a}" alt="{e(b)}" loading="lazy"></a><figcaption>{e(b)}</figcaption></figure>' for a, b in pics)}</div><p class="fine">Credit: Courtesy of DJ Matari / PR STARPOWER.</p></div></section>
<section class="band"><div class="in"><h2>Releases and features</h2>{elsewhere_list()}</div></section>{proof()}{fan_band()}'''


def p_links():
    items = [("Hear “Make the Night Move”", "make-the-night-move.html"), ("Shop the first drop", "shop.html"), ("Newsroom", "newsroom.html"), ("Book DJ Matari", "book.html"), ("Books by Terry Bryant", "books.html")]
    return ('<section class="band top linkpage"><div class="in"><img src="img/make-the-night-move-700.jpg" alt="Make the Night Move cover art"><h1>DJ Matari</h1>%s</div></section>'
            % ("".join('<a class="btn%s" href="%s">%s</a>' % ("" if i == 0 else " line", u, e(t)) for i, (t, u) in enumerate(items)) + "".join('<a class="btn line" %s>%s</a>' % (ext(u), e(n)) for n, u in S["social"])))


def p_gift():
    w = [("cover", "The cover"), ("night", "Night Move lettering"), ("lyric", "The lyric")]
    return f'''<section class="band top"><div class="in"><h1>Your wallpapers</h1><p class="intro">Tap one, then press and hold the picture to save it to your phone.</p>
<div class="grid3 walls">{"".join(f'<figure><a href="img/wallpaper-{a}.jpg"><img src="img/wallpaper-{a}.jpg" alt="{b} phone wallpaper" loading="lazy"></a><figcaption>{b}</figcaption></figure>' for a, b in w)}</div>
<div class="btns"><a class="btn" href="make-the-night-move.html">Play the song</a></div></div></section>'''


def p_privacy():
    return f'''<section class="band top read"><div class="in"><div class="col"><h1>Privacy</h1><p>This site sets no cookies and runs no ads or tracking.</p><p>If you email us to reserve merch, join the fan list or request a booking, we use your message only for that. Ask us to delete it at any time: {e(S["email_general"])}.</p>
<p>Links to stores, streaming services and news outlets open their sites, which have their own privacy policies. Book checkout is handled by Stripe, so your card details never reach us.</p></div></div></section>'''


def p_404():
    return '<section class="band top"><div class="in"><h1>That page has left the party</h1><p class="intro">Try the new single instead.</p><div class="btns"><a class="btn" href="/make-the-night-move.html">Hear it</a><a class="btn line" href="/">Home</a></div></div></section>'


PAGES = {
    "index": ("DJ Matari | Official Site: Music, Merch and News", DESC, p_home),
    "music": ("Music by DJ Matari: “Make the Night Move” and More", "Listen to every DJ Matari single: “Make the Night Move,” “It Gets Sweeter” and “Greatness.” Spotify, Apple Music, Deezer and more.", p_music),
    "shop": ("DJ Matari Merch: Tees, Hoodies, Caps and Posters", "Official DJ Matari merch. The “Make the Night Move” drop: tees, hoodie, cap, tote and poster.", p_shop),
    "newsroom": ("DJ Matari Newsroom: Music, Entertainment and Business News", "Music, entertainment and music business news from DJ Matari: original stories, plus industry headlines refreshed every hour.", p_newsroom),
    "books": ("Books by Terry Bryant (DJ Matari): The Hollywood Now Series", "Six ebooks on Hollywood, AI and money by Terry Bryant, $9.99 each.", p_books),
    "about": ("About DJ Matari | Los Angeles DJ, Songwriter and Producer", "DJ Matari is the stage name of Terry Bryant: Los Angeles DJ, songwriter, producer, publicist and author.", p_about),
    "press": ("DJ Matari Press Kit: Bio, Photos and Song Facts", "Bio, photos, song facts and media contact for DJ Matari and “Make the Night Move.”", p_press),
    "book": ("Book DJ Matari for Shows, DJ Sets and Interviews", "Book DJ Matari for live shows, DJ sets, private events, radio, TV and podcasts worldwide.", p_book),
    "links": ("DJ Matari | All Links", "Every DJ Matari link in one place: music, merch, news, bookings and books.", p_links),
    "gift": ("Your Make the Night Move Wallpapers | DJ Matari", "Free phone wallpapers for the DJ Matari list.", p_gift),
    "privacy": ("Privacy | DJ Matari", "How djmatari.com handles your information.", p_privacy),
}
for r in RELEASES:
    PAGES[r["slug"]] = ("%s by DJ Matari | Listen, Links and Song Facts" % r["title"], "%s by DJ Matari (%s, %s). %s" % (r["title"], r["genre"], r["date"][:4], r["blurb"]), lambda r=r: p_release(r))
for s in OWN:
    PAGES[s["slug"]] = (s["title"] + " | DJ Matari", s["dek"], lambda s=s: p_story(s))

ARTIST = {"@type": "Person", "@id": BASE + "#djmatari", "name": "DJ Matari", "alternateName": "Terry Bryant", "url": BASE, "image": BASE + "img/dj-matari-rose-tux.jpg",
          "jobTitle": ["DJ", "Songwriter", "Producer", "Author"], "homeLocation": {"@type": "City", "name": "Los Angeles"}, "sameAs": [u for _, u in S["social"]]}


def jsonld(slug):
    g = []
    if slug in ("index", "about", "press"):
        g = [ARTIST, {"@type": "WebSite", "@id": BASE + "#site", "name": "DJ Matari", "url": BASE}]
    for r in RELEASES:
        if slug == r["slug"]:
            d = {"@type": "MusicRecording", "name": r["title"], "byArtist": ARTIST, "datePublished": r["date"], "genre": r["genre"], "url": BASE + slug + ".html", "sameAs": [u for _, u in r["links"] if "search" not in u and "artist" not in u]}
            if r.get("isrc"):
                d["isrcCode"] = r["isrc"]
            if r is SINGLE:
                d["image"] = BASE + "img/make-the-night-move-cover.jpg"
            g = [d]
    for s in OWN:
        if slug == s["slug"]:
            g = [{"@type": "NewsArticle", "headline": s["title"], "description": s["dek"], "datePublished": s["date"] + "T12:00:00-08:00", "image": [BASE + "img/" + s["image"]],
                  "author": {"@type": "Organization", "name": "DJ Matari Newsroom", "url": BASE + "newsroom.html"}, "publisher": {"@type": "Organization", "name": "DJ Matari", "url": BASE}, "mainEntityOfPage": BASE + slug + ".html", "about": {"@id": BASE + "#djmatari"}}]
    if slug == "shop":
        g = [{"@type": "Product", "name": p["name"], "description": p["detail"], "image": BASE + "img/merch-" + p["id"] + ".jpg", "brand": {"@type": "Brand", "name": "DJ Matari"},
              "offers": {"@type": "Offer", "price": re.sub(r"[^\d.]", "", p["price"]), "priceCurrency": "USD", "url": p["buy"], "availability": "https://schema.org/InStock"}} for p in PRODUCTS if p["buy"] and p["price"]]
    if slug == "books":
        g = [{"@type": "Book", "name": b["title"], "bookFormat": "https://schema.org/EBook", "author": {"@type": "Person", "name": "Terry Bryant"}, "image": BASE + "img/book-" + b["slug"] + ".jpg",
              "offers": {"@type": "Offer", "price": "9.99", "priceCurrency": "USD", "url": b["buy"], "availability": "https://schema.org/InStock"}} for b in BOOKS]
    return '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("<", "\\u003c") if g else ""


def header():
    return ('<a class="skip" href="#main">Skip to content</a><header><a class="mark" href="index.html">DJ Matari</a><nav aria-label="Main">%s</nav><a class="btn small" href="book.html">Book a show</a></header>'
            % "".join('<a href="%s.html">%s</a>' % n for n in NAV))


def footer():
    return ('<footer><div class="in"><a class="mark" href="index.html">DJ Matari</a><nav aria-label="Footer">%s</nav><p>Bookings: <a href="%s">%s</a><br>Press and merch: <a href="%s">%s</a></p>'
            '<p class="fine">© %d DJ Matari. Represented by PR STARPOWER, Los Angeles.</p></div></footer>') % (
        "".join('<a href="%s.html">%s</a>' % n for n in NAV + [("book", "Bookings"), ("links", "All links"), ("privacy", "Privacy")]),
        mail(S["email_booking"], "Booking DJ Matari"), e(S["email_booking"]), mail(S["email_general"], "DJ Matari"), e(S["email_general"]), NOW.astimezone(PT).year)


def page(slug):
    title, desc, fn = PAGES[slug]
    url = BASE + ("" if slug == "index" else slug + ".html")
    story = next((s for s in OWN if s["slug"] == slug), None)
    img = BASE + "img/" + (story["image"] if story else "share-make-the-night-move.jpg")
    verify = "".join('<meta name="%s" content="%s">' % (n, e(S[k])) for n, k in (("google-site-verification", "google_verify"), ("msvalidate.01", "bing_verify")) if S[k])
    robots = '<meta name="robots" content="noindex">' if slug in ("links", "gift") else '<meta name="robots" content="index,follow,max-image-preview:large">'
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}{verify}
<link rel="canonical" href="{url}"><link rel="alternate" type="application/rss+xml" title="DJ Matari Newsroom" href="{BASE}feed.xml"><link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<meta property="og:type" content="{"article" if story else "website"}"><meta property="og:site_name" content="DJ Matari"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="assets/site.css">{jsonld(slug)}</head><body>{header()}<main id="main">{fn()}</main>{footer()}<script src="assets/site.js"></script></body></html>
'''


def write(path, text):
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        open(path, "w", encoding="utf-8").write(text)


def build():
    for slug in PAGES:
        write("docs/%s.html" % slug, page(slug))
    nf = page("privacy").replace(p_privacy(), p_404()).replace("index,follow,max-image-preview:large", "noindex").replace("<title>Privacy | DJ Matari", "<title>Page not found | DJ Matari")
    nf = re.sub(r'<link rel="canonical"[^>]*>', "", nf)
    write("docs/404.html", re.sub(r'(href|src)="(?=assets/|[a-z-]+\.html)', r'\1="/', nf))
    write("docs/CNAME", S["domain"] + "\n")
    write("docs/.nojekyll", "")
    write("docs/%s.txt" % S["indexnow_key"], S["indexnow_key"])
    if S.get("google_file"):  # Terry's Search Console account, same file as the other sites
        write("docs/" + S["google_file"], "google-site-verification: " + S["google_file"])
    write("docs/robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\nSitemap: %snews-sitemap.xml\n" % (BASE, BASE))
    write("docs/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % "".join(
        "<url><loc>%s%s</loc></url>" % (BASE, "" if s == "index" else s + ".html") for s in PAGES if s not in ("links", "gift")))
    fresh = [s for s in OWN if NOW - datetime.strptime(s["date"], "%Y-%m-%d").replace(tzinfo=PT) < timedelta(days=2)]
    write("docs/news-sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">%s</urlset>\n' % "".join(
        "<url><loc>%s%s.html</loc><news:news><news:publication><news:name>DJ Matari Newsroom</news:name><news:language>en</news:language></news:publication><news:publication_date>%s</news:publication_date><news:title>%s</news:title></news:news></url>" % (
            BASE, s["slug"], s["date"], xesc(s["title"])) for s in fresh))
    items = "".join('<item><title>%s</title><link>%s%s.html</link><guid>%s%s.html</guid><pubDate>%s</pubDate><description>%s</description><media:content url="%simg/%s" medium="image"/></item>' % (
        xesc(s["title"]), BASE, s["slug"], BASE, s["slug"], format_datetime(datetime.strptime(s["date"], "%Y-%m-%d").replace(hour=12, tzinfo=PT)), xesc(s["dek"]), BASE, s["image"]) for s in OWN if s.get("social", True))
    write("docs/feed.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>DJ Matari Newsroom</title><link>%s</link><atom:link rel="self" href="%sfeed.xml"/><atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/><description>%s</description>%s</channel></rss>\n' % (BASE, BASE, xesc(DESC), items))
    # Google and Meta shopping catalogs read this file. It lists an item only once it has a price and a buy link.
    live = [p for p in PRODUCTS if p["buy"] and p["price"]]
    write("docs/products.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>DJ Matari Shop</title><link>%sshop.html</link><description>Official DJ Matari merch</description>%s</channel></rss>\n' % (BASE, "".join(
        "<item><g:id>%s</g:id><g:title>DJ Matari %s</g:title><g:description>%s</g:description><g:link>%s</g:link><g:image_link>%simg/merch-%s.jpg</g:image_link><g:availability>in_stock</g:availability><g:price>%s USD</g:price><g:brand>DJ Matari</g:brand><g:condition>new</g:condition></item>" % (
            p["id"], xesc(p["name"]), xesc(p["detail"]), xesc(p["buy"]), BASE, p["id"], re.sub(r"[^\d.]", "", p["price"])) for p in live)))
    print("built %d pages, %d headlines, %d live products" % (len(PAGES), len(WIRE), len(live)))


def preview(out):
    """Every page in one document, so links work inside a private preview."""
    os.makedirs(out, exist_ok=True)
    shutil.copytree("docs/img", out + "/img", dirs_exist_ok=True)
    shutil.copytree("docs/assets", out + "/assets", dirs_exist_ok=True)
    body = header() + '<div id="main">' + "".join('<main class="view" id="v-%s"%s>%s</main>' % (s, "" if s == "index" else " hidden", PAGES[s][2]()) for s in PAGES) + "</div>" + footer()
    body = re.sub(r'href="/?([a-z0-9-]+)\.html"', lambda m: 'href="#%s"' % ("home" if m[1] == "index" else m[1]), body)
    js = '''<script>{const show=()=>{const h=location.hash.slice(1)||"home";const id="v-"+(h==="home"?"index":h);const v=document.getElementById(id);if(!v)return;document.querySelectorAll(".view").forEach(x=>x.hidden=x!==v);scrollTo(0,0)};addEventListener("hashchange",show);show()}</script>'''
    write(out + "/index.html", '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DJ Matari website preview</title><meta name="claude:search" content="Private preview of the official DJ Matari website, an artist site with a music catalog, merch shop, newsroom with music headlines, ebooks, press kit and booking form. Visitors can move between all the pages. Dark night-city look with neon cover art, oxblood red and ivory shop sections.">'
          '<link rel="stylesheet" href="assets/site.css"></head><body>' + body + '<script src="assets/site.js"></script>' + js + "</body></html>")
    print("preview in", out)


if __name__ == "__main__":
    build()
    if "--preview" in sys.argv:
        preview(sys.argv[sys.argv.index("--preview") + 1])
