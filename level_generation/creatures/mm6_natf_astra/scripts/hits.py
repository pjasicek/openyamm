"""Lists the frames with crossings from contact.csv: hits.py <csv>"""
import csv, sys
for r in csv.DictReader(open(sys.argv[1])):
    q = {k: int(float(v)) for k, v in r.items() if k.endswith('_x') and float(v)}
    if q: print(r['clip'], r['frame'], q, 'Rhead', r['Rhead'], 'Lhead', r['Lhead'], 'props', r['props'])
