# -*- coding: utf-8 -*-
# landmark-xian: fetch reference photos from reachable public sources (Trip.com CDN, travel sites, Pexels, Wikimedia mirror).
# Wikimedia upload host is blocked on this machine; Commons originals go through wsrv.nl (Special:FilePath) with retries.
# Run: python tools/blender/landmarks/xa_refs2.py
import os, subprocess, time, json
ROOT = r'C:\code\driver'
OUT = os.path.join(ROOT, 'docs', 'landmark_refs', 'xian')
os.makedirs(OUT, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
# out -> list of candidate URLs (first OK wins)
CAND = {
 'xa_citywall_ref_night.jpg': [
   'https://thumbs.dreamstime.com/b/yongningmen-gate-xian-circumvallation-night-sight-ancient-city-shaanxi-province-china-wall-chinese-largest-existing-94651329.jpg',
   'https://thumbs.dreamstime.com/b/yongning-gate-arrow-tower-ming-dynasty-city-wall-xi-china-198195002.jpg'],
 'xa_citywall_ref.jpg': [
   'https://wsrv.nl/?url=https%3A%2F%2Fcommons.wikimedia.org%2Fwiki%2FSpecial%3AFilePath%2F2023-10-07%20City%20wall%20of%20Hsi-an%20%E8%A5%BF%E5%AE%89%E5%9F%8E%E7%89%86%2001.jpg&w=1400&output=jpg',
   'https://thumbs.dreamstime.com/b/yongning-gate-arrow-tower-ming-dynasty-city-wall-xi-china-198195002.jpg'],
 'xa_citywall_ref_night2.jpg': ['https://wsrv.nl/?url=https%3A%2F%2Fcommons.wikimedia.org%2Fwiki%2FSpecial%3AFilePath%2F2023-10-10%20Yung-ning%20Gate%20%28%E6%B0%B8%E5%AF%A7%E9%96%80%29%20of%20Hsi-an%20%28%E8%A5%BF%E5%AE%89%29%2001.jpg&w=1400&output=jpg'],
 # pagoda
 'xa_giant_pagoda_ref_1.jpg': [
   'https://ak-d.tripcdn.com/images/1mi1512000tcu74goDB26_Q90.jpg?proc=source/trip',
   'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/13/Giant_Wild_Goose_Pagoda.jpg/1280px-Giant_Wild_Goose_Pagoda.jpg'],
 'xa_giant_pagoda_ref_2.jpg': ['https://ak-d.tripcdn.com/images/1mi6n12000tcu7a378D9F.jpg?proc=source/trip'],
 'xa_giant_pagoda_ref_night.jpg': ['https://wsrv.nl/?url=https%3A%2F%2Fcommons.wikimedia.org%2Fwiki%2FSpecial%3AFilePath%2FDayan%20%22Big%20Wild%20Goose%22%20Pagoda%20%289911446125%29.jpg&w=1400&output=jpg'],
 # bell / drum
 'xa_bell_drum_tower_ref.jpg': [
   'https://intotravelchina.com/upload/1/article/1769417358970.webp',
   'https://images.pexels.com/photos/32502794/pexels-photo-32502794.jpeg?auto=compress&cs=tinysrgb&w=1400'],
 'xa_bell_drum_tower_ref_1.jpg': ['https://www.travelchinaguide.com/images/xian/bell-tower.jpg'],
 'xa_bell_drum_tower_ref_night.jpg': ['https://media.odynovotours.com/article/78000/bell-tower-at-night_75359.jpg'],
 'xa_bell_drum_tower_ref_drum.jpg': [
   'https://wsrv.nl/?url=https%3A%2F%2Fcommons.wikimedia.org%2Fwiki%2FSpecial%3AFilePath%2FXi%27an%20Drum%20Tower%20%289912118355%29.jpg&w=1400&output=jpg',
   'https://images.locationscout.net/2021/04/drum-tower-xian-china-ghvy.jpg?w=1080&q=60'],
 'xa_bell_drum_tower_ref_drum_night.jpg': ['https://images.locationscout.net/2021/04/drum-tower-xian-china-ghvy.jpg?w=1080&q=60'],
 # muslim street
 'xa_muslim_street_ref.jpg': ['https://c8.alamy.com/comp/KW4EX1/vendors-at-the-muslim-quarter-in-xian-todays-night-market-at-huimin-KW4EX1.jpg'],
 'xa_muslim_street_ref_1.jpg': ['https://c8.alamy.com/comp/ANGP2J/night-food-market-in-the-muslim-quarter-in-xi-an-china-ANGP2J.jpg'],
 'xa_muslim_street_ref_2.jpg': ['https://media.istockphoto.com/id/2163798053/photo/xian-night-market.jpg?s=612x612&w=0&k=20&c=-Mg16NzBCXPp2wQkHnOtvJLIQCZev_dohRhUo4cVsTI='],
 # terracotta
 'xa_terracotta_ref_1.jpg': ['https://i.natgeofe.com/n/3ff29537-1581-42a3-8e6a-b1c2606c87e3/02face-molds.jpg'],
 'xa_terracotta_ref_2.jpg': ['https://c8.alamy.com/comp/3EM25P3/close-up-of-terracotta-army-warrior-faces-showing-intricate-individual-detail-pit-1at-the-qin-shi-huang-terracotta-warriors-horses-museum-xian-3EM25P3.jpg'],
 'xa_terracotta_ref_3.jpg': ['https://i.natgeofe.com/n/3ff29537-1581-42a3-8e6a-b1c2606c87e3/02face-molds.jpg'],
}
cat = {}
for out, urls in CAND.items():
    p = os.path.join(OUT, out)
    for u in urls:
        r = subprocess.run(['curl.exe', '-sS', '-m', '60', '-k', '-L', '-A', UA, '-o', p, '-w', '%{http_code}', u], capture_output=True, text=True)
        sz = os.path.getsize(p) if os.path.exists(p) else 0
        ok = r.stdout.strip() == '200' and sz > 15000
        print(out, 'OK' if ok else 'fail', r.stdout.strip(), sz, u[:70], flush=True)
        if ok:
            cat[out] = dict(url=u, bytes=sz); break
        time.sleep(1.5)
json.dump(cat, open(os.path.join(OUT, '_refs_catalog2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
