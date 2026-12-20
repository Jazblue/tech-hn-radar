import json, urllib.request, urllib.parse

CUTOFF = 1797346886  # 72h
BASE = "https://hn.algolia.com/api/v1/search"

def fetch(query, hit_page=20):
    params = {"tags":"story","query":query,"numericFilters":f"created_at_i>{CUTOFF}","hitsPerPage":str(hit_page)}
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

seen={}
queries=["AWS","HashiCorp","data center","Azure","outage","BGP","RPKI","Docker","DevOps","incident"]
for q in queries:
    data=fetch(q)
    for h in data.get("hits",[]):
        oid=h["objectID"]
        rec={"objectID":oid,"title":h.get("title"),"url":h.get("url"),
             "points":h.get("points"),"num_comments":h.get("num_comments"),
             "created_at":h.get("created_at"),"matched_query":q}
        if oid in seen: seen[oid]["matched_query"]+=","+q
        else: seen[oid]=rec

print("BATCH3 distinct:",len(seen))
c=sorted(seen.values(),key=lambda x:(x.get("points") or 0),reverse=True)
print("="*80)
for x in c[:40]:
    print(f"[{x.get('points')}pts/{x.get('num_comments')}c] ({x['matched_query']}) id={x['objectID']} {x['created_at']}")
    print(f"    {x['title']}")
    print(f"    url={x['url']}")
