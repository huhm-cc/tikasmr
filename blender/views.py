"""print the default camera angle of every item, used by tools/pack.mjs"""
import json, squish, crispy, asmr
o = {}
for i, it in enumerate(squish.ITEMS, 1): o[f'squish-{i:03d}'] = [it[4], it[5]]
for i, it in enumerate(crispy.ITEMS, 1): o[f'crispy-{i:03d}'] = [it[3], it[2]]
for i, it in enumerate(asmr.ITEMS, 1): o[f'asmr-{i:03d}'] = [it[6], it[5]]
json.dump(o, open('../build/views.json', 'w'))
