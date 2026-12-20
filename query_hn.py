import json, urllib.request, urllib.parse

CUTOFF = 1797346886  # 72h before now
BASE = "https://hn.algolia.com/api/v1/search"
QUERIES = ["AWS", "cloud", "DevOps", "security", "Kubernetes", "developer", "career"]

def fetch(query, hit_page=20):
    params = {
        "tags": "story",
        "query": query,
        "numericFilters": f"created_at_i>{CUTOFF}",
        "hitsPerPage": str(hit_page),
    }
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode()), url

seen = {}
all_queries = []
for q in QUERIES:
    data, url = fetch(q)
    all_queries.append({"query": q, "url": url, "nbHits": data.get("nbHits")})
    for h in data.get("hits", []):
        oid = h["objectID"]
        rec = {
            "objectID": oid,
            "title": h.get("title"),
            "url": h.get("url"),
            "points": h.get("points"),
            "num_comments": h.get("num_comments"),
            "created_at": h.get("created_at"),
            "created_at_i": h.get("created_at_i"),
            "matched_query": q,
        }
        if oid not in seen:
            seen[oid] = rec
        else:
            seen[oid]["matched_query"] += "," + q

cands = sorted(seen.values(), key=lambda x: (x.get("points") or 0), reverse=True)
print("TOTAL QUERIES:", len(QUERIES))
print("DISTINCT CANDIDATES:", len(seen))
print("="*80)
for c in cands[:40]:
    pts = c.get("points")
    nc = c.get("num_comments")
    print(f"[{pts}pts/{nc}c] ({c['matched_query']}) id={c['objectID']}  {c['created_at']}")
    print(f"    {c['title']}")
    print(f"    url={c['url']}")
