import json,urllib.request,urllib.parse,time,re,sys,xml.etree.ElementTree as ET
UA={"User-Agent":"slr-search-script/1.0"}
def get(u):
    for t in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60) as r: return r.read()
        except Exception as e: time.sleep(3*(t+1))
    raise RuntimeError(u)
S2Q={
 "C1":'("cell-based architecture" | "cellular architecture" | "cell architecture" | "cell-based" ) + (cloud | microservice | microservices | "distributed system" | SaaS | multi-tenant)',
 "C2":'("shuffle sharding" | "shuffle-sharding" | "blast radius" | "bulkhead") + (cloud | microservice | microservices | multi-tenant | "distributed system")',
 "C3":'("fault isolation" | "failure isolation" | "fault domain" | "failure domain") + (cloud | microservice | microservices | multi-tenant | SaaS) + (partition | shard | cell | tenant)',
}
ARQ={
 "C1":'abs:"cell-based architecture" OR abs:"cellular architecture" OR abs:"cell-based" AND (abs:cloud OR abs:microservice OR abs:"distributed")',
 "C2":'abs:"shuffle sharding" OR abs:"blast radius" OR abs:bulkhead',
}
recs={}
for k,q in S2Q.items():
    tok=None;n=0
    while True:
        p={"query":q,"fields":"title,abstract,year,venue,externalIds,authors,publicationTypes","year":"2010-2026"}
        if tok: p["token"]=tok
        d=json.loads(get("https://api.semanticscholar.org/graph/v1/paper/search/bulk?"+urllib.parse.urlencode(p)))
        for x in d.get("data",[]):
            recs.setdefault(x["paperId"],{**x,"q":set(),"src":"S2"})["q"].add(k);n+=1
        tok=d.get("token")
        if not tok or n>=3000: break
        time.sleep(1.2)
    print(k,"S2",d.get("total"),n,file=sys.stderr)
ns={"a":"http://www.w3.org/2005/Atom"}
for k,q in ARQ.items():
    x=ET.fromstring(get("http://export.arxiv.org/api/query?"+urllib.parse.urlencode({"search_query":q,"max_results":300})))
    es=x.findall("a:entry",ns)
    for e in es:
        i=e.find("a:id",ns).text
        recs.setdefault(i,{"title":e.find("a:title",ns).text,"abstract":e.find("a:summary",ns).text,"year":e.find("a:published",ns).text[:4],"venue":"arXiv","externalIds":{"ArXiv":i},"authors":[{"name":a.find("a:name",ns).text} for a in e.findall("a:author",ns)],"q":set(),"src":"arXiv"})["q"].add(k)
    print(k,"arXiv",len(es),file=sys.stderr); time.sleep(3)
# local relevance filter: cell/isolation term in title or abstract AND computing context
cellre=re.compile(r"cell[- ]based|cellular architecture|cell architecture|\bcells?\b.*(isolat|router|partition|blast)|shuffle[- ]shard|blast radius|bulkhead|cross-cell|cell router|failure domain|fault domain",re.I|re.S)
ctx=re.compile(r"cloud|microservice|distributed system|saas|multi-tenan|kubernetes|service",re.I)
off=re.compile(r"battery|lithium|cellular network|5g|base station|radio|solar|fuel cell|biolog|tissue|tumou?r|stem cell|lte\b|wireless|vehicle|ship|cancer|protein|photovolt",re.I)
seen=set()
try:
    import csv
    for r in csv.DictReader(open("Screening_TA/TA_screening_log_All_Records.csv",encoding="utf-8-sig")): seen.add(re.sub(r"\W","",r["Title"].lower()))
except Exception as e: print("no prior",e,file=sys.stderr)
out=[]
for x in recs.values():
    t=(x.get("title") or "");a=(x.get("abstract") or "")
    ta=t+" "+a
    if not cellre.search(ta) or not ctx.search(ta) or off.search(t): continue
    out.append({"title":re.sub(r"\s+"," ",t),"year":x.get("year"),"venue":x.get("venue"),"ids":x.get("externalIds"),"authors":[y["name"] for y in (x.get("authors") or [])][:6],"abstract":re.sub(r"\s+"," ",a)[:900],"q":sorted(x["q"]),"src":x["src"],"seen_before":re.sub(r"\W","",t.lower()) in seen})
json.dump(out,open("search/cells/candidates.json","w"),indent=1)
print("raw",len(recs),"candidates",len(out),"new",sum(not o["seen_before"] for o in out),file=sys.stderr)
