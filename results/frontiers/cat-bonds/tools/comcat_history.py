"""Extract the revision history of a USGS ComCat event (origin + moment-tensor products)
from a detail GeoJSON fetched with includesuperseded=true.  Usage: comcat_history.py FILE"""
import json, sys, datetime as dt
d = json.load(open(sys.argv[1]))
prods = d['properties']['products']
rows = []
for kind in ('origin', 'moment-tensor', 'phase-data'):
    for p in prods.get(kind, []):
        pr = p.get('properties', {})
        t = dt.datetime.fromtimestamp(p['updateTime']/1000, dt.timezone.utc)
        rows.append((t, kind, p.get('source'), p.get('status'),
                     pr.get('magnitude') or pr.get('derived-magnitude'),
                     pr.get('magnitude-type') or pr.get('derived-magnitude-type'),
                     pr.get('latitude') or pr.get('derived-latitude'),
                     pr.get('longitude') or pr.get('derived-longitude'),
                     pr.get('depth') or pr.get('derived-depth'),
                     pr.get('eventtime')))
rows.sort()
for r in rows:
    print(r[0].strftime('%Y-%m-%dT%H:%M:%SZ'), *r[1:], sep='\t')
