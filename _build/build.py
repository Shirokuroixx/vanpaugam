import re, os, sys, hashlib, html, shutil, json, random, math
import xml.etree.ElementTree as ET
from urllib.parse import unquote

SRC, OUT, CSS = sys.argv[1], sys.argv[2], sys.argv[3]
ASSET_V=hashlib.md5(open(CSS,"rb").read()+open(os.path.join(os.path.dirname(CSS),"fox.js"),"rb").read()+open(os.path.join(os.path.dirname(CSS),"retro.css"),"rb").read()+open(os.path.join(os.path.dirname(CSS),"retro.js"),"rb").read()).hexdigest()[:8]
SITE = "https://vanpaugam.com"
NS = {"content":"http://purl.org/rss/1.0/modules/content/","excerpt":"http://wordpress.org/export/1.2/excerpt/",
      "wp":"http://wordpress.org/export/1.2/","dc":"http://purl.org/dc/elements/1.1/"}
IG="https://www.instagram.com/vanpaugam/"; FB="https://www.facebook.com/vanpaugam"
SP="https://open.spotify.com/user/925qp40lrceautk2wzvnkdmwq"
HERO="/img/e0b5460d12093f.jpg"

for p in os.listdir(OUT):
    if p not in ("img",".git",".netlify","_build","netlify","netlify.toml"): shutil.rmtree(os.path.join(OUT,p),ignore_errors=True) if os.path.isdir(os.path.join(OUT,p)) else os.remove(os.path.join(OUT,p))

images={}
import json as _json
_RP=os.path.join(os.path.dirname(os.path.abspath(__file__)),"img-renames.json")
RENAMES=_json.load(open(_RP)) if os.path.exists(_RP) else {}
_REN_RE=re.compile("|".join(re.escape(k) for k in sorted(RENAMES,key=len,reverse=True))) if RENAMES else None
def ren_img(t): return _REN_RE.sub(lambda m:RENAMES[m.group(0)],t) if _REN_RE else t
_IH={}
def _ih(p):
    if p not in _IH:
        try: _IH[p]=hashlib.md5(open(os.path.join(OUT,ren_img(p).lstrip("/")),"rb").read()).hexdigest()
        except OSError: _IH[p]=p
    return _IH[p]
# WordPress often uploaded the featured image twice under different names, so compare file contents
def img_in(img,body): return img in body or any(_ih(s)==_ih(img) for s in re.findall(r'src="(/img/[^"]+)"',body))
def local_img(url):
    url=url.replace("http://","https://").split("?")[0]
    if url not in images:
        ext=os.path.splitext(unquote(url.rsplit("/",1)[-1]))[1].lower()
        if ext not in (".jpg",".jpeg",".png",".gif",".webp",".jfif",".svg"): ext=".jpg"
        images[url]="/img/"+hashlib.sha1(url.encode()).hexdigest()[:14]+ext
    return images[url]
ATTR_D=re.compile(r'\s(?:data-[a-z0-9-]+|class|id|style|aria-hidden)\s*=\s*"[^"]*"',re.S)
ATTR_S=re.compile(r"\s(?:data-[a-z0-9-]+|class|id|style|aria-hidden)\s*=\s*'[^']*'",re.S)
IMG_RE=re.compile(r'https?://images\.squarespace-cdn\.com/[^"\'\s)>]+')

def clean(body):
    body=re.sub(r"<style.*?</style>","",body,flags=re.S)
    def cap(m):
        inner=m.group(1).strip(); txt=re.sub(r"<[^>]+>","",inner).strip()
        return f"<figure>{re.sub(r'\\s*[^<>]*$','',inner)}<figcaption>{html.escape(txt)}</figcaption></figure>"
    body=re.sub(r"\[caption[^\]]*\](.*?)\[/caption\]",cap,body,flags=re.S)
    def embedly(m):
        src=html.unescape(m.group(1))
        y=re.search(r"youtube\.com%2Fembed%2F([A-Za-z0-9_-]{6,})",src) or re.search(r"youtube\.com/embed/([A-Za-z0-9_-]{6,})",src)
        return f'<div class="video"><iframe src="https://www.youtube.com/embed/{y.group(1)}" loading="lazy" allowfullscreen title="Video"></iframe></div>' if y else m.group(0)
    body=re.sub(r'<iframe[^>]*src="([^"]*embedly[^"]*)"[^>]*></iframe>',embedly,body)
    body=re.sub(r'(<iframe[^>]*src=")//',r'\1https://',body)
    body=ATTR_D.sub('',body)
    body=ATTR_S.sub('',body)
    body=re.sub(r"\s(?:data-[a-z0-9-]+)(?=[\s>])","",body)
    # wrap bare video iframes so they get a 16:9 frame
    body=re.sub(r'(?<!<div class="video">)(<iframe[^>]*(?:youtube|vimeo|player)[^>]*></iframe>)',
                r'<div class="video">\1</div>',body)
    body=re.sub(r'<div class="video"><div class="video">(.*?)</div></div>',r'<div class="video">\1</div>',body,flags=re.S)
    # drop wrappers left empty by Squarespace layout markup
    for _ in range(8):
        body=re.sub(r"<(div|section|article|span|p)(?:\s[^>]*)?>\s*</\1>","",body)
    body=re.sub(r'<a href="https://vanpaugam.com/blog\?format=rss"[^>]*>Blog RSS</a>',"",body)
    body=re.sub(r"https?://(www\.)?vanpaugam(\.squarespace)?\.com/","/",body)
    body=re.sub(r"<(div|section|article)>\s*</\1>","",body)
    body=re.sub(r"<(/?)h1(\s|>)",r"<\1h2\2",body)
    body=re.sub(r"<h3[^>]*>\s*AUTHOR\s*</h3>.*$","",body,flags=re.S|re.I)
    return IMG_RE.sub(lambda m: local_img(m.group(0)),body)

TW_URL="https://www.twitch.tv/van_paugam"  # Twitch launch party
TW_WHEN="11 Nov 2026 · 6 PM CST"
KS_URL="https://www.kickstarter.com/projects/somehow-citypop-book/somehow-city-pop-japanese-records-1975-1990"
KS_END="2026-12-25T23:59:59-06:00"  # campaign end, ISO 8601 with offset, e.g. "2026-12-11T18:00:00-06:00"; empty hides countdowns
def ks(src):
    """Kickstarter link tagged per placement: ref= shows in Kickstarter's referrer stats, utm_* in analytics."""
    return f"{KS_URL}?ref=vp_{src}&amp;utm_source=vanpaugam.com&amp;utm_medium=website&amp;utm_campaign=book&amp;utm_content={src}"
NAV=[("/about-van-paugam","About"),("/somehow-city-pop-book","The Book"),("/blog","Writing"),("/blog/2020/10/19/the-top-10-city-pop-albums","Top 10"),
     ("/podcast","Podcast"),("/mixes","Mixes"),("/new-music","New Music"),("/buy-vinyl","Buy Vinyl"),("/latest-news","News"),("/contact","Contact")]

BK_FONTS='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">'
NAV_X={"Top 10","New Music","News"}
NAV_JP={"Mixes":"ミックス","About":"略歴","The Book":"書籍","Writing":"記事","Top 10":"名盤","Podcast":"番組","New Music":"新曲","Buy Vinyl":"レコード","News":"情報","Contact":"連絡"}

with open(os.path.join(os.path.dirname(__file__),"social.html"),encoding="utf-8") as social_file:
    SOCIAL_HTML=social_file.read().strip()

def head(path,title,desc,img,date):
    canon=SITE+path
    ld=""
    if date:
        ld=('<script type="application/ld+json">{"@context":"https://schema.org","@type":"BlogPosting","headline":'
            +json.dumps(title)+f',"datePublished":"{date}","author":{{"@type":"Person","name":"Van Paugam"}},"mainEntityOfPage":"{canon}"'
            +(f',"image":"{SITE}{img}"' if img else "")+'}</script>')
    nav="".join(f'<a href="{u}" data-jp="{NAV_JP.get(n,"")}"{" class=\"nav-x\"" if n in NAV_X else ""}{" aria-current=\"page\"" if path==u or (u!="/" and path.startswith(u+"/")) else ""}>{n}</a>' for u,n in NAV)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — Van Paugam</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:site_name" content="Van Paugam"><meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:type" content="{'article' if date else 'website'}">{f'<meta property="og:image" content="{SITE}{img}">' if img else ''}
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Zen+Old+Mincho:wght@400;700&family=DotGothic16&family=Press+Start+2P&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css?v={ASSET_V}"><link rel="stylesheet" href="/retro.css?v={ASSET_V}"><script src="/img/kitsune-cursor.js" defer></script>{ld}
<meta name="theme-color" content="#E9EAE6"><meta name="color-scheme" content="light dark">
<script>try{{var r=document.documentElement,t=localStorage.getItem("vp-theme");if(t)r.dataset.theme=t;if(t?t==="dark":matchMedia("(prefers-color-scheme: dark)").matches)r.classList.add("vp-dark")}}catch(e){{}}</script>
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="wrap"><a class="mark" href="/">VAN PAUGAM</a><a class="nav-ks" href="{ks("nav")}" target="_blank" rel="noopener"><span class="nav-ks-dot" aria-hidden="true"></span><span class="nav-ks-t">Back the book</span></a><button class="nav-btn" type="button" aria-expanded="false" aria-controls="site-nav"><span class="nav-ico" aria-hidden="true"><i></i><i></i><i></i></span><span class="nav-lbl">Menu</span></button><nav class="site-nav" id="site-nav">{nav}{SOCIAL_HTML}<button class="theme" type="button" id="theme" aria-label="Switch between light and dark">Dark</button></nav></div></header>
<main id="main">"""

FOOT=f"""</main>
<footer class="site-foot"><div class="wrap"><!--bkp--><div class="bk-promo">
<span class="bkp-art"><img src="/img/book/promo.webp" alt="" width="400" height="279" loading="lazy"><span class="bkp-obi">初版 · 1ST ED.</span></span>
<span class="bkp-copy"><span class="bkp-kick">● Last 8 copies · Until 25 Dec · Limited Edition $150</span><a class="bkp-title bkp-link" href="/somehow-city-pop-book">Somehow, City Pop</a>
<span class="bkp-rot"><span>A City Pop reference guide with photographs</span><span>102 records, 1975–1990</span><span>Only 150 numbered copies</span></span></span>
<a class="bkp-cta" href="{ks("footer")}" target="_blank" rel="noopener">Back it on Kickstarter <span aria-hidden="true">↗</span></a></div>
<!--/bkp--><div class="foot-top"><div class="foot-brand"><h4>VAN PAUGAM <span class="fjp">ヴァン</span></h4><p>Japanese music, writing, and DJ sets from Chicago.</p></div>
<div class="foot-sub"><h4>The mailing list <span class="fjp">メール</span></h4>
<p>New writing, dates, and repress alerts. A few times a year.</p>
<form class="form signup" name="newsletter" method="POST" data-netlify="true" netlify-honeypot="company" action="/subscribed">
<input type="hidden" name="form-name" value="newsletter">
<p class="hp"><label>Leave this empty <input name="company" tabindex="-1"></label></p>
<div class="sub-row"><label class="vh" for="foot-email">Email address</label>
<input id="foot-email" type="email" name="email" required autocomplete="email" placeholder="you@example.com">
<button class="btn" type="submit">Join</button></div></form></div></div>
<div class="foot-grid"><div><h4>Read <span class="fjp">読む</span></h4><ul><li><a href="/blog">Writing</a></li><li><a href="/what-is-city-pop">What is City Pop?</a></li><li><a href="/blog/2020/10/19/the-top-10-city-pop-albums">Top 10 albums</a></li><li><a href="/somehow-city-pop-book">The book</a></li><li><a href="/latest-news">News</a></li></ul></div>
<div><h4>Listen <span class="fjp">聴く</span></h4><ul><li><a href="/podcast">Mayonaka Hour</a></li><li><a href="/mixes">DJ mixes</a></li><li><a href="/buy-vinyl">Buy vinyl</a></li><li><a href="/new-music">New music</a></li><li><a href="{SP}" rel="noopener">Spotify</a></li></ul></div>
<div><h4>Contact <span class="fjp">連絡</span></h4><ul><li><a href="/contact">Booking &amp; press</a></li><li><a href="/media-kit/">Interactive media kit</a></li><li><a href="/media-kit/van-paugam-media-kit.pdf" download>Media kit PDF</a></li><li><a href="mailto:info@vanpaugam.com">info@vanpaugam.com</a></li><li><a href="{IG}" rel="me noopener">Instagram</a></li><li><a href="{FB}" rel="me noopener">Facebook</a></li></ul></div>
</div>
<p class="colophon">© Van Paugam {2026}. Chicago.</p></div></footer>
<script src="/fox.js?v={ASSET_V}" defer></script><script src="/retro.js?v={ASSET_V}" defer></script>
<script>(function(){{var h=document.querySelector(".nav-btn");if(!h)return;var r=document.documentElement;function set(o){{r.classList.toggle("nav-open",o);h.setAttribute("aria-expanded",o)}}
h.addEventListener("click",function(){{set(!r.classList.contains("nav-open"))}});document.addEventListener("keydown",function(e){{if(e.key==="Escape")set(false)}});document.addEventListener("click",function(e){{if(r.classList.contains("nav-open")&&!e.target.closest(".site-nav,.nav-btn"))set(false)}});
document.querySelectorAll(".site-nav a").forEach(function(a){{a.addEventListener("click",function(){{set(false)}})}});}})();</script>
<script>(function(){{var r=document.documentElement,b=document.getElementById("theme");if(!b)return;
function dark(){{return r.dataset.theme?r.dataset.theme==="dark":matchMedia("(prefers-color-scheme: dark)").matches}}
function label(){{b.innerHTML='<i class="pw-led"></i><span class="pw-sw"></span><span>'+(dark()?"Light":"Dark")+'</span>'}}
label();b.addEventListener("click",function(){{r.dataset.theme=dark()?"light":"dark";
try{{localStorage.setItem("vp-theme",r.dataset.theme)}}catch(e){{}}label()}});}})();</script>
</body></html>"""

def lazy_media(b):
    """iframes lazy-load; images decode async; images after the first two lazy-load."""
    b=re.sub(r'<iframe(?![^>]*\bloading=)',r'<iframe loading="lazy"',b)
    n=[0]
    def _img(m):
        t=m.group(0); n[0]+=1
        if "decoding=" not in t: t=t.replace("<img","<img decoding=\"async\"",1)
        if n[0]>2 and "loading=" not in t and "fetchpriority" not in t: t=t.replace("<img","<img loading=\"lazy\"",1)
        return t
    return re.sub(r'<img\b[^>]*>',_img,b)
WRITTEN={}
def write(path,body,title,desc,img=None,date=None):
    d=os.path.join(OUT,path.strip("/")); os.makedirs(d,exist_ok=True)
    foot=re.sub(r"<!--bkp-->.*?<!--/bkp-->","",FOOT,flags=re.S) if path=="/somehow-city-pop-book" else FOOT
    open(os.path.join(d,"index.html"),"w",encoding="utf-8").write(ren_img(head(path,title,desc,img,date)+lazy_media(body)+foot))
    WRITTEN[path]=body

def plain(s,n=165):
    s=re.sub(r"<figcaption.*?</figcaption>"," ",s or "",flags=re.S)
    s=re.sub(r"\[/?caption[^\]]*\]"," ",s)
    t=re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s))).strip()
    return (t[:n].rsplit(" ",1)[0]+"…") if len(t)>n else t

# ---------- "buy her records" blocks on artist articles ----------
EBAY_CAMPID_A="5339222122"; AMAZON_TAG_A="citypop-20"
CDJ_A="https://www.cdjapan.co.jp/aff/click.cgi/e86NDzbdSLQ/7023/A403672/"
TATSURO=[("Circus Town",None),("Spacy",None),("Go Ahead!",None),("Moonglow",None),
 ("Ride on Time",None),("For You",None),("Melodies",None),("Big Wave",None),
 ("Pocket Music",None),("Artisan",None),("Songs (Sugar Babe)",None)]
ANRI=[("Apricot Jam",None),("Feelin'",None),("Heaven Beach",None),("Timely!!",None),
 ("Bi・Ki・Ni",None),("Coool",None),("Mystique",None),("Wave",None),("Circuit of Rainbow",None)]
RECORDS={
 "/blog/how-tatsuro-yamashita-became-the-kind-of-city-pop": ("Tatsuro Yamashita","山下達郎",TATSURO),
 "/blog/copyright-on-time-tatsuro-yamashitas-war-on-overseas-audiences": ("Tatsuro Yamashita","山下達郎",TATSURO),
 "/blog/tatsuro-yamashita-vinyl-repress-pre-order": ("Tatsuro Yamashita","山下達郎",TATSURO),
 "/blog/anri-vinyl-reissue-repress-rerelease-2023": ("Anri","杏里",ANRI),
 "/blog/who-is-miki-matsubara": ("Miki Matsubara", "松原みき", [
   ("Mayonaka no Door / Stay With Me","真夜中のドア"),
   ("Pocket Park",None),("Who Are You?",None),("Cupid",None),("Myself",None),
   ("Aya","彩"),("Revue",None),("Blue Eyes",None),("Cool Cut",None),
   ("Lady Bounce",None),("Wink",None)]),
}
def shop_links(artist,title):
    from urllib.parse import quote
    q=f"{artist} {title}"
    return [("eBay",f"https://www.ebay.com/sch/i.html?_nkw={quote(q+' vinyl')}&mkcid=1&mkrid=711-53200-19255-0&campid={EBAY_CAMPID_A}&toolid=10001&customid=vanpaugam"),
            ("Amazon",f"https://www.amazon.com/s?k={quote(q+' vinyl')}&tag={AMAZON_TAG_A}"),
            ("CDJapan",CDJ_A+quote(f"searches?q={q}",safe=""))]

LEGACY=re.compile(r"<p[^>]*>(?P<in>(?:(?!</p>).)*?)</p>",re.S)
def _links(frag): return re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',frag,re.S)
def strip_legacy(seg):
    found={}
    def repl(m):
        inner=m.group("in"); t=_txt(inner); ls=_links(inner)
        if len(t)<=56 and re.match(r"(?i)^(buy|order|pre-?order|get|available|listen|stream|hmv|tower|cdjapan|\d{4}\s+remaster|remaster)", t):
            for u,_x in ls:
                if "discogs.com" in u.lower(): found.setdefault("Discogs",u)
                else: found.setdefault("Listen",u)
            return ""
        if len(ls)==1 and len(t)<=56 and (":" in t or len(t.split())<=4):
            u=ls[0][0].lower()
            if "discogs.com" in u: found.setdefault("Discogs",ls[0][0])
            elif any(k in u for k in ("lnk.to","spotify","apple","youtube","jvcmusic","tower","linkco")):
                found.setdefault("Listen",ls[0][0])
            return ""
        return m.group(0)
    return LEGACY.sub(repl,seg),found

def buy_row(artist,title,extra):
    parts=[f'<a href="{h}" target="_blank" rel="sponsored noopener">{n}</a>' for n,h in shop_links(artist,title)]
    return f'<p class="buy-row"><span class="fc">Find a copy</span>{"".join(parts)}</p>'

def link_first_img(seg,href):
    def one(m):
        if "<a" in seg[:m.start()][-120:]: return m.group(0)
        return f'<a href="{href}" target="_blank" rel="sponsored noopener">{m.group(0)}</a>'
    return re.sub(r"<img[^>]*>",one,seg,count=1)

def inline_buy(body):
    anchors=[]
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>",body,re.S):
        t=_txt(m.group(1))
        if not t or len(t)>95 or ":" in t: continue
        pm=PAIR.match(t)
        if pm and ok_pair(pm.group(1).strip(),pm.group(2).strip()): anchors.append((m.end(),pm.group(1).strip(),pm.group(2).strip()))
    if len(anchors)<3:
        anchors=[]
        for m in re.finditer(r"<p[^>]*>(.*?)</p>",body,re.S):
            t=_txt(m.group(1))
            if not t or len(t)>72 or ":" in t or t.endswith("."): continue
            pm=PAIR.match(t)
            if pm and ok_pair(pm.group(1).strip(),pm.group(2).strip()): anchors.append((m.end(),pm.group(1).strip(),pm.group(2).strip()))
    if len(anchors)<3: return body,False
    for i in range(len(anchors)-1,-1,-1):
        start,a,ti=anchors[i]
        end=anchors[i+1][0]-0 if i+1<len(anchors) else len(body)
        if i+1<len(anchors):
            nxt=anchors[i+1][0]
            end=body.rfind("<h2",start,nxt)
            if end==-1: end=body.rfind("<p",start,nxt)
            if end==-1 or end<=start: end=nxt
        seg=body[start:end]
        seg,extra=strip_legacy(seg)
        eb=shop_links(a,ti)[0][1]
        seg=link_first_img(seg,eb)
        body=body[:start]+seg+buy_row(a,ti,extra)+body[end:]
    return body,True


def ckey(x): return re.sub(r"[^a-z0-9]","",re.sub(r"\[[^\]]*\]|\([^)]*\)","",x).lower())
COVERS={ckey("Miki Matsubara"+title):f"/img/miki-matsubara-{filename}.jpg" for title,filename in [
    ("Mayonaka no Door / Stay With Me","stay-with-me"),
    ("Pocket Park","pocketpark"),("Who Are You?","whoareyou"),
    ("Cupid","cupid"),("Myself","myself"),("Aya","aya"),
    ("Revue","revue"),("Blue Eyes","blueeyes"),("Cool Cut","coolcut"),
    ("Lady Bounce","ladybounce"),("Wink","wink")
]}
def find_cover(artist,title):
    for k in (ckey(artist+title), ckey(title)):
        if k and k in COVERS: return COVERS[k]
    return None

DEADTEXT=re.compile(r"(?i)^(pre-?order|order now|price as of|rank(ed)? (on|#)|available (now|for)|out now|release date|never reissued|anri.s \d+(st|nd|rd|th) studio album)")
def artist_post(body, artist, jp, recs):
    used=[]
    # strip dead preorder / price lines
    def dead(m):
        t=_txt(m.group(1))
        return "" if (len(t)<=90 and DEADTEXT.match(t)) else m.group(0)
    body=re.sub(r"<h[2-4][^>]*>(.*?)</h[2-4]>",dead,body,flags=re.S)
    body=re.sub(r"<p[^>]*>(.*?)</p>",dead,body,flags=re.S)
    # anchor on headings naming a known album
    marks=[]
    for m in re.finditer(r"<h[2-4][^>]*>(.*?)</h[2-4]>",body,re.S):
        t=ckey(_txt(m.group(1)))
        if not t: continue
        for title,alt in recs:
            if ckey(title) and ckey(title) in t:
                marks.append((m.end(),title)); break
    seen=set(); marks=[x for x in marks if not (x[1] in seen or seen.add(x[1]))]
    for i in range(len(marks)-1,-1,-1):
        start,title=marks[i]
        end=marks[i+1][0] if i+1<len(marks) else len(body)
        if i+1<len(marks):
            e=body.rfind("<h2",start,end)
            if e>start: end=e
        seg=body[start:end]
        seg,extra=strip_legacy(seg)
        eb=shop_links(artist,title)[0][1]
        # retag any of his old product links on the cover image
        seg=re.sub(r'<a href="[^"]*(?:cdjapan|hmv|amazon|ebay)[^"]*"[^>]*>(\s*<img[^>]*>)\s*</a>',
                   lambda m: f'<a href="{eb}" target="_blank" rel="sponsored noopener">{m.group(1)}</a>', seg, flags=re.S)
        seg=link_first_img(seg,eb)
        im=re.search(r'<img[^>]+src="([^"]+)"',seg)
        if im: COVERS.setdefault(ckey(artist+title),im.group(1))
        body=body[:start]+seg+buy_row(artist,title,extra)+body[end:]
        used.append(title)
    return body, used

def discography_block(artist, jp, recs, skip):
    rest=[(t,a) for t,a in recs if t not in skip]
    if not rest: return ""
    cards=""
    for title,alt in rest:
        cov=find_cover(artist,title)
        art=(f'<img src="{cov}" alt="{html.escape(artist+" — "+title+" cover artwork",quote=True)}" loading="lazy">' if cov
             else f'<div class="sleeve-ph"><span>{html.escape(title)}</span></div>')
        eb=shop_links(artist,title)[0][1]
        shops="".join(f'<a href="{h}" target="_blank" rel="sponsored noopener">{n}</a>' for n,h in shop_links(artist,title))
        cards+=(f'<li><a class="disc-art" href="{eb}" target="_blank" rel="sponsored noopener">{art}</a>'
                f'<h4>{html.escape(title)}{f" <span class=\'meta\'>{alt}</span>" if alt else ""}</h4>'
                f'<p class="shops">{shops}</p></li>')
    credit=('<p class="note">Cover artwork: <a href="https://miki-matsubara-45th.ponycanyon.co.jp/" target="_blank" rel="noopener">Pony Canyon</a>; '
            '<a href="https://www.jvcmusic.co.jp/flyingdog/-/Discography/A000440/VEATP-37913.html" target="_blank" rel="noopener">Victor / FlyingDog (Wink)</a>.</p>'
            if artist=="Miki Matsubara" else "")
    return (f'<div class="records"><h2 style="margin:0">The rest of the {html.escape(artist)} catalogue '
            f'<span class="jp">{jp}</span></h2><ul class="disc-grid">{cards}</ul>'
            f'{credit}'
            f'<p class="note">Each cover opens a search on that store, so you see what is in stock today. '
            f'These are affiliate links: buying through them may earn me a small commission at no extra cost to you. '
            f'As an Amazon Associate I earn from qualifying purchases.</p></div>')

TOP10="/blog/2020/10/19/the-top-10-city-pop-albums"
TT_JP="一二三四五六七八九十"
def top10_layout(body):
    body=re.sub(r'<div class="video">.*?</iframe></div>','',body,flags=re.S)
    rank=re.compile(r"<h2[^>]*>\s*#?\s*(\d+)\s*\.?\s*</h2>")
    ranks=list(rank.finditer(body))
    if len(ranks)<8: return body,False
    intro=body[:ranks[0].start()]
    intro=re.sub(r"<h2[^>]*>\s*The Top 10[^<]*</h2>","",intro)
    intro=re.sub(r"</?div>","",intro)
    out=[f'<div class="tt-intro">{intro}</div>' if _txt(intro) or "<iframe" in intro else ""]; outro=""
    for i,r in enumerate(ranks):
        end=ranks[i+1].start() if i+1<len(ranks) else len(body)
        seg=body[r.end():end]
        seg=re.sub(r'<p class="buy-row">.*?</p>',"",seg,flags=re.S)
        seg=re.sub(r"</?div>","",seg)
        hm=re.search(r"<h2[^>]*>(.*?)</h2>",seg,re.S)
        if not hm: continue
        t=_txt(hm.group(1)); pm=PAIR.match(t)
        if not pm: continue
        a,ti=pm.group(1).strip(),pm.group(2).strip(); yr=pm.group(3) or ""
        if not yr:
            ym=re.search(r"\((\d{4})\)",t); yr=ym.group(1) if ym else ""
        rest=seg[hm.end():]
        im=re.search(r"<img[^>]*>",rest)
        img=im.group(0) if im else ""
        paras=re.findall(r"<p[^>]*>.*?</p>",rest,re.S)
        txt=paras[0] if paras else ""
        outro+="".join(p for p in paras[1:] if not re.match(r"<p[^>]*>\s*(Buy it on|Pre-?order|Listen)",p) and not (len(_txt(p))<70 and ":" in _txt(p) and "<a " in p))
        eb=shop_links(a,ti)[0][1]
        fig=(f'<a class="al-cover" href="{eb}" target="_blank" rel="sponsored noopener">{img}</a>' if img else "")
        _n=int(r.group(1))
        out.append(f'<section class="album" id="no-{_n}"><header class="al-head"><span class="rank" data-jp="{TT_JP[_n-1] if 0<_n<=10 else ""}">{_n:02d}</span>'
                   f'<h2><span class="al-artist">{html.escape(a)}</span><span class="al-title">{html.escape(ti)}</span>'
                   f'<span class="al-year">{yr}</span></h2></header>'
                   f'<div class="al-main">{fig}<div class="al-text">{txt}</div></div>{buy_row(a,ti,None)}</section>')
    out.append(f'<div class="al-outro">{outro}</div>')
    return "".join(out),True

LISTPOST="/blog/city-pop-top-albums-list"
LISTPOSTS=(LISTPOST,"/blog/2020/10/20/city-pop-summer")
def list_layout(body):
    body=re.sub(r'<div class="video">.*?</iframe></div>','',body,flags=re.S)
    body=re.sub(r'<p class="buy-row">.*?</p>',"",body,flags=re.S)
    heads=[]
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>",body,re.S):
        t=_txt(m.group(1)); pm=PAIR.match(t) if t else None
        if pm and ok_pair(pm.group(1).strip(),pm.group(2).strip()): heads.append((m,pm))
    if len(heads)<8:
        heads=[]
        for m in re.finditer(r"<p[^>]*>(.*?)</p>",body,re.S):
            t=_txt(m.group(1))
            if not t or len(t)>72 or ":" in t or t.endswith("."): continue
            pm=PAIR.match(t)
            if pm and ok_pair(pm.group(1).strip(),pm.group(2).strip()): heads.append((m,pm))
    if len(heads)<8: return body,False
    intro=re.sub(r"<h2[^>]*>\s*(City Pop Songs[^<]*)?</h2>","",body[:heads[0][0].start()])
    intro=re.sub(r"</?div>","",intro)
    out=[f'<div class="tt-intro">{intro}</div>' if _txt(intro) or "<iframe" in intro else ""]; outro=""
    for i,(m,pm) in enumerate(heads):
        end=heads[i+1][0].start() if i+1<len(heads) else len(body)
        rest=re.sub(r"</?div>","",body[m.end():end])
        a,ti=pm.group(1).strip(),pm.group(2).strip(); yr=pm.group(3) or ""
        if not yr:
            ym=re.search(r"\((\d{4})\)",_txt(m.group(1))); yr=ym.group(1) if ym else ""
        im=re.search(r"<img[^>]*>",rest); img=im.group(0) if im else ""
        paras=re.findall(r"<p[^>]*>.*?</p>",rest,re.S)
        txt=paras[0] if paras else ""
        outro+="".join(p for p in paras[1:] if not re.match(r"<p[^>]*>\s*(Buy it on|Pre-?order|Listen)",p) and not (len(_txt(p))<70 and ":" in _txt(p) and "<a " in p))
        eb=shop_links(a,ti)[0][1]
        if not img:
            _c=find_cover(a,ti); img=f'<img src="{_c}" alt="">' if _c else ""
        fig=(f'<a class="al-cover" href="{eb}" target="_blank" rel="sponsored noopener">{img}</a>' if img else "")
        out.append(f'<section class="album" id="no-{i+1}"><header class="al-head"><span class="rank" data-jp="{TT_JP[i] if i<10 else ""}">{i+1:02d}</span>'
                   f'<h2><span class="al-artist">{html.escape(a)}</span><span class="al-title">{html.escape(ti)}</span>'
                   f'<span class="al-year">{yr}</span></h2></header>'
                   f'<div class="al-main{"" if fig else " nocover"}">{fig}<div class="al-text">{txt}</div></div>{buy_row(a,ti,None)}</section>')
    if outro: out.append(f'<div class="al-outro">{outro}</div>')
    return "".join(out),True

TT_JS=r"""
(function(){
  var d=document,root=d.querySelector('.tt');if(!root)return;
  var rm=matchMedia('(prefers-reduced-motion: reduce)').matches;d.documentElement.classList.add('bk-js');
  var cards=Array.from(root.querySelectorAll('.album,.bk-rv,.tt-intro,.al-outro')),pill=root.querySelector('.tt-pill'),chips=root.querySelectorAll('.tt-tick a');
  if(rm||!('IntersectionObserver' in window)){cards.forEach(function(c){c.classList.add('in')})}
  else{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});cards.forEach(function(c){io.observe(c)})}
  var al=Array.from(root.querySelectorAll('.album'));if(!pill||!('IntersectionObserver' in window))return;
  var on=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;var n=e.target.id.slice(3);
    pill.querySelector('b').textContent=('0'+n).slice(-2);pill.classList.add('on');
    chips.forEach(function(c){c.classList.toggle('cur',c.getAttribute('href')==='#'+e.target.id)})})},{rootMargin:'-45% 0px -50% 0px'});
  al.forEach(function(a){on.observe(a)});
  new IntersectionObserver(function(es){if(es[0].isIntersecting)pill.classList.remove('on')}).observe(root.querySelector('.tt-head'));
})();
"""
def tt_page(link,date,title,cover,body):
    ns=re.findall(r'<section class="album" id="no-(\d+)"',body)
    tick="".join(f'<li><a href="#no-{n}">{int(n):02d}</a></li>' for n in ns)
    kind="Albums" if link==TOP10 else "Songs"
    if re.search(r'<div class="tt-intro">.*?<img',body.split('<section class="album"')[0],re.S): cover=""
    return ('<div class="wrap bk hm tt"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">'
      f'<section class="bk-rv bk-frame tt-head"><div class="tt-disc" aria-hidden="true"><span></span></div>'
      f'<p class="bk-label">Countdown <span class="jp">ランキング</span></p><h1>{html.escape(title)}</h1>'
      f'<p class="tt-meta"><span class="tt-tag">{len(ns)} {kind}</span><span>{date}</span><span class="tt-jp" aria-hidden="true">ベスト・テン</span></p>'
      f'<nav class="tt-tick" aria-label="Jump to a pick"><ol>{tick}</ol></nav>{cover}</section>'
      f'<div class="prose top10">{body}</div>{more_block(link)}'
      f'<p class="tt-back"><a href="/blog">← All writing</a></p>'
      f'<p class="tt-pill" aria-hidden="true">No.<b>--</b><span>/ {len(ns):02d}</span></p></div><script>{TT_JS}</script>')

BL_JS=r"""
(function(){
  var d=document,rm=matchMedia('(prefers-reduced-motion: reduce)').matches,root=d.querySelector('.bl');if(!root)return;
  d.documentElement.classList.add('bk-js');
  var items=Array.from(root.querySelectorAll('.bl-item')),io;
  function show(list){if(io)io.disconnect();list.forEach(function(c,i){c.classList.remove('in');c.style.setProperty('--dl',(i%4)*80+'ms')});
    if(rm||!('IntersectionObserver' in window)){list.forEach(function(c){c.classList.add('in')});return}
    io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
    list.forEach(function(c){io.observe(c)})}
  show(items);
  root.querySelectorAll('.bk-rv').forEach(function(n){n.classList.add('in')});
  var chips=Array.from(root.querySelectorAll('.bl-chip'));
  chips.forEach(function(b){b.addEventListener('click',function(){
    chips.forEach(function(x){x.setAttribute('aria-pressed',x===b)});var y=b.dataset.y,vis=[];
    items.forEach(function(c){var on=y==='all'||c.dataset.y===y;c.hidden=!on;if(on)vis.push(c)});
    root.querySelector('.bl-count').textContent=vis.length+(vis.length===1?' story':' stories');show(vis)})});
})();
"""
# ---------- artist feature posts: cream/navy frames, polaroid cover, section chips ----------
# posts that show one big featured episode instead of the generic episode box
FEATURE_EP={}
ARTIST_FEATURE={"/blog/who-is-miki-matsubara":("松原みき","1959–2004",["Stay With Me","真夜中のドア","Pocket Park"],"/podcast/city-pop-podcast-miki-matsubara"),
 "/blog/hideki-saijo":("西城秀樹","1955–2018",["The Japanese Elvis","Young Man (Y.M.C.A.)","From Tokyo"],"/podcast/city-pop-podcast-hideki-saijo",
   {"Thanks to City Pop":"A Second Life Through City Pop","Having been inspired by western music":"Western Roots, Japanese Star",
    "Saijo led a bit of a rebellious youth":"The Rebel Years","Regardless of the cold treatment":"Confidence Against the Critics",
    "Sadly, Saijo passed away":"Remembering Saijo"},"The mark of a true artist","Thank you very much")}
ARTIST_FEATURE["/973539396262"]=("西城秀樹","1955–2018",["日本のエルヴィス","ヤングマン（Y.M.C.A.）","From Tokyo"],"/podcast/city-pop-podcast-hideki-saijo",
   {"‘シティポップ’":"シティポップで迎えた第二の人生","ベンチャーズ、ストーンズ":"洋楽のルーツ、日本のスター","西城は幼少時代":"反骨の青春時代",
    "西城の父は昔気質":None,"どんなバラードも":None,"評論家からの冷遇を気に病むことなく":"批評に屈しない自信","西城のその驚異的な":None,
    "2018年5月16日":"西城秀樹を偲んで","過去の冷遇はさておき":None,"彼はこれから":None},"本物のアーティストとは","西城秀樹さん、心から")
AR_LANG={"/blog/hideki-saijo":("en","/973539396262"),"/973539396262":("ja","/blog/hideki-saijo")}
AR_JA_TITLE={"/973539396262":("西城秀樹：日本のエルヴィス・プレスリー","2020-11-07","/img/00140186f649ad.jpg","西城秀樹の生涯と音楽。シティポップの再評価とともに世界で聴かれ始めた、日本のエルヴィス・プレスリーの物語。")}
# optional extras per post: {paragraph opening: new section heading}, pull-quote opening, sign-off opening
_SMALL={"a","an","and","as","at","but","by","for","in","is","of","on","or","the","to","with"}
def _tcase(t):
    if t!=t.upper(): return t
    w=t.lower().split(" ")
    return " ".join(x.capitalize() if i==0 or x not in _SMALL else x for i,x in enumerate(w))
def jp_rejoin(body):
    # the Japanese export split every ~32-character line into its own <p>; rebuild real paragraphs
    out=[];buf=""
    def flush():
        nonlocal buf
        if buf.strip(): out.append("<p>"+buf.strip()+"</p>")
        buf=""
    for tok in re.split(r"(<p[^>]*>.*?</p>)",body,flags=re.S):
        m=re.match(r"<p[^>]*>(.*?)</p>$",tok,re.S)
        if not m:
            if tok.strip(): flush(); out.append(tok)
            continue
        t=m.group(1).replace("&amp;#39;","‘").strip()
        if not re.sub(r"<[^>]+>|&nbsp;","",t).strip(): flush(); continue
        buf+=t
        if len(re.sub(r"<[^>]+>","",t))<31: flush()
    flush(); return "".join(out)
def ar_page(link,date,title,thumb,body,disc):
    jp,years,tags,_ep,*_x=ARTIST_FEATURE[link]; secs,pull,sign=(_x+[{},None,None])[:3]
    lang,alt=AR_LANG.get(link,("en",None)); ja=lang=="ja"
    body=re.sub(r"<h1[^>]*>.*?</h1>","",body,flags=re.S)
    if ja and pull: body=body.replace(pull,"</p><p>"+pull,1)
    if ja and "<h2" in body:  # the lead photo repeats the hero polaroid
        i=body.index("<h2"); body=re.sub(r"<img[^>]*>","",body[:i],count=1)+body[i:]
    body=re.sub(r"^\s*<img[^>]*>","",body)
    for k,h in secs.items():  # h=None only breaks the paragraph; keys may sit mid-paragraph
        hh=f"<h2>{h}</h2>" if h else ""
        b2=re.sub(r"<p>(\s*"+re.escape(k)+")",hh+"<p>\\1",body,count=1)
        body=b2 if b2!=body or not h else body
        if b2==body and k in body and not re.search(r"<p>\s*"+re.escape(k),body): body=body.replace(k,"</p>"+hh+"<p>"+k,1)
    if pull: body=re.sub(r"<p>\s*("+re.escape(pull)+r".*?)</p>",r'<blockquote class="ar-pull"><p>\1</p></blockquote>',body,count=1,flags=re.S)
    if sign: body=body.replace("<p>"+sign,'<p class="ar-sign">'+sign,1)
    body=re.sub(r"(<img[^>]*>)\s*[^<]+(<figcaption>)",r"\1\2",body)
    body=re.sub(r"<h2[^>]*>(?:\s|&nbsp;|<br\s*/?>)*</h2>","",body)
    chips=[]
    def h2(m):
        t=_tcase(re.sub(r"<[^>]+>","",m.group(1)).strip()); a=re.sub(r"[^a-z0-9]+","-",t.lower()).strip("-")
        a=a or f"s{len(chips)+1}"; chips.append((a,t)); return f'<h2 id="{a}">{html.escape(t)}</h2>'
    body=re.sub(r"<h2[^>]*>(.*?)</h2>",h2,body,flags=re.S)
    body=re.sub(r"(</h2>\s*)<p>",r'\1<p class="ar-lead">',body,count=1)
    if thumb and img_in(thumb,body): body=re.sub(r'<figure[^>]*>(?:(?!</figure>).)*'+re.escape(thumb)+r'.*?</figure>',"",body,count=1,flags=re.S)
    nav="".join(f'<li><a href="#{a}"><span>{i+1:02d}</span>{html.escape(t)}</a></li>' for i,(a,t) in enumerate(chips))
    tg="".join(f'<span class="ar-tag">{html.escape(x)}</span>' for x in tags)
    pol=(f'<figure class="ar-pol"><span class="ar-disc" aria-hidden="true"></span><img src="{thumb}" alt="" loading="eager"><figcaption>{jp} · {years}</figcaption></figure>' if thumb else "")
    sw=(f'<a class="ar-lang" href="{alt}" hreflang="{"en" if ja else "ja"}" lang="{"en" if ja else "ja"}"><span aria-hidden="true">{"EN" if ja else "日"}</span>{"Read in English" if ja else "日本語で読む"} →</a>' if alt else "")
    lab='歌手名鑑 <span class="jp">Artist profile</span>' if ja else 'Artist profile <span class="jp">歌手名鑑</span>'
    fonts="&family=Zen+Kaku+Gothic+New:wght@500;700&family=Zen+Old+Mincho:wght@400;700" if ja else ""
    return (f'<div class="wrap bk hm bl ar{" ar-ja" if ja else ""}"{' lang="ja"' if ja else ""}><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono{fonts}&display=swap">'
      f'<section class="bk-rv bk-frame ar-hero"><div class="ar-hd">{sw}<p class="bk-label">{lab}</p>'
      f'<p class="ar-jp" aria-hidden="true">{jp}</p><h1>{html.escape(title)}</h1><p class="ar-meta"><span>{date}</span>{tg}</p></div>{pol}</section><!--pdfeat-->'
      +(f'<nav class="bl-item ar-nav" aria-label="{"目次" if ja else "In this story"}"><p class="bl-meta">{"目次 · Contents" if ja else "In this story · 目次"}</p><ol>{nav}</ol></nav>' if chips else "")+
      f'<article class="bl-item ar-body prose">{body}</article>'
      +(f'<section class="bl-item ar-recs">{disc}</section>' if disc else "")+
      f'<p class="ar-back"><a href="/blog">{"← 記事一覧" if ja else "← All writing"}</a></p></div><script>{BL_JS}</script>')

MORE={"/blog/2020/10/19/the-top-10-city-pop-albums":[
  ("/blog/2020/10/20/city-pop-summer","10 City Pop Songs About Summer","/img/1c88cb968d75f0.jpg"),
  ("/blog/city-pop-top-albums-list","Another Top 10 City Pop Songs List","/img/bf1d1fb833caeb.jpg")],
 "/blog/2020/10/20/city-pop-summer":[
  ("/blog/2020/10/19/the-top-10-city-pop-albums","The Top 10 City Pop Albums","/img/3964130e1f65de.jpg"),
  ("/blog/city-pop-top-albums-list","Another Top 10 City Pop Songs List","/img/bf1d1fb833caeb.jpg")],
 "/blog/city-pop-top-albums-list":[
  ("/blog/2020/10/19/the-top-10-city-pop-albums","The Top 10 City Pop Albums","/img/3964130e1f65de.jpg"),
  ("/blog/2020/10/20/city-pop-summer","10 City Pop Songs About Summer","/img/1c88cb968d75f0.jpg")]}
def more_block(link):
    if link not in MORE: return ""
    cards="".join(f'<li><a href="{l}"><img src="{im}" alt="" loading="lazy"><span>{html.escape(t)}</span></a></li>' for l,t,im in MORE[link])
    return f'<div class="more-reads"><h2>Keep reading <span class="jp">続き</span></h2><ul>{cards}</ul></div>'

AUTO={"/blog/2020/10/19/the-top-10-city-pop-albums":"Buy these albums",
      "/blog/city-pop-top-albums-list":"Buy these albums",
      "/blog/2020/10/20/city-pop-summer":"Buy these records"}
PAIR=re.compile(r"^(?:#?\s*\d+[.)]\s*)?([^-\u2013\u2014]{2,45}?)\s*[-\u2013\u2014]\s*([^-\u2013\u2014]{2,70}?)(?:\s*[\(\[](\d{4})[\)\]])?\s*$")
def _txt(x): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",x)).replace("\ufeff","")).strip()
BADSTART=re.compile(r"(?i)^(pre-?order|order|buy|get|listen|stream|price|available|click|shop|find|here|out now|new)\b")
def ok_pair(a,ti):
    return (a and ti and not BADSTART.match(a) and not BADSTART.match(ti)
            and len(a.split())<=5 and len(ti.split())<=9)

def auto_records(body):
    out=[]; seen=set()
    for frag in re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>|<p[^>]*>(.*?)</p>",body,re.S):
        t=_txt(frag[0] or frag[1])
        if not t or len(t)>95 or t.endswith(".") or t.count(",")>1 or ":" in t: continue
        m=PAIR.match(t)
        if not m: continue
        a,ti=m.group(1).strip(),m.group(2).strip()
        if not ok_pair(a,ti): continue
        k=(a.lower(),ti.lower())
        if k in seen: continue
        seen.add(k); out.append((a,ti))
    return out[:15]

def auto_block(path,body):
    if path not in AUTO: return ""
    recs=auto_records(body)
    if len(recs)<3: return ""
    rows=""
    for a,t in recs:
        shops="".join(f'<a href="{h}" target="_blank" rel="sponsored noopener">{n}</a>' for n,h in shop_links(a,t))
        rows+=(f'<li><span class="rec-t">{html.escape(t)}</span>'
               f'<span class="shops">{shops}</span></li>'
               if False else
               f'<li><span class="rec-t">{html.escape(a)} — {html.escape(t)}</span><span class="shops">{shops}</span></li>')
    return (f'<div class="records"><h2 style="margin:0">{AUTO[path]} <span class="jp">レコード</span></h2>'
            f'<ul>{rows}</ul>'
            f'<p class="note">Each title opens a search on that store, so you see what is in stock today. '
            f'These are affiliate links: buying through them may earn me a small commission at no extra cost to you. '
            f'As an Amazon Associate I earn from qualifying purchases.</p></div>')

def records_block(path):
    if path not in RECORDS: return ""
    artist,jp,recs=RECORDS[path]
    rows=""
    for title,alt in recs:
        shops="".join(f'<a href="{h}" target="_blank" rel="sponsored noopener">{n}</a>' for n,h in shop_links(artist,title))
        label=html.escape(title)+(f' <span class="meta">{alt}</span>' if alt else "")
        rows+=f'<li><span class="rec-t">{label}</span><span class="shops">{shops}</span></li>'
    return (f'<div class="records"><h2 style="margin:0">Buy {html.escape(artist)} on vinyl <span class="jp">{jp}</span></h2>'
            f'<ul>{rows}</ul>'
            f'<p class="note">Each title opens a search on that store, so you see whatever is in stock today — '
            f'original pressings turn up most often on eBay, current repressings on CDJapan. '
            f'These are affiliate links: buying through them may earn me a small commission at no extra cost to you. '
            f'As an Amazon Associate I earn from qualifying purchases.</p></div>')

# ---------- podcast ----------
# Mayonaka Hour episodes: Spotify episode id for each post
POD_SHOW_SP="https://open.spotify.com/show/61mrej1uf1xmFyo7tSHC3C"
LISTEN={"/podcast/city-pop-podcast-hideki-saijo":"2rh4hjqs6WV9RQMVnNAZg9",
        "/podcast/city-pop-podcast-momoko-kikuchi":"0XprwvkXjp6WmcnHMlr5Aa",
        "/podcast/city-pop-podcast-toshiki-kadomatsu":"75KXeet7uJ7MyYgUnHGrpQ",
        "/podcast/city-pop-podcast-miki-matsubara":"7buCAgg5m8PskwE8f7SG87",
        "/podcast/2020/10/26/-city-pop-podcast-mariya-takeuchi":"4tKkDMssgq50fPLvzbZMwh",
        "/podcast/2020/9/27/-city-pop-podcast-the-king-of-city-pop":"6m0pehX03LQO8cBHZjWQxi",
        "/podcast/2020/9/22/episode-1-city-pop-genre-overview":"6KFUd6dMHJpSmcjEA08c5v"}

POD_NOTES={}
def pod_href(l): return "/podcast#"+l.rstrip("/").rsplit("/",1)[-1].strip("-")
# ---------- parse ----------
names={"/blog":("Writing","記事","Essays and reporting on Japanese City Pop — its records, its people, and how a 1980s genre found a second life."),
       "/latest-news":("News","最新情報","Press, interviews, and upcoming dates."),
       "/news1":("Archive","記録","Earlier press and event notes, 2017–2020."),
       "/podcast":("Mayonaka Hour","真夜中アワー","A City Pop podcast: one artist, one era, one record at a time."),
       "/vinyl":("Vinyl","レコード","Japanese reissues and pressings worth your shelf space.")}

AP_POSTS=[]
MONTHS=["January","February","March","April","May","June","July","August","September","October","November","December"]
def nice_date(d):
    try: y,m,dd=d[:10].split("-"); return f"{MONTHS[int(m)-1]} {int(dd)}, {y}"
    except Exception: return d
def read_min(body): return max(1,round(len(re.sub(r"<[^>]+>"," ",body).split())/230))
def ap_lead(body,thumb,title):
    """Move the post's opening image (or its thumbnail) into the hero; drop an opening heading that repeats the title."""
    m=re.match(r'(\s*(?:<div[^>]*>\s*)*)(?:<p[^>]*>\s*)?(?:<a[^>]*>\s*)?<img[^>]*src="([^"]+)"[^>]*>(?:\s*</a>)?(?:\s*</p>)?',body)
    lead=None
    if m: lead=m.group(2); body=m.group(1)+body[m.end():]
    elif thumb and not img_in(thumb,body): lead=thumb
    EMPTY=r'(?:\s|<p[^>]*>(?:\s|&nbsp;|<br\s*/?>)*</p>|<br\s*/?>|<div[^>]*>\s*</div>)*'
    body=re.sub(r'^'+EMPTY,'',body)
    t=re.sub(r"\W+","",html.unescape(title).lower())
    h=re.match(r'(\s*(?:<div[^>]*>\s*)*)'+EMPTY+r'<h[1-4][^>]*>(.*?)</h[1-4]>',body,re.S)
    if h:
        ht=re.sub(r"\W+","",html.unescape(re.sub(r"<[^>]+>","",h.group(2))).lower())
        if ht and (ht==t or ht[:28]==t[:28]): body=h.group(1)+body[h.end():]
    fp=re.match(r'(\s*(?:<div[^>]*>\s*)*)<p>(?!\s*(?:<[^>]+>\s*)*(?:disclaimer|note|edit|update))',body,re.I)
    if fp: body=fp.group(1)+'<p class="ap-lede">'+body[fp.end():]
    return lead,body
AP_SHARE=('<div class="ap-share"><span>Share</span><button type="button" class="ap-sh" data-sh="copy">Copy link</button>'
          '<button type="button" class="ap-sh" data-sh="native" hidden>Share…</button></div>'
          '<script>(function(){var w=document.currentScript.previousElementSibling,n=w.querySelector(\'[data-sh=native]\');if(navigator.share)n.hidden=false;'
          'w.addEventListener("click",function(e){var b=e.target.closest(".ap-sh");if(!b)return;var u=location.href.split("#")[0];'
          'if(b.dataset.sh==="native"){navigator.share({title:document.title,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){b.textContent="Copied ✓";setTimeout(function(){b.textContent="Copy link"},1800)})}})})();</script>')
def related(link,col):
    ps=[x for x in sorted(cols.get(col,[]),reverse=True) if x[1]!=link and x[4]][:3]
    if not ps: return ""
    li="".join(f'<li><a href="{l}"><span class="ap-rel-img"><img src="{th}" alt="" loading="lazy"></span><span class="ap-rel-d">{nice_date(d)}</span><span class="ap-rel-t">{html.escape(short(t))}</span></a></li>' for d,l,t,x,th in ps)
    return f'<div class="ap-rel"><h2>Keep reading <span class="jp">続き</span></h2><ul>{li}</ul></div>'
root=ET.parse(SRC).getroot(); items=root.find("channel").findall("item")
attach={it.findtext("wp:post_id",namespaces=NS):it.findtext("wp:attachment_url",namespaces=NS)
        for it in items if it.findtext("wp:post_type",namespaces=NS)=="attachment"}

for it in items:
    if it.findtext("wp:post_type",namespaces=NS)!="post": continue
    _l=it.findtext("link") or ""
    if not _l.startswith("/vinyl"): continue
    _t=html.unescape(html.unescape(it.findtext("title") or ""))
    for pm in it.findall("wp:postmeta",NS):
        if pm.findtext("wp:meta_key",namespaces=NS)=="_thumbnail_id":
            u=attach.get(pm.findtext("wp:meta_value",namespaces=NS))
            if u:
                c=local_img(u); parts=[x.strip() for x in re.split(r"\s+-\s+",_t,1)]
                COVERS.setdefault(ckey(_t),c)
                if len(parts)==2: COVERS.setdefault(ckey(parts[0]+parts[1]),c); COVERS.setdefault(ckey(parts[1]),c)

cols={}; urls=[]; redirects=[]; pages={}
for it in items:
    typ=it.findtext("wp:post_type",namespaces=NS)
    if typ not in ("post","page") or it.findtext("wp:status",namespaces=NS)!="publish": continue
    link=it.findtext("link") or ""
    if link.startswith("http") or link=="/home": continue
    title=html.unescape(html.unescape(it.findtext("title") or ""))
    title=re.sub(r"([\u3040-\u30ff\u4e00-\u9fff])([A-Za-z(])",r"\1 \2",title)
    title=re.sub(r"([A-Za-z)])([\u3040-\u30ff\u4e00-\u9fff])",r"\1 \2",title)
    raw=it.findtext("content:encoded",namespaces=NS) or ""
    date=(it.findtext("wp:post_date",namespaces=NS) or "")[:10]
    thumb=None
    for pm in it.findall("wp:postmeta",NS):
        if pm.findtext("wp:meta_key",namespaces=NS)=="_thumbnail_id":
            u=attach.get(pm.findtext("wp:meta_value",namespaces=NS))
            if u: thumb=local_img(u)
    body=clean(raw); desc=plain(it.findtext("excerpt:encoded",namespaces=NS) or "") or plain(body)
    _inlined=False; _disc=""
    if link in RECORDS:
        _a,_jp,_recs=RECORDS[link]
        body,_used=artist_post(body,_a,_jp,_recs)
        _disc=discography_block(_a,_jp,_recs,set(_used)); _inlined=True
    elif link in LISTPOSTS:
        body=body.replace("As an added feature to these kinds of posts, I am hyperlinking the lyrics and also the Discogs page for each one, where you can see purchase options for every record if you’re in the market for picking up one of these on wax.","Each song links to its lyrics where I could find them, and every entry has quick links to hunt down a copy on vinyl if you want to pick one up on wax.")
        body,_inlined=list_layout(body)
        if not _inlined: body,_inlined=inline_buy(body)
    elif link==TOP10:
        body,_inlined=top10_layout(body)
        if not _inlined: body,_inlined=inline_buy(body)
    elif link in AUTO:
        body,_inlined=inline_buy(body)
    if typ=="post":
        col="/"+link.strip("/").split("/")[0]
        # Mayonaka Hour is Spotify only; old Apple Podcasts embeds go (the episode box adds Spotify players)
        body=re.sub(r'<iframe[^>]*podcasts\.apple\.com.*?</iframe>',"",body,flags=re.S)
        if col=="/podcast" and link in LISTEN:
            # episodes live on the podcast page; old URLs 301 to their anchor there
            POD_NOTES[link]=re.sub(r"<iframe.*?</iframe>","",body,flags=re.S)
            cols.setdefault(col,[]).append((date,link,title,desc,thumb)); redirects.append((link,pod_href(link))); continue
        cover=f'<figure class="cover"><img src="{thumb}" alt="" loading="lazy"></figure>' if thumb and not img_in(thumb,body) else ""
        if link in (TOP10,)+LISTPOSTS and _inlined:
            art=tt_page(link,date,title,cover,body); write(link,art,title,desc,thumb,date)
            cols.setdefault(col,[]).append((date,link,title,desc,thumb)); urls.append((link,date)); continue
        if link in FEATURE_EP:
            body=re.sub(r"^\s*<img[^>]*>","",body); cover+="<!--pdfeat-->"
        if link in ARTIST_FEATURE:
            write(link,ar_page(link,date,title,thumb,body,_disc),title,desc,thumb,date)
            cols.setdefault(col,[]).append((date,link,title,desc,thumb)); urls.append((link,date)); continue
        _cn,_cj,_=names.get(col,(dict(NAV).get(col,"Posts"),"",""))
        _lead,_body=ap_lead(body,thumb,title)
        _hero=(f'<figure class="ap-hero"><span class="ap-hero-bg" style="background-image:url(\'{_lead}\')"></span><img src="{_lead}" alt="" fetchpriority="high"></figure>') if _lead else ""
        art=(f'<div class="wrap bk hm ap">{BK_FONTS}<header class="bk-frame ap-head{" has-hero" if _lead else ""}"><div class="ap-head-txt"><p class="bk-label"><a href="{col}">{_cn}</a>{(' <span class="jp">'+_cj+'</span>') if _cj else ""}</p>'
             f'<h1>{html.escape(title)}</h1><p class="ap-meta"><span class="ap-by">By Van Paugam</span><time datetime="{date}">{nice_date(date)}</time><span>{read_min(body)} min read</span></p></div>{_hero}</header>'
             f'<article class="bk-frame ap-body">{"<!--pdfeat-->" if "<!--pdfeat-->" in cover else ""}'
             f'<div class="prose{" top10" if link in (TOP10,)+LISTPOSTS else ""}">{_body}</div>{_disc or ("" if _inlined else auto_block(link,body))}'
             f'{AP_SHARE}{more_block(link) or "<!--related-->"}<p class="ap-back"><a href="{col}">← All {_cn.lower()}</a></p></article></div>')
        AP_POSTS.append((link,col))
        write(link,art,title,desc,thumb,date)
        cols.setdefault(col,[]).append((date,link,title,desc,thumb)); urls.append((link,date))
    else:
        if not re.sub(r"<[^>]+>","",body).strip(): continue
        pages[link]=(title,desc,body,thumb)


reissues_link="/latest-news/japanese-city-pop-vinyl-reissues"
reissues_title="Japanese City Pop Vinyl Reissues: Where to Find the Best Japanese Records Online"
reissues_desc="Explore Japanese City Pop vinyl reissues, original pressings, and a guide to finding Japanese records online. Start digging with our Buy Vinyl directory."
reissues_date="2026-10-14"
reissues_thumb="/img/anri-timely-wikipedia.png"
with open(os.path.join(os.path.dirname(__file__),"reissues.html"),encoding="utf-8") as reissues_file:
    reissues_body=reissues_file.read()
reissues_art=(f'<div class="wrap bk hm ap">{BK_FONTS}<header class="bk-frame ap-head"><p class="bk-label"><a href="/latest-news">News</a> <span class="jp">最新情報</span></p>'
              f'<h1>{reissues_title}</h1><p class="ap-meta"><time datetime="{reissues_date}">{reissues_date}</time> · By Van Paugam</p></header>'
              f'<article class="bk-frame ap-body"><div class="prose">{reissues_body}</div><p class="ap-back"><a href="/latest-news">← All news</a></p></article></div>')
write(reissues_link,reissues_art,reissues_title,reissues_desc,reissues_thumb,reissues_date)
cols.setdefault("/latest-news",[]).append((reissues_date,reissues_link,reissues_title,reissues_desc,reissues_thumb))
urls.append((reissues_link,reissues_date))


def short(t):
    return re.sub(r"^Mayonaka Hour\s*真夜中アワー\s*City Pop Podcast\s*","",t).strip() or t

def entry_li(d,l,t,x,th):
    t=short(t)
    im=f'<img src="{th}" alt="" loading="lazy">' if th else '<div class="no-img"></div>'
    return (f'<li><a class="entry" href="{l}">{im}<div><p class="meta">{d}</p><h3>{html.escape(t)}</h3>'
            f'<p>{html.escape(x)}</p></div></a></li>')

def card(l,t,th,d=""):
    t=short(t)
    im=f'<img src="{th}" alt="" loading="lazy">' if th else '<div class="no-img" style="width:100%;aspect-ratio:1"></div>'
    return f'<li><a class="card" href="{l}">{im}<h3>{html.escape(t)}</h3><p class="meta">{d}</p></a></li>'

# ---------- blog index: bubble blocks in the homepage style ----------
def gacha_page(posts,blurb):
    years=sorted({d[:4] for d,*_ in posts if d},reverse=True)
    chips='<button type="button" class="bl-chip" data-y="all" aria-pressed="true">All</button>'+"".join(f'<button type="button" class="bl-chip" data-y="{y}" aria-pressed="false">{y}</button>' for y in years)
    cards=""
    for i,(d,l,t,x,th) in enumerate(posts):
        im=f'<img src="{th}" alt="" loading="{"eager" if i<2 else "lazy"}">' if th else '<span class="bl-ph"></span>'
        cards+=(f'<li class="bl-item{" bl-big" if i==0 else ""}" data-y="{d[:4]}"><a class="bl-bub" href="{l}"><span class="bl-img">{im}</span>'
                f'<span class="bl-txt"><span class="bl-meta">No.{len(posts)-i:03d} · {d}</span><h3>{html.escape(short(t))}</h3>'
                f'<span class="bl-ex">{html.escape(x)}</span><span class="bl-go">Read →</span></span></a></li>')
    return ('<div class="wrap bk hm bl"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">'
      f'<section class="bk-rv bk-frame bl-head"><p class="bk-label">Writing <span class="jp">記事</span></p><h1>Writing</h1><p class="bl-lede">{html.escape(blurb)}</p>'
      f'<div class="bl-bar"><div class="bl-chips" role="group" aria-label="Filter by year">{chips}</div><span class="bl-count">{len(posts)} stories</span></div></section>'
      f'<ul class="bl-grid">{cards}</ul></div><script>{BL_JS}</script>')
# ---------- podcast: every episode on one page, Spotify players load on tap ----------
PD_JS=r"""
(function(){
  document.querySelectorAll('.pd-play').forEach(function(b){b.addEventListener('click',function(){
    var f=document.createElement('iframe');f.src='https://open.spotify.com/embed/episode/'+b.dataset.ep+'?utm_source=generator&theme=0';
    f.height=b.dataset.h||'152';f.style.height=f.height+'px';f.width='100%';f.loading='lazy';f.title='Play '+b.dataset.t+' on Spotify';f.setAttribute('frameborder','0');
    f.allow='autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture';
    var w=b.parentNode;w.classList.add('on');w.replaceChildren(f);
    var c=w.closest('.pd-ep');if(c)c.classList.add('playing')})});
})();
"""
def pod_page(posts,blurb):
    eps=""
    for i,(d,l,t,x,th) in enumerate(posts):
        sp=LISTEN[l]; tt=html.escape(short(t)); a=pod_href(l).split("#")[1]
        im=f'<img src="{th}" alt="" loading="{"eager" if i<2 else "lazy"}">' if th else '<span class="bl-ph"></span>'
        notes=POD_NOTES.get(l,"")
        eps+=(f'<li class="bl-item pd-ep" id="{a}"><div class="pd-bub"><div class="pd-top"><span class="pd-cv">{im}<span class="pd-no">EP.{len(posts)-i:02d}</span></span>'
              f'<div class="pd-txt"><span class="bl-meta">{d}</span><h2>{tt}</h2><p class="bl-ex">{html.escape(x)}</p></div></div>'
              f'<div class="pd-player"><button type="button" class="pd-play" data-ep="{sp}" data-t="{tt}"><span class="pd-ic" aria-hidden="true">▶</span>'
              f'<span>Play here <span class="jp">再生</span></span><span class="pd-eq" aria-hidden="true"><i></i><i></i><i></i><i></i></span></button></div>'
              +(f'<details class="pd-notes"><summary>Show notes <span class="jp">メモ</span></summary><div class="prose">{notes}</div></details>' if notes else "")
              +'</div></li>')
    return ('<div class="wrap bk hm bl pd"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">'
      '<section class="bk-rv bk-frame pd-head"><div class="pd-sky" aria-hidden="true"><span class="pd-moon"></span><span class="pd-star s1">✦</span><span class="pd-star s2">✧</span><span class="pd-star s3">✦</span></div>'
      '<p class="bk-label">Podcast <span class="jp">番組</span></p><p class="pd-onair" aria-hidden="true">オンエア · ON AIR</p>'
      f'<h1>Mayonaka Hour <span class="jp">真夜中アワー</span></h1><p class="bl-lede">{html.escape(blurb)} Press play on any episode to listen right here.</p>'
      f'<div class="bl-bar"><a class="btn" href="{POD_SHOW_SP}" target="_blank" rel="noopener">Follow on Spotify</a><span class="bl-count">{len(posts)} episodes</span></div></section>'
      f'<ul class="pd-list">{eps}</ul></div><script>{BL_JS}{PD_JS}</script>')
for col,posts in cols.items():
    posts.sort(reverse=True)
    if col=="/podcast":
        nm,jp,blurb=names[col]; write(col,pod_page(posts,blurb),nm,blurb,None,None); urls.append((col,posts[0][0]))
        redirects += [(f"{col}/category/*",col),(f"{col}/tag/*",col)]
        continue
    nm,jp,blurb=names.get(col,(col.strip("/").title(),"",""))
    if col == "/blog":
        write(col,gacha_page(posts,blurb),nm,blurb,None,None); urls.append((col,posts[0][0]))
        redirects += [(f"{col}/category/*",col),(f"{col}/tag/*",col)]
        continue
    if col == "/vinyl":
        listing=f'<ul class="grid">{"".join(card(l,t,th,d) for d,l,t,x,th in posts)}</ul>'
    else:
        listing=f'<ul class="entries">{"".join(entry_li(d,l,t,x,th) for d,l,t,x,th in posts)}</ul>'
    body=(f'<div class="wrap bk hm cl">{BK_FONTS}<header class="bk-frame cl-head"><p class="bk-label">{nm} <span class="jp">{jp}</span></p><h1>{nm}</h1>'
          f'<p class="cl-lede">{html.escape(blurb)}</p><p class="cl-count">{len(posts)} posts</p></header>'
          f'<section class="bk-frame cl-body">{listing}</section></div>')
    write(col,body,nm,blurb,None,None); urls.append((col,posts[0][0]))
    redirects += [(f"{col}/category/*",col),(f"{col}/tag/*",col)]

SPOT="https://open.spotify.com/user/925qp40lrceautk2wzvnkdmwq"
OTONAMI_RE=re.compile(r'<a href="(https://otonami\.io/submit/[^"]+)"[^>]*>.*?</a>',re.S)

def sp(kind,i,h=352):
    return (f'<iframe class="sp" style="border-radius:12px" src="https://open.spotify.com/embed/{kind}/{i}" width="100%" height="{h}" '
            f'frameborder="0" allowfullscreen allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy" title="Spotify"></iframe>')
PLAYLIST=sp("playlist","6US7ZVtZ163U0ylpB0vBdb")
ARTISTS="".join(sp("artist",a) for a in ("070Fcof8UsnauUrWgURSMd","6YdN2wFgj8ChwVhSkVQJOD","7b7UbINKyRM9cq1Au8kRK3"))

def page_extras(link,body):
    if link!="/new-music": return body
    body=OTONAMI_RE.sub(lambda m:
        f'<p class="cta"><a class="btn btn-xl" href="{m.group(1)}" target="_blank" rel="noopener">'
        f'Submit your music<span>♪ OTONAMI</span></a></p>', body, count=1)
    body+=(f'<div class="records"><h2 style="margin:0">Listen <span class="jp">試聴</span></h2>'
           f'<p style="max-width:40rem">Everything I am playing out, and the new Japanese records worth your time, '
           f'collected on Spotify.</p>'
           f'<p class="cta"><a class="btn btn-xl" href="{SPOT}" target="_blank" rel="noopener">'
           f'Listen on Spotify<span>Van Paugam</span></a></p>'
           f'<div class="sp-grid">{ARTISTS}</div>'
           f'<h3 style="margin:2rem 0 .8rem">The playlist</h3>{PLAYLIST}</div>')
    return body

for link,(title,desc,body,thumb) in pages.items():
    if link in AR_JA_TITLE:
        t,d,th,ds=AR_JA_TITLE[link]
        write(link,ar_page(link,d,t,th,jp_rejoin(body).replace("CarelessWhisper","Careless Whisper"),""),t,ds,th,d); urls.append((link,"")); continue
    if link=="/what-is-city-pop":
        with open(os.path.join(os.path.dirname(__file__),"what-is-city-pop.html"),encoding="utf-8") as city_pop_file:
            city_pop_body=city_pop_file.read()
        write(link,city_pop_body,title,"An introduction to City Pop: the sound, history, English lyrics, and global rediscovery of Japanese pop from the 1970s and 1980s.",thumb)
        urls.append((link,""))
        continue
    if link=="/somehow-city-pop-book":
        with open(os.path.join(os.path.dirname(__file__),"book.html"),encoding="utf-8") as book_file:
            book_body=re.sub(r"__KS_([\w-]+)__",lambda m: KS_END if m.group(1)=="END" else ks("book-"+m.group(1)),book_file.read())
        write(link,book_body,title,"Somehow, City Pop: Japanese Records, 1975–1990. A 208-page hardcover City Pop reference guide with photographs, by Chicago City Pop DJ Van Paugam. Funded at seven times its goal, with only 8 copies left until 25 December.","/img/book/cover.webp")
        urls.append((link,""))
        continue
    if link=="/about-van-paugam":
        with open(os.path.join(os.path.dirname(__file__),"about.html"),encoding="utf-8") as about_file:
            about_body=about_file.read()
        write(link,about_body,title,"Chicago-based City Pop DJ, writer, and vinyl collector. Explore Van Paugam’s approach, selected work, international coverage, and booking information.",thumb)
        urls.append((link,""))
        continue
    body=page_extras(link,body)
    if not re.search(r"<h1",body): body=f"<h1>{html.escape(title)}</h1>"+body
    body=re.sub(r"<h1[^>]*>(.*?)</h1>",lambda m:f'<header class="ap-head pg-head"><h1>{m.group(1)}</h1></header>',body,count=1,flags=re.S)
    write(link,f'<div class="wrap bk hm ap pg">{BK_FONTS}<article class="bk-frame ap-body"><div class="prose">{body}</div></article></div>',title,desc,thumb)
    urls.append((link,""))

# ---------- related posts post-pass ----------
for _l,_c in AP_POSTS:
    _f=os.path.join(OUT,_l.strip("/"),"index.html")
    if os.path.exists(_f):
        _h=open(_f,encoding="utf-8").read()
        if "<!--related-->" in _h: open(_f,"w",encoding="utf-8").write(_h.replace("<!--related-->",ren_img(related(_l,_c)),1))

# ---------- home ----------
def strip_from(col,n):
    return sorted(cols.get(col,[]),reverse=True)[:n]
blog=strip_from("/blog",5); news=strip_from("/latest-news",3); pod=[(d,pod_href(l),t,x,th) for d,l,t,x,th in strip_from("/podcast",3)]; vin=strip_from("/vinyl",24)
_seen=set(); _v=[]
for r in vin:
    k=re.sub(r"[^a-z0-9]","",re.sub(r"\[[^\]]*\]","",r[2]).lower())[:40]
    if k in _seen: continue
    _seen.add(k); _v.append(r)
vin=_v[:14]
book_img=None
if "/somehow-city-pop-book" in pages:
    book_img="/img/book/cover.webp"

FEATURED=[r[1] for r in sorted(cols.get("/blog",[]),reverse=True)]
_byl={r[1]:r for r in cols.get("/blog",[])}
_slides=""; _dots=""
for _i,_p in enumerate([x for x in FEATURED if x in _byl][:8]):
    _d,_l,_t,_x,_th=_byl[_p]
    _slides+=(f'<article class="slide{" on" if _i==0 else ""}" data-i="{_i}">'
      f'<a class="ttl" href="{_l}"><img src="{_th}" alt=""{" fetchpriority=\"high\"" if _i==0 else " loading=\"lazy\""}></a>'
      f'<div><span class="hm-no">No.{_i+1:02d}</span><a class="ttl" href="{_l}"><h2>{html.escape(_t)}</h2></a>'
      f'<p class="meta" style="margin:-.3rem 0 1rem">{_d}</p><p>{html.escape(_x)}</p>'
      f'<div class="btn-row"><a class="btn" href="{_l}">Read the story</a></div></div></article>')
    _dots+=f'<button type="button" class="dot{" on" if _i==0 else ""}" data-i="{_i}" aria-label="Featured story {_i+1}">{_i+1:02d}</button>'
FEATURED_HTML=(f'<section class="bk-rv bk-frame hm-feat" id="featured" aria-labelledby="hm-feat-h">'
   f'<div class="hm-head"><p class="bk-label" id="hm-feat-h">01 · Featured writing <span class="jp">特集</span></p><a class="hm-more" href="/blog">All writing →</a></div>'
   f'<div class="slides">{_slides}</div><div class="hm-ctl"><button type="button" class="hm-arw" data-step="-1" aria-label="Previous story">←</button>'
   f'<div class="dots" aria-label="Choose a featured story">{_dots}</div><button type="button" class="hm-arw" data-step="1" aria-label="Next story">→</button></div>'
   f'<div class="hm-bar" aria-hidden="true"><i></i></div></section>') if _slides else ""

def tick_link(t):
    a,_,ti = t.partition(" - ")
    q = t if not ti else f"{a} {ti}"
    q = re.sub(r"\s*\[[^\]]*\]","",q).strip()
    h = shop_links("", q)[0][1]
    return f'<i>&#9679;</i><a href="{h}" target="_blank" rel="sponsored noopener">{html.escape(short(t))}</a>'
TICKER="".join(tick_link(t) for _,_,t,_,_ in vin) or "<i>&#9679;</i>Japanese City Pop on original pressings"

TRACKS=[("A1","Writing","記事","/blog","Essays on the records, the people, and how a 1980s genre found a second life."),
        ("A2","Somehow, City Pop","書籍","/somehow-city-pop-book","A City Pop reference guide with photographs."),
        ("A3","About","略歴","/about-van-paugam","A decade of nights, a board seat, and a wall of Japanese pressings."),
        ("B1","Buy vinyl","レコード","/buy-vinyl","Where to find reissues and originals, plus what was pressed this month."),
        ("B2","Mayonaka Hour","真夜中アワー","/podcast","One artist, one era, one record at a time."),
        ("B3","Booking","出演依頼","/contact","Clubs, festivals, private rooms. Tell me the date."),]

RECORD_ICON = '<svg viewBox="0 0 64 64" fill="none" aria-hidden="true" focusable="false"><g stroke="currentColor" stroke-width="1.3"><circle cx="32" cy="32" r="30"/><circle cx="32" cy="32" r="25"/><circle cx="32" cy="32" r="21"/><circle cx="32" cy="32" r="13"/><path d="M9 25a24 24 0 0 1 16-16m14 46a24 24 0 0 0 16-16" stroke-width="2.2" stroke-linecap="round"/></g></svg>'

def track_row(c,t,jp,href,d):
    return (f'<a class="track" href="{href}"><span class="record-mark">{RECORD_ICON}<span class="cue">{c}</span></span>'
            f'<h3>{html.escape(t)} <em>{jp}</em></h3><p>{html.escape(d)}</p></a>')

# pixel fox that lives by the mailing list
_PX=[".K..........K.",
     ".KK........KK.",
     ".KOK......KOK.",
     "RKOOKKKKKKOOKR",
     "RKOOOOOOOOOOKR",
     "RKOEEOOOOEEOKR",
     ".KWWOOOOOOWWK.",
     "..KWWWKKWWWK..",
     "...KWWWWWWK...",
     "..KOOWWWWOOK..",
     "..KOOWWWWOOK..",
     "..KKKKKKKKKK.."]
_PXC={"K":"#0E1626","W":"#F3F2ED","R":"#C2422B","O":"#E8772E","E":"#0E1626"}
def _px_rects(keys):
    out=""
    for y,row in enumerate(_PX):
        x=0
        while x<len(row):
            c=row[x]
            if c in keys:
                e=x
                while e<len(row) and row[e]==c: e+=1
                out+=f'<rect x="{x}" y="{y}" width="{e-x}" height="1" fill="{_PXC[c]}"/>'
                x=e
            else: x+=1
    return out
PIXEL_CAT=('<button type="button" class="px-cat" aria-label="Pet the record fox">'
  '<span class="px-bubble" aria-hidden="true">コン!</span><span class="px-note" aria-hidden="true">♪</span><span class="px-note n2" aria-hidden="true">♫</span>'
  '<svg viewBox="-1 -1 17 13" shape-rendering="crispEdges" aria-hidden="true">'
  '<g class="px-tail"><rect x="12" y="9" width="2" height="2" fill="#E8772E"/><rect x="13" y="7" width="2" height="2" fill="#E8772E"/><rect x="14" y="5" width="1" height="2" fill="#F3F2ED"/></g>'
  f'<g class="px-body">{_px_rects("KWRO")}<g class="px-eyes">{_px_rects("E")}</g></g></svg></button>')

def prog_tile(i,c,t,jp,href,d):
    return (f'<a class="hm-tile" href="{href}"><span class="hm-n">{i+1:02d}</span><span class="hm-jp" aria-hidden="true">{jp}</span>'
            f'<strong>{html.escape(t)}</strong><span class="hm-d">{html.escape(d)}</span></a>')

def hm_row(d,l,t,x,th):
    im=f'<img src="{th}" alt="" loading="lazy">' if th else '<span class="ph"></span>'
    return f'<li><a href="{l}">{im}<span><small>{d}</small><b>{html.escape(short(t))}</b></span></a></li>'

def strip_li(l,t,th):
    im=f'<img src="{th}" alt="" loading="lazy">' if th else '<div class="ph"></div>'
    return f'<li><a href="/buy-vinyl">{im}<h4>{html.escape(short(t))}</h4></a></li>'

def lead_card(d,l,t,x,th,big=False):
    im=f'<img src="{th}" alt="" loading="lazy">' if th else ""
    return (f'<a class="lead" href="{l}">{im}<p class="meta">{d}</p><h3>{html.escape(t)}</h3>'
            + (f'<p>{html.escape(x)}</p>' if big else "") + '</a>')

HOME_JS = """
(function(){
  var box=document.getElementById('featured');
  if(!box) return;
  var sl=Array.from(box.querySelectorAll('.slide')), dt=Array.from(box.querySelectorAll('.dot'));
  var i=0, timer, opener, request=0, rm=matchMedia('(prefers-reduced-motion: reduce)');
  var dialog=document.createElement('dialog');
  dialog.className='story-reader';
  dialog.setAttribute('aria-labelledby','reader-title');
  dialog.innerHTML='<div class="reader-toolbar"><a class="reader-link">Open full page</a><button type="button" class="btn reader-close" autofocus>Close</button></div><div class="reader-content" aria-live="polite"></div>';
  document.body.appendChild(dialog);
  var content=dialog.querySelector('.reader-content');
  function stop(){clearInterval(timer);timer=0;box.classList.remove('run')}
  function start(){stop(); if(sl.length>1 && !rm.matches && !dialog.open && !box.matches(':hover') && !box.contains(document.activeElement) && !document.hidden) {timer=setInterval(function(){go(i+1)},7000);box.classList.remove('run');void box.offsetWidth;box.classList.add('run')}}
  function go(n){
    i=(n+sl.length)%sl.length;
    sl.forEach(function(s,k){s.classList.toggle('on',k===i);s.inert=k!==i;s.setAttribute('aria-hidden',String(k!==i))});
    dt.forEach(function(d,k){d.classList.toggle('on',k===i);d.setAttribute('aria-pressed',String(k===i))});
    box.classList.remove('run');void box.offsetWidth;if(timer)box.classList.add('run');
  }
  function openStory(slide){
    if(typeof dialog.showModal!=='function'){location.href=slide.querySelector('a').href;return}
    stop(); opener=slide;
    var url=slide.querySelector('a').href, title=slide.querySelector('h2').textContent, token=++request;
    dialog.querySelector('.reader-link').href=url;
    content.replaceChildren();
    var heading=document.createElement('h1');heading.id='reader-title';heading.textContent=title;
    var status=document.createElement('p');status.textContent='Loading story…';
    content.append(heading,status);content.setAttribute('aria-busy','true');
    dialog.showModal();document.documentElement.classList.add('reading-story');dialog.scrollTop=0;
    fetch(url).then(function(r){if(!r.ok)throw new Error();return r.text()}).then(function(text){
      if(token!==request || !dialog.open)return;
      var doc=new DOMParser().parseFromString(text,'text/html'), article=doc.querySelector('main .narrow');
      if(!article)throw new Error();
      article.querySelectorAll('script').forEach(function(el){el.remove()});
      content.innerHTML=article.innerHTML;
      var h=content.querySelector('h1');if(h)h.id='reader-title';
      content.querySelectorAll('a[target="_blank"]').forEach(function(a){a.rel+=' noopener'});
    }).catch(function(){if(token===request && dialog.open)status.textContent='This story could not be loaded. Use “Open full page” to keep reading.'}).finally(function(){if(token===request)content.removeAttribute('aria-busy')});
  }
  dialog.querySelector('.reader-close').addEventListener('click',function(){dialog.close()});
  dialog.addEventListener('click',function(e){if(e.target===dialog){var r=dialog.getBoundingClientRect();if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom)dialog.close()}});
  dialog.addEventListener('close',function(){request++;document.documentElement.classList.remove('reading-story');if(opener)opener.focus();start()});
  sl.forEach(function(s){
    s.tabIndex=0;s.setAttribute('aria-label','Read '+s.querySelector('h2').textContent);s.setAttribute('aria-haspopup','dialog');
    s.addEventListener('click',function(e){if(e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)return;e.preventDefault();openStory(s)});
    s.addEventListener('keydown',function(e){if(e.target===s && (e.key==='Enter'||e.key===' ')){e.preventDefault();openStory(s)}});
  });
  dt.forEach(function(d,k){d.addEventListener('click',function(){go(k);start()})});
  box.querySelectorAll('.hm-arw').forEach(function(b){b.addEventListener('click',function(){go(i+(+b.dataset.step));start()})});
  box.addEventListener('mouseenter',stop);box.addEventListener('mouseleave',start);
  box.addEventListener('focusin',stop);box.addEventListener('focusout',function(){setTimeout(start,0)});
  document.addEventListener('visibilitychange',start);rm.addEventListener('change',start);
  go(0);start();
})();
(function(){
  var d=document, rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
  d.documentElement.classList.add('bk-js');
  var els=d.querySelectorAll('.bk-rv');
  if('IntersectionObserver' in window && !rm){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12,rootMargin:'0px 0px -6% 0px'});
    els.forEach(function(n){io.observe(n)});
  } else els.forEach(function(n){n.classList.add('in')});
  if (!rm){
    var plat=d.querySelector('.platter'), slv=d.querySelector('.sleeve'), tick=false;
    if(plat) addEventListener('scroll',function(){
      if(tick) return; tick=true;
      requestAnimationFrame(function(){
        var y=Math.min(scrollY,700);
        plat.style.marginTop=(y*0.07)+'px';
        if(slv) slv.style.transform='translateY('+(y*-0.045)+'px)';
        tick=false;
      });
    },{passive:true});
  }
  var tabs=Array.from(d.querySelectorAll('.hm-tablist [role=tab]'));
  function sel(t,focus){tabs.forEach(function(x){var on=x===t;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;d.getElementById(x.getAttribute('aria-controls')).hidden=!on});if(focus)t.focus()}
  tabs.forEach(function(t,k){t.addEventListener('click',function(){sel(t)});t.addEventListener('keydown',function(e){var n=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(n){e.preventDefault();sel(tabs[(k+n+tabs.length)%tabs.length],true)}})});
  var cat=d.querySelector('.px-cat');
  if(cat){var poke=function(k){cat.classList.remove('hop','happy');void cat.offsetWidth;cat.classList.add(k)};
    cat.addEventListener('click',function(){poke('hop')});
    var em=d.getElementById('nl-email');
    if(em){em.addEventListener('focus',function(){cat.classList.add('look')});em.addEventListener('blur',function(){cat.classList.remove('look')});
      em.form.addEventListener('submit',function(){poke('happy')})}}
  var c=d.querySelector('.bk-count');
  if(c){var t=Date.parse(c.dataset.launch),f=function(){var x=Math.max(0,t-Date.now()),u={d:Math.floor(x/864e5),h:Math.floor(x/36e5)%24,m:Math.floor(x/6e4)%60,s:Math.floor(x/1e3)%60};
    for(var k in u){var e=c.querySelector('[data-u="'+k+'"]');if(e)e.textContent=String(u[k]).padStart(2,'0')}};f();setInterval(f,1000)}
  fetch('/api/reissues').then(function(r){ if(!r.ok) throw 0; return r.json() }).then(function(j){
    var it=(j.items||[]).slice(0,6); if(!it.length) throw 0;
    var ul=d.getElementById('strip'); ul.innerHTML='';
    it.forEach(function(r){
      var li=d.createElement('li'), a=d.createElement('a');
      a.href='/buy-vinyl'; a.innerHTML=(r.cover?'<img src="'+r.cover+'" alt="" loading="lazy" referrerpolicy="no-referrer">':'<div class="ph"></div>')+'<h4></h4><p></p>';
      a.querySelector('h4').textContent=r.title; a.querySelector('p').textContent=r.artist;
      li.appendChild(a); ul.appendChild(li);
    });
  }).catch(function(){});
})();
"""

with open(os.path.join(os.path.dirname(__file__),"photo-slides.html"),encoding="utf-8") as photo_file:
    PHOTO_SLIDES_HTML=photo_file.read().strip()

home=f"""<section class="sideA"><div class="wrap sideA-in">
<div><p class="kicker">SIDE A — 和製ポップス</p>
<h1><span class="ln"><span>Japanese City Pop:</span></span><span class="ln"><span>records, writing,</span></span><span class="ln"><span>and DJ sets.</span></span></h1>
<p class="lede">Van Paugam is the DJ, writer, and vinyl specialist widely credited with the global revival of Japanese City Pop — over a hundred nights in Chicago, Paris, Berlin, and Tokyo, all of it from original Japanese pressings.</p>
<div class="btn-row"><a class="btn" href="/contact">Book a set</a><a class="btn btn-ghost" href="/buy-vinyl">Buy vinyl</a></div></div>
<div class="turntable"><div class="platter" aria-hidden="true"></div>
{PHOTO_SLIDES_HTML}</div>
</div>
<div class="ticker"><div class="ticker-track"><span>{TICKER}</span><span aria-hidden="true">{TICKER}</span></div></div>
</section>

<div class="wrap bk hm">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">
<nav class="bk-rv hm-prog" aria-label="Sections"><p class="hm-prog-h"><span>番組表</span> Programme</p>
<div class="hm-tiles">{"".join(prog_tile(i,*t) for i,t in enumerate(TRACKS))}</div></nav>

{FEATURED_HTML}

<div class="hm-duo">
<section class="bk-rv bk-frame hm-tabs" aria-labelledby="hm-tabs-h"><p class="bk-label" id="hm-tabs-h">02 · On the shelf <span class="jp">棚</span></p>
<div class="hm-tablist" role="tablist" aria-label="On the shelf">
<button type="button" role="tab" id="t-pr" aria-controls="p-pr" aria-selected="true">Just pressed <span class="jp">新譜</span></button>
<button type="button" role="tab" id="t-po" aria-controls="p-po" aria-selected="false" tabindex="-1">Podcast <span class="jp">真夜中</span></button>
<button type="button" role="tab" id="t-nw" aria-controls="p-nw" aria-selected="false" tabindex="-1">News <span class="jp">情報</span></button></div>
<div class="hm-panel" role="tabpanel" id="p-pr" aria-labelledby="t-pr"><ul class="hm-covers" id="strip">{"".join(strip_li(l,t,th) for _,l,t,_,th in vin[:6])}</ul>
<a class="hm-more" href="/buy-vinyl">Buy vinyl →</a></div>
<div class="hm-panel" role="tabpanel" id="p-po" aria-labelledby="t-po" hidden><ul class="hm-rows">{"".join(hm_row(*x) for x in pod)}</ul><a class="hm-more" href="/podcast">All episodes →</a></div>
<div class="hm-panel" role="tabpanel" id="p-nw" aria-labelledby="t-nw" hidden><ul class="hm-rows">{"".join(hm_row(*x) for x in news)}</ul><a class="hm-more" href="/latest-news">All news →</a></div>
</section>

<section class="bk-rv hm-book" aria-labelledby="hm-book-h"><div class="hm-sun" aria-hidden="true"></div>
<p class="bk-label">03 · The book <span class="jp">書籍</span></p>
<div class="hm-book-in">{f'<a class="hm-cover" href="/somehow-city-pop-book"><img src="{book_img}" alt="Cover of Somehow, City Pop" loading="lazy"><span>FULLY FUNDED</span></a>' if book_img else ''}
<div><h2 id="hm-book-h">Somehow, City Pop</h2><p>A City Pop reference guide with photographs. 102 records. Funded at seven times its goal. Only 8 copies left, until 25 December.</p><p class="hm-tw">First Edition sold out. Limited Edition $150, 8 of 30 left.</p></div></div>
<video class="hm-vid" src="/img/book/launch-video.mp4" poster="/img/book/launch-video.jpg" muted loop playsinline autoplay preload="none" controls aria-label="Somehow, City Pop trailer"></video>
<img class="bk-funded-badge" src="/img/book/ks-just-funded.png" alt="Just funded on Kickstarter" width="246" height="171">
<div class="btn-row"><a class="btn" href="{ks("home")}" target="_blank" rel="noopener">Back it on Kickstarter</a><a class="btn btn-ghost" href="/somehow-city-pop-book">About the book</a></div></section>
</div>

<div class="hm-duo hm-duo-b">
<section class="bk-rv bk-frame hm-play" aria-labelledby="hm-play-h"><div class="hm-head"><p class="bk-label" id="hm-play-h">04 · On the turntable <span class="jp">選曲</span></p><a class="hm-more" href="/new-music">New music →</a></div>
{PLAYLIST.replace("6US7ZVtZ163U0ylpB0vBdb\"","6US7ZVtZ163U0ylpB0vBdb?theme=0\"")}</section>
<section class="bk-rv hm-mail" id="newsletter" aria-labelledby="hm-mail-h"><p class="hm-v" aria-hidden="true">お便り</p>
<p class="bk-label">05 · The mailing list</p><h2 id="hm-mail-h">Letters from the crate</h2>
<p>New writing, upcoming dates, and a note when something worth owning gets repressed. A few times a year, never more.</p>
<form class="form signup" name="newsletter" method="POST" data-netlify="true" netlify-honeypot="company" action="/subscribed">
<input type="hidden" name="form-name" value="newsletter">
<p class="hp"><label>Leave this empty <input name="company" tabindex="-1"></label></p>
<label for="nl-email">Email address</label><input id="nl-email" type="email" name="email" required autocomplete="email" placeholder="you@example.com">
<button class="btn" type="submit">Join the list</button></form>{PIXEL_CAT}</section>
</div>
</div>
<script>{HOME_JS}</script>"""
write("/",home,"Van Paugam — Japanese City Pop DJ, Writer & Vinyl Specialist",
      "Van Paugam is the DJ, writer, and vinyl specialist widely credited with the global revival of Japanese City Pop. Booking, writing, podcast, and records.",HERO)
urls.append(("/",""))

# ---------- contact ----------
contact=f"""<div class="wrap bk hm ct"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">
<section class="bk-frame ct-head"><p class="bk-label">Contact <span class="jp">出演依頼</span></p><h1>Booking &amp; press</h1>
<p class="ct-lede">For club nights, festivals, private events, interviews, and licensing. Tell me the date and the room, and I'll come back to you with availability and a rate.</p></section>
<div class="ct-grid"><section class="bk-frame ct-form-wrap"><p class="ct-step">Send a message <span class="jp">メッセージ</span></p>
<form class="form ct-form" name="contact" method="POST" data-netlify="true" netlify-honeypot="company" action="/thank-you">
<input type="hidden" name="form-name" value="contact">
<input type="hidden" name="subject" value="New contact form message — %{{siteName}}">
<p class="hp"><label>Leave this empty <input name="company" tabindex="-1" autocomplete="off"></label></p>
<fieldset class="ct-kind"><legend>What is this about?</legend>
{"".join(f'<label><input type="radio" name="kind" value="{k}"{" checked" if i==0 else ""}><span>{k}</span></label>' for i,k in enumerate(["Booking a DJ set","Press or interview","The book","Music submission","Something else"]))}</fieldset>
<div class="ct-row"><div><label for="name">Your name</label><input id="name" name="name" required autocomplete="name"></div>
<div><label for="email">Email</label><input id="email" type="email" name="email" required autocomplete="email" placeholder="you@example.com"></div></div>
<label for="date">Event date <span class="ct-opt">(if you have one)</span></label><input id="date" type="date" name="date">
<label for="message">Details</label><textarea id="message" name="message" required placeholder="Venue, city, audience size, set length."></textarea>
<button class="btn ct-send" type="submit">Send message <span aria-hidden="true">→</span></button></form></section>
<aside class="ct-side"><section class="bk-frame ct-kit"><p class="ct-step">Press kit <span class="jp">資料</span></p><h2>Media kit</h2>
<p>Biography, press, original-vinyl DJ sets, video features and booking details.</p>
<div class="btn-row"><a class="btn" href="/media-kit/van-paugam-media-kit.pdf" download>Download PDF</a><a class="btn btn-ghost" href="/media-kit/">View online</a></div></section>
<section class="bk-frame ct-mail"><p class="ct-step">Prefer email? <span class="jp">メール</span></p><a class="ct-addr" href="mailto:info@vanpaugam.com">info@vanpaugam.com</a>
<ul class="ct-tips"><li>Date and city</li><li>Venue and room size</li><li>Set length and time slot</li></ul></section></aside></div></div>"""
write("/contact",contact,"Booking & press","Book Van Paugam for a City Pop DJ set, or get in touch about press, the book, and music submissions.")
urls.append(("/contact",""))

# ---------- mixes (loaded live from Mixcloud in the browser) ----------
MIXCLOUD_USER="vanpaugam"
MX_JS="""(function(){var U=%s,d=document,g=d.getElementById('mx-grid'),st=d.getElementById('mx-status'),ch=d.getElementById('mx-chips'),bar=d.getElementById('mx-bar'),fr=d.getElementById('mx-frame'),nt=d.getElementById('mx-now'),all=[],tag='all';
function esc(t){return String(t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function dur(s){s=s||0;var h=Math.floor(s/3600),m=Math.floor(s%%3600/60);return h?h+' hr '+m+' min':m+' min'}
function card(m,i){var tg=(m.tags||[]).slice(0,3).map(function(t){return '<span>'+esc(t.name)+'</span>'}).join('');
return '<li class="mx-item" data-tags="'+esc((m.tags||[]).map(function(t){return t.name}).join('|'))+'"><button type="button" class="mx-card" data-key="'+esc(m.key)+'" data-name="'+esc(m.name)+'">'
+'<span class="mx-art"><span class="mx-disc" aria-hidden="true"></span><img src="'+esc((m.pictures||{}).extra_large||(m.pictures||{}).large||'')+'" alt="" loading="lazy"><span class="mx-play" aria-hidden="true"></span></span>'
+'<span class="mx-no">No.'+String(all.length-i).padStart(2,'0')+' · '+esc((m.created_time||'').slice(0,10))+'</span><span class="mx-t">'+esc(m.name)+'</span>'
+'<span class="mx-meta">'+dur(m.audio_length)+'</span><span class="mx-tags">'+tg+'</span></button></li>'}
function draw(){g.innerHTML=all.map(card).join('');filt();}
function filt(){[].forEach.call(g.children,function(li){li.hidden=tag!=='all'&&li.dataset.tags.split('|').indexOf(tag)<0})}
function chips(){var c={};all.forEach(function(m){(m.tags||[]).forEach(function(t){c[t.name]=(c[t.name]||0)+1})});
var top=Object.keys(c).sort(function(a,b){return c[b]-c[a]}).slice(0,8);if(!top.length)return;
ch.innerHTML=['all'].concat(top).map(function(t){return '<button type="button" class="bl-chip" aria-pressed="'+(t===tag)+'" data-t="'+esc(t)+'">'+(t==='all'?'All':esc(t))+'</button>'}).join('');ch.hidden=false}
ch.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;tag=b.dataset.t;[].forEach.call(ch.children,function(x){x.setAttribute('aria-pressed',x===b)});filt()});
g.addEventListener('click',function(e){var b=e.target.closest('.mx-card');if(!b)return;[].forEach.call(g.querySelectorAll('.mx-card.on'),function(x){x.classList.remove('on')});b.classList.add('on');
fr.src='https://player-widget.mixcloud.com/widget/iframe/?hide_cover=1&mini=1&autoplay=1&feed='+encodeURIComponent(b.dataset.key);nt.textContent=b.dataset.name;bar.hidden=false;d.body.classList.add('mx-playing');
if(window.goatcounter&&goatcounter.count)goatcounter.count({path:'mix-play:'+b.dataset.key,title:b.dataset.name,event:true})});
d.getElementById('mx-close').addEventListener('click',function(){fr.src='about:blank';bar.hidden=true;d.body.classList.remove('mx-playing');[].forEach.call(g.querySelectorAll('.mx-card.on'),function(x){x.classList.remove('on')})});
function load(url){fetch(url).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){all=all.concat(j.data||[]);if(j.paging&&j.paging.next&&all.length<500)return load(j.paging.next);
if(!all.length)throw 0;st.textContent=all.length+' mixes';draw();chips()}).catch(function(){st.innerHTML='Mixes are taking a moment. <a href="https://www.mixcloud.com/'+U+'/">Listen on Mixcloud →</a>'})}
load('https://api.mixcloud.com/'+U+'/cloudcasts/?limit=100');})();"""%json.dumps(MIXCLOUD_USER)
mixes=f"""<div class="wrap bk hm mx">{BK_FONTS}
<section class="bk-frame mx-head"><p class="bk-label">Mixes <span class="jp">ミックス</span></p><h1>DJ mixes</h1>
<p class="mx-lede">Every mix from Mixcloud in one place. Tap a record to play it while you browse.</p>
<div class="mx-bar-top"><div class="bl-chips" id="mx-chips" role="group" aria-label="Filter by tag" hidden></div><p class="mx-status" id="mx-status" aria-live="polite">Loading mixes…</p></div></section>
<section class="bk-frame mx-body"><ul class="mx-grid" id="mx-grid"></ul>
<p class="mx-follow"><a class="btn" href="https://www.mixcloud.com/{MIXCLOUD_USER}/" target="_blank" rel="noopener">Follow on Mixcloud ↗</a></p></section></div>
<div class="mx-player" id="mx-bar" hidden><span class="mx-eq" aria-hidden="true"><i></i><i></i><i></i></span><span class="mx-now" id="mx-now"></span>
<iframe id="mx-frame" title="Mixcloud player" allow="autoplay" src="about:blank"></iframe><button type="button" class="mx-x" id="mx-close" aria-label="Close player">✕</button></div>
<script>{MX_JS}</script>"""
write("/mixes",mixes,"DJ mixes","DJ mixes by Van Paugam, streaming from Mixcloud.")
urls.append(("/mixes",""))

# ---------- buy vinyl ----------
EBAY_CAMPID="5339222122"; AMAZON_TAG="citypop-20"; CDJ="https://www.cdjapan.co.jp/aff/click.cgi/e86NDzbdSLQ/7023/A403672/"
def store_search(term):
    from urllib.parse import quote
    q=quote(term)
    return (f"https://www.ebay.com/sch/i.html?_nkw={q}&mkcid=1&mkrid=711-53200-19255-0&campid={EBAY_CAMPID}&toolid=10001&customid=vanpaugam",
            f"https://www.amazon.com/s?k={q}&tag={AMAZON_TAG}",
            CDJ+quote(f"searches?q={term}",safe=""))
eb,am,cd=store_search("japanese city pop vinyl")
buy_js = """
(function(){
  var E="%s",A="%s",C="%s";
  var enc=encodeURIComponent;
  function links(r){
    var q=((r.artist&&r.artist!=="Various Artists"?r.artist:"")+" "+r.title).trim();
    return [["eBay","https://www.ebay.com/sch/i.html?_nkw="+enc(q+" vinyl")+"&mkcid=1&mkrid=711-53200-19255-0&campid="+E+"&toolid=10001&customid=vanpaugam"],
            ["Amazon","https://www.amazon.com/s?k="+enc(q+" vinyl")+"&tag="+A],
            ["CDJapan",C+enc("searches?q="+q)]];
  }
  function card(r){
    var li=document.createElement("li"); li.className="rel";
    var cover='<span class="rs-cv">'+(r.cover?'<img src="'+r.cover+'" alt="" loading="lazy" referrerpolicy="no-referrer">':'<span class="ph"></span>')+'</span>';
    var meta=[r.label,r.catno,(r.formats||[]).filter(function(f){return !/^\\d+$/.test(f)}).slice(0,4).join(" / ")].filter(Boolean).join(" · ");
    var buy=links(r).map(function(b){return '<a href="'+b[1]+'" target="_blank" rel="sponsored noopener">'+b[0]+'</a>'}).join("");
    li.innerHTML=cover+'<div><p class="meta"><span class="tag'+(r.isReissue?'':' new')+'">'+(r.isReissue?'再発 Reissue':'新譜 New')+'</span>'+
      r.year+(r.country?" · "+r.country:"")+'</p><h3>'+esc(r.title)+'</h3><p class="who">'+esc(r.artist)+'</p>'+
      '<p class="meta">'+esc(meta)+'</p><p class="buy">'+buy+
      '</p></div>';
    return li;
  }
  function esc(t){var d=document.createElement("div");d.textContent=t==null?"":t;return d.innerHTML}
  fetch("/api/reissues").then(function(r){ if(!r.ok) throw 0; return r.json() }).then(function(d){
    var items=(d.items||[]); if(!items.length) throw 0;
    var ri=document.getElementById("ri"), nr=document.getElementById("nr");
    var a=0,b=0;
    items.forEach(function(r){ (r.isReissue?(a++,ri):(b++,nr)).appendChild(card(r)) });
    document.getElementById("ri-n").textContent=a; document.getElementById("nr-n").textContent=b;
    document.getElementById("feed").hidden=false;
    document.getElementById("feed-wait").hidden=true;
  }).catch(function(){
    document.getElementById("feed-wait").innerHTML='The release feed is taking a moment. <a href="https://citypopwiki.org/reissues" rel="noopener">See the full list on City Pop Wiki</a>.';
  });
})();
""" % (EBAY_CAMPID,AMAZON_TAG,CDJ)
def crate(o):
    # a real-looking audio waveform: drum hits every few bars decaying into a noisy body
    rnd=random.Random(o*7+3); n=44; beat=(5,6,4)[o%3]; amp=[]
    for k in range(n):
        env=0.28+0.72*math.exp(-(k%beat)/(1.6+o%2)) if k%beat else 1.0
        swell=0.75+0.25*math.sin(k/n*math.pi*(1+o%3))
        amp.append(max(.08,min(1,env*swell*(0.55+0.45*rnd.random()))))
    bars="".join(f'<i style="--h:{a**.6*100:.0f}%;--d:{rnd.uniform(.45,1.3):.2f}s;--k:{k}"></i>' for k,a in enumerate(amp))
    return f'<span class="rs-crate rs-w{o%3}" aria-hidden="true">{bars}</span>'
BINS=[(eb,"eBay","中古盤 · Used","Original Japanese pressings, obi strips intact. The deepest pool, and where most of my shelf came from.","Originals"),
      (am,"Amazon","新品 · New","Modern reissues and remasters. Fastest shipping if you want the music more than the artifact.","Reissues"),
      (cd,"CDJapan","直輸入 · From Japan","New Japanese reissues at Japanese retail, shipped from Japan. First stop for a current repress.","Represses")]
_bins="".join(f'<li><a class="rs-bin" href="{h}" target="_blank" rel="sponsored noopener">{crate(i)}<span class="rs-div">{d}</span><h3>{n}</h3><p>{x}</p><span class="rs-tag">{t} · Browse →</span></a></li>' for i,(h,n,d,x,t) in enumerate(BINS))
buyp=f"""<div class="wrap bk hm rs"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">
<section class="bk-frame rs-front"><span class="rs-kick">中古・新品レコード · Used &amp; new records</span><div class="rs-sign" aria-hidden="true"><span class="rs-tate">レコード</span><span class="rs-open">Open</span></div>
<h1>Buy vinyl</h1>
<p class="rs-lede">Where I actually dig for City Pop records, and a live wall of what has just been reissued or newly pressed, straight from the Discogs database.</p>
<ul class="rs-hours"><li>Originals</li><li>Reissues</li><li>Represses</li><li>Open 24h</li></ul></section>

<section class="bk-frame"><div class="rs-h"><p class="bk-label">The bins <span class="jp">売り場</span></p><h2>Start digging</h2></div>
<ul class="rs-bins">{_bins}</ul></section>

<section class="bk-frame rs-new"><div class="rs-h"><p class="bk-label">Just in <span class="jp">新入荷</span></p><h2>Fresh off the truck</h2><a class="rs-more" href="https://citypopwiki.org/reissues" rel="noopener">City Pop Wiki →</a></div>
<p id="feed-wait" class="meta">Loading the latest releases…</p>
<div id="feed" hidden><div class="rs-cols">
<section><h3 class="rs-col">Reissues 再発 <span>· <span id="ri-n">0</span></span></h3><ul id="ri" class="rs-list"></ul></section>
<section><h3 class="rs-col">New releases 新譜 <span>· <span id="nr-n">0</span></span></h3><ul id="nr" class="rs-list"></ul></section>
</div></div></section>

<div class="rs-receipt"><p class="rs-rh">VAN PAUGAM RECORDS<br>ありがとうございました</p>
<p>Release data from Discogs, by way of <a href="https://citypopwiki.org/reissues" rel="noopener">City Pop Wiki</a>, refreshed every few hours.
Links to eBay, Amazon and CDJapan are affiliate links: buying through them may earn a small commission at no extra cost to you.
As an Amazon Associate I earn from qualifying purchases.</p><p class="rs-rh">★ Please come again ★</p></div>
</div><script>{buy_js}</script>"""
write("/buy-vinyl",buyp,"Buy vinyl","Where to buy Japanese City Pop records — eBay, Amazon and CDJapan — plus a live feed of the latest reissues and new pressings.")
urls.append(("/buy-vinyl",""))

write("/subscribed",'<div class="wrap narrow"><div class="article-head"><h1>You are on the list</h1><div class="lede-rule"></div></div>'
      '<p class="hero-lede">Thanks for subscribing. Next dispatch when there is something worth sending.</p>'
      '<div class="btn-row" style="padding-bottom:3rem"><a class="btn" href="/">Back to the homepage</a></div></div>',
      "You are on the list","You have subscribed to the Van Paugam mailing list.")
write("/thank-you",'<div class="wrap narrow"><div class="article-head"><h1>Message sent</h1><div class="lede-rule"></div></div>'
      '<p class="hero-lede">Thanks — it landed. I answer booking enquiries within a few days.</p>'
      '<div class="btn-row" style="padding-bottom:3rem"><a class="btn" href="/">Back to the homepage</a></div></div>',
      "Message sent","Your message has been sent.")

# ---------- media kit ----------
os.makedirs(os.path.join(OUT,"media-kit"),exist_ok=True)
for asset in ("index.html","van-paugam-media-kit.pdf"):
    shutil.copy(os.path.join(os.path.dirname(SRC),"media-kit",asset),os.path.join(OUT,"media-kit",asset))
urls.append(("/media-kit/",""))

# ---------- assets ----------
shutil.copy(CSS,os.path.join(OUT,"style.css"))
shutil.copy(os.path.join(os.path.dirname(CSS),"fox.js"),os.path.join(OUT,"fox.js"))
for _rf in ("retro.css","retro.js"): shutil.copy(os.path.join(os.path.dirname(CSS),_rf),os.path.join(OUT,_rf))
# 404 "no signal" page (Netlify serves /404.html for missing URLs)
_404=head("/404","Page not found","This page is off the air.",None,None)
_404=re.sub(r'<link rel="canonical"[^>]*>','<meta name="robots" content="noindex">',_404)
_404+=('<div class="wrap vp-404"><div class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>'
 '<p class="code">ERROR 404 · NO SIGNAL</p><h1>This channel is off the air.</h1>'
 '<p>The page you tuned to has moved or never aired. Try one of these, or press <kbd>/</kbd> to jump anywhere.</p>'
 '<nav aria-label="Suggested pages"><a class="btn" href="/blog">Writing</a><a class="btn btn-ghost" href="/somehow-city-pop-book">The book</a>'
 '<a class="btn btn-ghost" href="/mixes">DJ mixes</a><a class="btn btn-ghost" href="/contact">Booking</a><a class="btn btn-ghost" href="/">Home</a></nav></div>')
open(os.path.join(OUT,"404.html"),"w",encoding="utf-8").write(ren_img(_404+FOOT))
open(os.path.join(OUT,"sitemap.xml"),"w").write(
  '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  +"".join(f"  <url><loc>{SITE}{u}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>\n" for u,d in sorted(set(urls)))
  +"</urlset>\n")
open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
extra=[("/home","/"),("/contact-1","/contact"),("/blog-1","/blog"),("/new","/latest-news"),("/city-pop-blog","/blog"),("/new-page-1","/"),("/member-site-homepage-1","/")]
extra+=[("/blog/what-happened-to-takako-mamiya","/blog"),("/memoirs-of-a-gaijin","/blog/memoirs-of-a-gaijin")]
extra.append(("/blog/rare-city-pop-vinyl-repress","/blog/tatsuro-yamashita-vinyl-repress-pre-order"))
open(os.path.join(OUT,"_headers"),"w").write(
  "/img/*\n  Cache-Control: public, max-age=31536000, immutable\n\n"
  "/style.css\n  Cache-Control: public, max-age=3600\n\n"
  "/retro.css\n  Cache-Control: public, max-age=3600\n\n"
  "/retro.js\n  Cache-Control: public, max-age=3600\n\n"
  "/*\n  X-Content-Type-Options: nosniff\n")
open(os.path.join(OUT,"_redirects"),"w").write(
  "# /api/reissues is served by netlify/functions/reissues.mjs\n"
  "# Squarespace -> static. 301 keeps Google rankings.\n"
  "# Old Squarespace podcast feed -> Anchor/Spotify feed\n"
  "https://www.vanpaugam.com/podcast  format=rss  https://anchor.fm/s/1189a2180/podcast/rss  301!\n"
  "/podcast  format=rss  https://anchor.fm/s/1189a2180/podcast/rss  301!\n"
  "https://www.vanpaugam.com/*  https://vanpaugam.com/:splat  301!\n"
  +"".join(f"{a}  {b}  301\n" for a,b in redirects+extra if a!=b)
  +"# Serve generated blog pages directly without directory slash redirects.\n"
  +"/blog  /blog/index.html  200!\n"
  +"/blog/*  /blog/:splat/index.html  200!\n")
# ---------- Mayonaka Hour players on every page that mentions an episode's artist ----------
POD_ARTISTS={"/podcast/2020/9/27/-city-pop-podcast-the-king-of-city-pop":r"Tatsuro|山下達郎",
  "/podcast/2020/10/26/-city-pop-podcast-mariya-takeuchi":r"Mariya|竹内まりや",
  "/podcast/city-pop-podcast-miki-matsubara":r"Miki Matsubara|Matsubara Miki|松原みき",
  "/podcast/city-pop-podcast-toshiki-kadomatsu":r"Kadomatsu|角松敏生",
  "/podcast/city-pop-podcast-momoko-kikuchi":r"Momoko Kikuchi|Kikuchi Momoko|菊池桃子",
  "/podcast/city-pop-podcast-hideki-saijo":r"Hideki Saij|Saij[oō] Hideki|西城秀樹"}
_eps={l:(t,th) for d,l,t,x,th in cols.get("/podcast",[])}
for path,body in WRITTEN.items():
    if path in ("/",*names) or path.startswith("/podcast"): continue
    if path in ARTIST_FEATURE or path in FEATURE_EP:
        l=FEATURE_EP.get(path) or ARTIST_FEATURE[path][3]; t,th=_eps[l]; tt=html.escape(short(t)); who=html.escape(short(t).split(": ",1)[-1])
        if AR_LANG.get(path,("en",))[0]=="ja": sub,lbl,more=f"{ARTIST_FEATURE[path][0]}の人生と音楽を、ポッドキャストで（英語）。",'今すぐ聴く <span class="jp">Listen</span>',"全エピソード →"
        else: sub,lbl,more=f"The full story of {who}, told on the podcast.",'Listen now <span class="jp">再生</span>',"All episodes →"
        ft=('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&family=Space+Grotesk:wght@500;700&family=Space+Mono&display=swap">' if path in FEATURE_EP else "")+(f'<section class="bl-item pf" aria-label="Podcast episode"><div class="pf-art"><span class="pf-disc" aria-hidden="true"></span><img src="{th}" alt="" loading="lazy"></div>'
            f'<div class="pf-txt"><p class="pf-kick"><span class="pf-dot" aria-hidden="true"></span>Mayonaka Hour · 真夜中アワー</p><h2>{tt}</h2>'
            f'<p class="pf-sub">{sub}</p>'
            f'<div class="pd-player pf-player"><button type="button" class="pd-play pf-play" data-ep="{LISTEN[l]}" data-t="{tt}" data-h="232"><span class="pd-ic" aria-hidden="true">▶</span>'
            f'<span>{lbl}</span><span class="pd-eq" aria-hidden="true"><i></i><i></i><i></i><i></i></span></button></div>'
            f'<a class="pf-more" href="{pod_href(l)}">{more}</a></div></section>')
        f=os.path.join(OUT,path.strip("/"),"index.html"); h=open(f,encoding="utf-8").read()
        open(f,"w",encoding="utf-8").write(h.replace("<!--pdfeat-->",ren_img(ft),1).replace("</main>",f"<script>{PD_JS}</script></main>",1))
        continue
    txt=re.sub(r"<[^>]+>"," ",re.sub(r"<(script|style)\b.*?</\1>","",body,flags=re.S))
    hits=sorted(((len(re.findall(rx,txt,re.I)),l) for l,rx in POD_ARTISTS.items() if l in _eps),reverse=True)
    hits=[l for n,l in hits if n]
    if not hits: continue
    rows=""
    for l in hits:
        t,th=_eps[l]; tt=html.escape(short(t))
        im=f'<img src="{th}" alt="" loading="lazy">' if th else '<span class="bl-ph"></span>'
        rows+=(f'<li class="pd-ep"><div class="pd-top"><span class="pd-cv">{im}</span><div class="pd-txt"><span class="bl-meta">Mayonaka Hour · 真夜中アワー</span>'
               f'<h3><a href="{pod_href(l)}">{tt}</a></h3></div></div><div class="pd-player"><button type="button" class="pd-play" data-ep="{LISTEN[l]}" data-t="{tt}">'
               f'<span class="pd-ic" aria-hidden="true">▶</span><span>Play here <span class="jp">再生</span></span><span class="pd-eq" aria-hidden="true"><i></i><i></i><i></i><i></i></span></button></div></li>')
    blk=(f'<div class="wrap narrow"><aside class="bk hm pe" aria-label="Podcast episodes"><p class="bk-label">Listen <span class="jp">番組</span></p>'
         f'<h2>Hear more on Mayonaka Hour</h2><ul class="pe-list">{rows}</ul></aside></div><script>{PD_JS}</script>')
    f=os.path.join(OUT,path.strip("/"),"index.html"); h=open(f,encoding="utf-8").read()
    open(f,"w",encoding="utf-8").write(h.replace("</main>",ren_img(blk)+"</main>",1))
missing=[u for u in images.values() if not os.path.exists(os.path.join(OUT,RENAMES.get(u,u).lstrip("/")))]
print(len(urls),"pages,",len(images),"images referenced,",len(missing),"missing images")
# ---------- Engagement pass (15 Nov 2026): favicon, analytics, book CTAs in posts / homepage / podcast ----------
GC_CODE="vanpaugam"  # GoatCounter site code (https://<code>.goatcounter.com); empty = no tracker
import shutil, glob
for _f in ("favicon.ico","apple-touch-icon.png"):
    shutil.copy(os.path.join(os.path.dirname(__file__),_f),os.path.join(OUT,_f))
shutil.copy(os.path.join(os.path.dirname(__file__),"apple-touch-icon.png"),os.path.join(OUT,"apple-touch-icon-precomposed.png"))
_ICON='<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'
_GC=(f'<script data-goatcounter="https://{GC_CODE}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
     '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href*=\'kickstarter.com\']");'
     'if(!a||!window.goatcounter||!goatcounter.count)return;var m=a.href.match(/ref=(vp_[\\w-]+)/);'
     'goatcounter.count({path:"ks-click-"+(m?m[1]:"other"),title:"Kickstarter click",event:true})});</script>') if GC_CODE else ""
def _card(src,cls=""):
    return (f'<aside class="bkin{cls}" aria-label="The book"><img src="/img/book/promo.webp" alt="" width="400" height="279" loading="lazy">'
            f'<div><p class="bkin-k">● Live on Kickstarter · ends Dec 11</p><p class="bkin-t"><a href="/somehow-city-pop-book">Somehow, City Pop</a></p>'
            f'<p class="bkin-s">Van\'s book: 102 Japanese records, 1975–1990, with photographs. 150 numbered First Edition copies.</p>'
            f'<a class="bkin-cta" href="{ks(src)}" target="_blank" rel="noopener">Back it on Kickstarter ↗</a></div></aside>')
for _f in glob.glob(os.path.join(OUT,"**","index.html"),recursive=True)+[os.path.join(OUT,"index.html")]:
    try: _h=open(_f,encoding="utf-8").read()
    except OSError: continue
    if "</head>" not in _h or 'rel="icon"' in _h: continue
    _rel=os.path.relpath(_f,OUT).replace(os.sep,"/")
    if _rel.startswith(("_build/","netlify/","node_modules/",".")): continue
    _h=_h.replace("</head>",_ICON+"</head>",1)
    if _GC: _h=_h.replace("</body>",_GC+"</body>",1)
    if _rel=="index.html":  # homepage: book strip in the first screen
        _h=_h.replace('<main id="main">','<main id="main"><a class="bkbar" href="'+ks("home-bar")+'" target="_blank" rel="noopener"><span class="bkbar-dot" aria-hidden="true">●</span> <b>Somehow, City Pop</b> — Only 8 copies left, until Dec 25. Just $220 from the Tokyo launch party. <u>Back it ↗</u></a>',1)
    elif _rel.startswith("blog/") and _rel!="blog/index.html" and re.search(r'class="[^"]*\b(ar-body|ap-body|tt)\b',_h):  # posts: card after the 3rd paragraph
        _i=re.search(r'class="[^"]*\b(ar-body|ap-body|tt)\b',_h).start(); _n=0
        for _m in re.finditer(r"</p>",_h[_i:]):
            _n+=1
            if _n==3:
                _p=_i+_m.end(); _h=_h[:_p]+_card("post-"+_rel.split("/")[-2][:40])+_h[_p:]; break
    elif _rel=="podcast/index.html":  # every episode card gets a book line
        def _ep(m):
            li=m.group(0); k=li.rfind("</div>")
            return li[:k]+'<p class="bkin-ep">📖 New from Van: <a href="'+ks("podcast-ep")+'" target="_blank" rel="noopener">Somehow, City Pop, the book, is live on Kickstarter ↗</a></p>'+li[k:] if k>0 else li
        _h=re.sub(r'<li class="[^"]*\bpd-ep\b[^"]*".*?</li>',_ep,_h,flags=re.S)
    open(_f,"w",encoding="utf-8").write(_h)
