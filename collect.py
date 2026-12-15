"""유튜브 채널 공개 숫자 모으기 (로그인·API 키 없음) -> data.json"""
import json, re, urllib.request, datetime, xml.etree.ElementTree as ET
CH = [
 ("MR. BUILDY","UCAYw5iY2xZmx51qYQ0c-ygQ"),
 ("보는 수학","UCwYitOHBpLSvWj8EY7gQh-g"),
 ("Bounce of Nations","UCA0GP12VvZXhca71Ub_0iWA"),
 ("알파벳부터 영어","UCzGNRJD4u2oru7V0XNHl_4g"),
 ("히라가나부터 일본어","UCajSFnXSxLxaGXtyEvVsW7g"),
 ("BLORP","UCuQ1Jby9XVYpF6icuUbW0xA"),
 ("LOOK AGAIN","UCZlVsbPSzBhbPVHbYtAE9rQ"),
]
UA={"User-Agent":"Mozilla/5.0","Accept-Language":"en-US,en"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read().decode("utf-8","ignore")
def num(s):
    s=s.replace(",","");m=re.match(r"([\d.]+)([KMB]?)",s)
    return round(float(m[1])*{"":1,"K":1e3,"M":1e6,"B":1e9}[m[2]]) if m else None
ns={"a":"http://www.w3.org/2005/Atom","m":"http://search.yahoo.com/mrss/","yt":"http://www.youtube.com/xml/schemas/2015"}
import os
try: prev={c["id"]:c for c in json.load(open("data.json"))["channels"]}
except Exception: prev={}
out=[]
for name,cid in CH:
    d={"name":name,"id":cid,"subs":None,"videos":None,"recent":[]}
    try:
        h=get(f"https://www.youtube.com/channel/{cid}")
        m=re.search(r'"(?:text|content)":"([\d.,]+[KMB]?) subscribers?"',h); d["subs"]=num(m[1]) if m else None
        if d["subs"] is None:
            m=re.search(r'"accessibilityLabel":"([\d.,]+[KMB]?) subscribers?',h); d["subs"]=num(m[1]) if m else None
        m=re.search(r'"(?:text|content)":"([\d.,]+[KMB]?) videos?"',h); d["videos"]=num(m[1]) if m else None
        if d["videos"] is None:
            m=re.search(r'subscribers?, ([\d.,]+[KMB]?) videos?"',h); d["videos"]=num(m[1]) if m else None
        m=re.search(r'"avatar":\{"thumbnails":\[\{"url":"([^"]+)"',h); d["avatar"]=None
        if m:
            import os; os.makedirs("avatars",exist_ok=True)
            u=re.sub(r"=s\d+-","=s240-",m[1]); open(f"avatars/{cid}.jpg","wb").write(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read()); d["avatar"]=f"avatars/{cid}.jpg"
    except Exception as e: d["err"]=str(e)
    try:
        r=ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"))
        for e in r.findall("a:entry",ns):
            st=e.find("m:group/m:community/m:statistics",ns)
            d["recent"].append({"t":e.find("a:title",ns).text,"v":e.find("yt:videoId",ns).text,
              "views":int(st.get("views")) if st is not None else 0,"at":e.find("a:published",ns).text})
    except Exception as e: d["err2"]=str(e)
    old=prev.get(cid,{})
    if "err" in d:
        for k in ("subs","videos","avatar"): d[k]=old.get(k)
    if "err2" in d or not d["recent"]:
        if old.get("recent"): d["recent"]=old["recent"]
    d["recentViews"]=sum(x["views"] for x in d["recent"])
    out.append(d)
SOCIAL=[
 {"p":"instagram","url":"https://www.instagram.com/mrbuildy.official/"},
 {"p":"tiktok","url":"https://www.tiktok.com/@mrbuildy.official"},
 {"p":"threads","url":"https://www.threads.com/@mrbuildy.official"},
 {"p":"x","url":"https://x.com/mrbuildy_tv"},
 {"p":"facebook","url":"https://www.facebook.com/profile.php?id=61596901865732"},
]
import os
saved=json.load(open("social.json")) if os.path.exists("social.json") else {}
for s_ in SOCIAL: s_["followers"]=saved.get(s_["p"])
socialAt=saved.get("checked")
json.dump({"social":SOCIAL,"socialAt":socialAt,"updated":datetime.datetime.now(datetime.timezone.utc).isoformat(),"channels":out},
          open("data.json","w"),ensure_ascii=False)
for d in out: print(d["name"],d["subs"],d["videos"],len(d["recent"]),d["recentViews"],d.get("err",""),d.get("err2",""))
