# -*- coding: utf-8 -*-
# landmark-xian: fetch reference photos from Wikimedia Commons into docs/landmark_refs/xian/.
# Direct upload.wikimedia.org is unreachable from this host, so images are pulled through the wsrv.nl image proxy
# (Special:FilePath resolves the Commons original). Metadata (author/licence/page URL) is recorded in SOURCES.md.
# Run with bundled python: python tools/blender/landmarks/xa_refs.py
import os, sys, json, subprocess, time
ROOT = r'C:\code\driver'
OUT = os.path.join(ROOT, 'docs', 'landmark_refs', 'xian')
os.makedirs(OUT, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
# (output file, Commons file title, width)
REFS = [
    # ---- xa_citywall (hero: day panorama / wall detail / night x2)
    ('xa_citywall_ref.jpg', 'Xian Yongning Gate.jpg', 1600),
    ('xa_citywall_ref_1.jpg', '2023-10-07 City wall of Hsi-an 西安城牆 01.jpg', 1600),
    ('xa_citywall_ref_night.jpg', '2023-10-10 Yung-ning Gate (永寧門) of Hsi-an (西安) 01.jpg', 1600),
    ('xa_citywall_ref_night2.jpg', "2015-01-04 a former city gate of Xi'an at night.jpg", 1600),
    # ---- xa_giant_pagoda (hero: day x2 + detail + night)
    ('xa_giant_pagoda_ref.jpg', 'Giant Wild Goose Pagoda.jpg', 1600),
    ('xa_giant_pagoda_ref_1.jpg', 'Dayanta Gisela-Brantl 05.JPG', 1400),
    ('xa_giant_pagoda_ref_2.jpg', 'Giant Wild Goose Pagoda (54075072188).jpg', 1600),
    ('xa_giant_pagoda_ref_night.jpg', 'Dayan "Big Wild Goose" Pagoda (9911446125).jpg', 1600),
    # ---- xa_bell_drum_tower
    ('xa_bell_drum_tower_ref.jpg', "20230924 Bell Tower of Xi'an.jpg", 1600),
    ('xa_bell_drum_tower_ref_1.jpg', "Bell Tower, Xi'an; 西安钟楼.jpg", 1600),
    ('xa_bell_drum_tower_ref_night.jpg', "The Bell Tower of Xi'an，2014 B.jpg", 1600),
    ('xa_bell_drum_tower_ref_drum.jpg', "Xi'an Drum Tower (9912118355).jpg", 1600),
    ('xa_bell_drum_tower_ref_drum_night.jpg', 'Gorgeously Illumminated Drum Tower (35300686590).jpg', 1600),
    # ---- xa_muslim_street
    ('xa_muslim_street_ref.jpg', 'Bei Yuan Men.JPG', 1600),
    ('xa_muslim_street_ref_1.jpg', '1 xian muslim quarter china 2011.JPG', 1600),
    ('xa_muslim_street_ref_night.jpg', "Muslim Quarter in Xi'an (48785759581).jpg", 1400),
    ('xa_muslim_street_ref_2.jpg', "Beiyuanmen Snacks Street, Xi'an, Shaanxi, China - panoramio (2).jpg", 1600),
    # ---- xa_terracotta
    ('xa_terracotta_ref.jpg', '51714-Terracota-Army.jpg', 1600),
    ('xa_terracotta_ref_1.jpg', "Terracotta Warriors - Xi'an (4535488885).jpg", 1800),
    ('xa_terracotta_ref_2.jpg', 'Terracotta warriors at the pit1 in Xian.jpg', 1200),
]
# Direct extras (not Commons): (out, url, note)
EXTRA = [
    ('xa_giant_pagoda_ref_night_fountain.jpg', 'https://ak-d.tripcdn.com/images/1mi5w12000tnd10wuB14D.jpg?proc=source/trip', 'Trip.com user photo: illuminated pagoda + North Square fountain (night).'),
    ('xa_muslim_street_ref_night_market.jpg', 'https://dynamic-media-cdn.tripadvisor.com/media/photo-o/19/06/d2/f9/muslim-market.jpg?w=900&h=500&s=1', 'TripAdvisor traveler photo: Muslim Quarter night market.'),
    ('xa_citywall_ref_aerial.jpg', 'https://res.klook.com/images/fl_lossy.progressive,q_65/c_fill,w_1295,h_862/w_80,x_15,y_15,g_south_west,l_Klook_water_br_trans_yhcmh3/activities/nmxjwgz3sls6mfogjvzw/PrivateDayTourtoDamingPalaceXianCityWallYongningGateXianSteleForestMuslimQuarter.jpg', 'Klook activity photo: aerial day view of Yongning Gate / city wall / moat.'),
]

def fetch(out, url):
    p = os.path.join(OUT, out)
    r = subprocess.run(['curl.exe', '-sS', '-m', '90', '-k', '-L', '-A', UA, '-o', p, '-w', '%{http_code}', url], capture_output=True, text=True)
    ok = r.stdout.strip() == '200' and os.path.exists(p) and os.path.getsize(p) > 20000
    return ok, os.path.getsize(p) if os.path.exists(p) else 0

if __name__ == '__main__':
    cat = {}
    from urllib.parse import quote
    for out, title, w in REFS:
        inner = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + title
        url = 'https://wsrv.nl/?url=' + quote(inner, safe='') + '&w=%d&output=jpg&n=-1' % w
        ok, sz = fetch(out, url)
        cat[out] = dict(commons_file=title, page='https://commons.wikimedia.org/wiki/File:' + quote(title.replace(' ', '_')), ok=ok, bytes=sz)
        print(out, ok, sz, flush=True)
        if not ok:
            time.sleep(2)
    for out, url, note in EXTRA:
        ok, sz = fetch(out, url)
        cat[out] = dict(url=url, note=note, ok=ok, bytes=sz)
        print(out, ok, sz, flush=True)
    json.dump(cat, open(os.path.join(OUT, '_refs_catalog.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
