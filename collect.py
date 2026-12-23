"""유튜브 채널 공개 숫자 모으기 (로그인·API 키 없음) -> data.json"""
import json, time, re, urllib.request, datetime, xml.etree.ElementTree as ET
CH = [
 ("MR. BUILDY","UCAYw5iY2xZmx51qYQ0c-ygQ"),
 ("보는 수학","UCwYitOHBpLSvWj8EY7gQh-g"),
 ("Bounce of Nations","UCA0GP12VvZXhca71Ub_0iWA"),
 ("알파벳부터 영어","UCzGNRJD4u2oru7V0XNHl_4g"),
 ("히라가나부터 일본어","UCajSFnXSxLxaGXtyEvVsW7g"),
 ("BLORP","UCuQ1Jby9XVYpF6icuUbW0xA"),
 ("LOOK AGAIN","UCZlVsbPSzBhbPVHbYtAE9rQ"),
 ("그냥 보통 날","UCnFZvO7avZtBYlpgPJdoM-A"),
 ("Shift Pets","UC94YVhokploEf6nCdD7yozg"),
 ("댓글 안 달아도 됨","UC26Y2lqedjqFs1bgjLbKnZA"),
]
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36","Cookie":"SOCS=CAI; CONSENT=YES+","Accept-Language":"en-US,en"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read().decode("utf-8","ignore")
def num(s):
    s=s.replace(",","").replace(" thousand","K").replace(" million","M").replace(" billion","B");m=re.match(r"([\d.]+)([KMB]?)",s)
    return round(float(m[1])*{"":1,"K":1e3,"M":1e6,"B":1e9}[m[2]]) if m else None
def dec(x):
    try: return json.loads('"'+x+'"')
    except Exception: return x
def uploads(cid):
    """전체 공개 영상 목록(업로드 재생목록, 최대 100개) -> 영상 수와 각 조회수"""
    h=get(f"https://www.youtube.com/playlist?list=UU{cid[2:]}")
    res=[]
    for ch in h.split('"lockupViewModel":')[1:]:
        v=re.search(r'"contentId":"([\w-]{11})"',ch); t=re.search(r'"title":\{"content":"((?:[^"\\]|\\.)*)"',ch)
        w=re.search(r'"accessibilityLabel":"([\d.,]+(?:[KMB]| thousand| million| billion)?|No) views?"',ch)
        if v and t: res.append({"t":dec(t[1]),"v":v[1],"views":(num(w[1]) or 0) if w else 0,"at":None})
    for ch in h.split('"shortsLockupViewModel":')[1:]:  # 쇼츠만 있는 채널은 이 모양
        v=re.search(r'"videoId":"([\w-]{11})"',ch); t=re.search(r'"primaryText":\{"content":"((?:[^"\\]|\\.)*)"',ch)
        w=re.search(r'"content":"([\d.,]+(?:[KMB]| thousand| million| billion)?|No) views?"',ch)
        if v and t: res.append({"t":dec(t[1]),"v":v[1],"views":(num(w[1]) or 0) if w else 0,"at":None})
    m=re.search(r'"numVideosText":\{"runs":\[\{"text":"([\d,]+)"',h)
    return res,(num(m[1]) if m else None)
def exact(v):
    """영상 페이지: 반올림 안 된 정확한 조회수·좋아요"""
    h=get(f"https://www.youtube.com/watch?v={v}")
    a=re.search(r'"viewCount":"(\d+)"',h); b=re.search(r'"likeCount":"(\d+)"',h)
    lk=int(b[1]) if b else None
    if lk is None:
        c=re.search(r'along with ([\d,]+) other',h)
        if c: lk=int(c[1].replace(",",""))+1
    return (int(a[1]) if a else None),lk
def tabs(cid):
    """RSS가 막힐 때: 쇼츠·동영상 탭에서 영상과 조회수 읽기"""
    res=[]
    for ch in get(f"https://www.youtube.com/channel/{cid}/shorts").split('"shortsLockupViewModel":')[1:]:
        v=re.search(r'"videoId":"([\w-]{11})"',ch); a=re.search(r'"accessibilityText":"(.*?), ([\d.,]+(?:[KMB]| thousand| million| billion)?|No) views? - play Short"',ch)
        if v and a: res.append({"t":dec(a[1]),"v":v[1],"views":num(a[2]) or 0,"at":None})
    for ch in get(f"https://www.youtube.com/channel/{cid}/videos").split('"lockupViewModel":')[1:]:
        v=re.search(r'"contentId":"([\w-]{11})"',ch); t=re.search(r'"title":\{"content":"((?:[^"\\]|\\.)*)"',ch); w=re.search(r'"accessibilityLabel":"([\d.,]+(?:[KMB]| thousand| million| billion)?|No) views?"',ch)
        if v and t: res.append({"t":dec(t[1]),"v":v[1],"views":(num(w[1]) or 0) if w else 0,"at":None})
    seen=set(); return [x for x in res if not (x["v"] in seen or seen.add(x["v"]))][:15]
ns={"a":"http://www.w3.org/2005/Atom","m":"http://search.yahoo.com/mrss/","yt":"http://www.youtube.com/xml/schemas/2015"}
import os
try: prev={c["id"]:c for c in json.load(open("data.json"))["channels"]}
except Exception: prev={}
out=[]
try: studio=json.load(open("studio.json"))  # 댓글·공유: 하루 한 번 Studio에서 읽어 둔 숫자
except Exception: studio={}
for name,cid in CH:
    d={"name":name,"id":cid,"subs":None,"videos":None,"recent":[]}
    try:
        h=get(f"https://www.youtube.com/channel/{cid}")
        m=re.search(r'"(?:text|content)":"([\d.,]+[KMB]?) subscribers?"',h); d["subs"]=num(m[1]) if m else None
        if d["subs"] is None:
            m=re.search(r'"accessibilityLabel":"([\d.,]+[KMB]?) subscribers?',h); d["subs"]=num(m[1]) if m else None
        m=re.search(r'"(?:text|content)":"([\d.,]+[KMB]?) videos?"',h); d["videos"]=num(m[1]) if m else None
        if d["videos"] is None:
            m=re.search(r'subscribers?, ([\d.,]+[KMB]?) videos?"',h) or re.search(r'"accessibilityLabel":"([\d.,]+[KMB]?) videos?"',h); d["videos"]=num(m[1]) if m else None
        if d["subs"] is None and '"channelMetadataRenderer"' in h: d["subs"]=0
        try:  # 채널 이름은 유튜브에서 바로 (이름 바꿔도 자동 반영). 한국어로 받아야 번역 이름(Seeing Math 등)이 안 나옴
            hk=urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/channel/{cid}?hl=ko",headers={**UA,"Accept-Language":"ko-KR,ko"}),timeout=20).read().decode("utf-8","ignore")
            m=re.search(r'<meta property="og:title" content="([^"]+)"',hk)
            if m: d["name"]=__import__("html").unescape(m[1]).strip() or name
        except Exception: pass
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
              "views":int(st.get("views")) if st is not None else 0,"at":e.find("a:published",ns).text,
              "likes":int(e.find("m:group/m:community/m:starRating",ns).get("count")) if e.find("m:group/m:community/m:starRating",ns) is not None else None,
              "exact":st is not None})
    except Exception as e: d["err2"]=str(e)
    try:  # RSS + 쇼츠·동영상 탭 합치기 (한쪽이 막혀도 채워짐)
        got={x["v"]:x for x in d["recent"]}
        for x in tabs(cid):
            if x["v"] in got: got[x["v"]]["views"]=max(got[x["v"]]["views"],x["views"])
            else: got[x["v"]]=x
        d["recent"]=list(got.values()); d.pop("err2",None)
    except Exception as e: d["err3"]=str(e)
    old=prev.get(cid,{})
    if "err" in d:
        for k in ("subs","videos","avatar"): d[k]=old.get(k)
    if "err2" in d or not d["recent"]:
        if old.get("recent"): d["recent"]=old["recent"]
    try:  # 전체 공개 영상 다 합치기 (정보 페이지 숫자는 며칠 늦게 바뀌어서 안 씀)
        allv,cnt=uploads(cid)
        got={x["v"]:x for x in d["recent"]}
        for x in allv:
            if x["v"] in got: got[x["v"]]["views"]=max(got[x["v"]]["views"],x["views"])
            else: got[x["v"]]=x
        if allv: d["recent"]=list(got.values()); d["latest"]=[x["v"] for x in allv[:3]]  # 업로드 목록은 최신이 맨 앞
        if cnt is not None: d["videos"]=cnt
    except Exception as e: d["err4"]=str(e)
    if not d.get("latest"):  # 목록을 못 읽으면 RSS 날짜로, 그것도 없으면 지난 값
        dated=sorted([x for x in d["recent"] if x.get("at")],key=lambda x:x["at"],reverse=True)
        d["latest"]=[x["v"] for x in dated[:3]] or old.get("latest",[])
    if old.get("recent") and len(d["recent"])<len(old["recent"])//2:  # 이번에 덜 읽혔으면 지난 숫자 유지
        d["recent"]=old["recent"]
    from concurrent.futures import ThreadPoolExecutor
    oldv={x["v"]:x for x in old.get("recent",[])}
    dbg={"watch":0,"rss":sum(1 for x in d["recent"] if x.get("exact")),"miss":0,"why":""}
    def fill(x):
        o_=oldv.get(x["v"],{})
        vw=lk=None
        for k in range(2):  # 한 번 더 시도
            try: vw,lk=exact(x["v"])
            except Exception as e: dbg["why"]=str(e)[:60]
            if vw is not None and lk is not None: break
            time.sleep(2)
        if vw is not None and o_.get("exact"): vw=max(vw,o_["views"])  # 조회수·좋아요는 줄지 않음
        # 좋아요는 취소될 수 있음 → 영상 페이지에서 읽은 진짜 숫자면 줄어도 그대로 씀 (못 읽었을 때만 예전 숫자)
        o=oldv.get(x["v"],{})
        if vw is not None: x["views"]=vw; x["exact"]=True; dbg["watch"]+=1
        elif x.get("exact"): pass  # RSS 숫자가 정확함
        elif o.get("exact"): x["views"]=max(x["views"],o["views"]); x["exact"]=True
        else: dbg["miss"]+=1
        cands=[v for v in (lk,x.get("likes"),o.get("likes")) if v is not None]
        x["likes"]=lk if lk is not None else (x.get("likes") if x.get("likes") is not None else max(cands or [0]))
    with ThreadPoolExecutor(3) as ex: list(ex.map(fill,d["recent"]))
    d["dbg"]=dbg
    d["recentViews"]=sum(x["views"] for x in d["recent"])
    d["totalViews"]=d["recentViews"]
    d["likes"]=sum(x.get("likes") or 0 for x in d["recent"])
    st=studio.get(cid,{}); d["comments"]=st.get("comments"); d["shares"]=st.get("shares")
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
# 다른 채널의 SNS (social.json 안 "blorp": {"instagram":숫자,"tiktok":숫자})
EXTRA={"UCuQ1Jby9XVYpF6icuUbW0xA":("blorp",[
 {"p":"instagram","url":"https://www.instagram.com/blorpwtf/"},
 {"p":"tiktok","url":"https://www.tiktok.com/@blorpwtf"}])}
for d in out:
    if d["id"] in EXTRA:
        k,lst=EXTRA[d["id"]]; sv=saved.get(k,{})
        d["social"]=[dict(x,followers=sv.get(x["p"])) for x in lst]
json.dump({"social":SOCIAL,"socialAt":socialAt,"updated":datetime.datetime.now(datetime.timezone.utc).isoformat(),"channels":out},
          open("data.json","w"),ensure_ascii=False)
for d in out: print(d["name"],d["subs"],d["videos"],len(d["recent"]),d["recentViews"],d.get("err",""),d.get("err2",""))
