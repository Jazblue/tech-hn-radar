import json, urllib.request, urllib.parse

CUTOFF = 1797346886  # 72h
BASE = "https://hn.algolia.com/api/v1/search"

def fetch(query, hit_page=30, use_points=False, cutoff=None):
    params = {"tags": "story", "hitsPerPage": str(hit_page)}
    if query:
        params["query"] = query
    if cutoff:
        params["numericFilters"] = f"created_at_i>{cutoff}"
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode()), url

seen = {}
queries = ["EC2","outage","incident","vulnerability","Terraform","Docker","Kubernetes","GitHub","cloud","security"]
for q in queries:
    data, url = fetch(q, hit_page=30, cutoff=CUTOFF)
    for h in data.get("hits", []):
        oid = h["objectID"]
        rec = {"objectID":oid,"title":h.get("title"),"url":h.get("url"),
               "points":h.get("points"),"num_comments":h.get("num_comments"),
               "created_at":h.get("created_at"),"created_at_i":h.get("created_at_i"),
               "matched_query":q}
        if oid in seen:
            seen[oid]["matched_query"] += "," + q
        else:
            seen[oid] = rec

print("BATCH2 distinct:", len(seen))
cands = sorted(seen.values(), key=lambda x:(x.get("points") or 0), reverse=True)
print("="*80)
for c in cands[:45]:
    print(f"[{c.get('points')}pts/{c.get('num_comments')}c] ({c['matched_query']}) id={c['objectID']} {c['created_at']}")
    print(f"    {c['title']}")
    print(f"    url={c['url']}")
