# -*- coding: utf-8 -*-
# landmark-xian: sync manifest.json for public/models/landmarks/xian from GLBs on disk.
# Canonical slugs (world-core/world recipe) + aliases; keeps metadata recorded by build scripts (matched by bytes/slug).
# Run: python tools/blender/landmarks/xa_manifest_sync.py
import os, json, hashlib
ROOT = r'C:\code\driver'
OUT = os.path.join(ROOT, 'public', 'models', 'landmarks', 'xian')
CANON = [
    ('xa_yongningmen', ['xa_citywall']),
    ('xa_dayanta', ['xa_giant_pagoda']),
    ('xa_zhonglou', ['xa_bell_drum_tower']),
    ('xa_gulou', ['xa_drum_tower']),
    ('xa_huiminjie', ['xa_muslim_street']),
    ('xa_bingmayong', ['xa_terracotta']),
    ('xa_datangu', ['xa_tang_street']),
]
mp = os.path.join(OUT, 'manifest.json')
old = json.load(open(mp, encoding='utf-8')) if os.path.exists(mp) else {}
items = old.get('landmarks', []) if isinstance(old, dict) else []
# metadata lookup by file basename and by bytes hash
byname = {}
for it in items:
    byname.setdefault(os.path.basename(it.get('file', '')), it)
byhash = {}
for it in items:
    try:
        h = hashlib.md5(open(os.path.join(ROOT, it['file']), 'rb').read()).hexdigest()
    except Exception:
        continue
    byhash.setdefault(h, it)
out = []
for canon, aliases in CANON:
    fn = canon + '.glb'; fp = os.path.join(OUT, fn)
    if not os.path.exists(fp): continue
    h = hashlib.md5(open(fp, 'rb').read()).hexdigest()
    base = byname.get(fn) or next((byname.get(a + '.glb') for a in aliases if a + '.glb' in byname), None) or byhash.get(h)
    if base is None:
        print('WARN no metadata for', canon); continue
    present_aliases = [a for a in aliases if os.path.exists(os.path.join(OUT, a + '.glb'))]
    rec = dict(base)
    rec.update(file='public/models/landmarks/xian/' + fn, key='landmark/xian/' + canon, slug=canon, aliases=present_aliases,
               previews=['previews/%s_%s.png' % (canon, v) for v in ('front', 'f34', 'night') if os.path.exists(os.path.join(OUT, 'previews', '%s_%s.png' % (canon, v)))])
    # also keep alias previews path when canonical previews absent
    if len(rec['previews']) < 3:
        pv = base.get('previews') or []
        rec['previews'] = pv
    rec['bytes'] = os.path.getsize(fp)
    out.append(rec)
# any other GLBs not covered (keep named by slug)
covered = {r['slug'] for r in out}
for f in sorted(os.listdir(OUT)):
    if f.endswith('.glb') and f[:-4] not in covered and f[:-4] not in [a for _, al in CANON for a in al]:
        base = byname.get(f)
        if base: out.append(base)
json.dump(dict(city='xian', generator='tools/blender/landmarks/xa_*.py', manifest_sync='tools/blender/landmarks/xa_manifest_sync.py', landmarks=out), open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in out:
    print('MANIFEST', r['slug'], r['file'].split('/')[-1], 'bbox', r['bbox_m'], 'tris', r['tris'], 'MB', round(r['bytes'] / 1e6, 2), 'aliases', r.get('aliases'))
