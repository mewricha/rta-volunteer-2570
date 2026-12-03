#!/usr/bin/env python3
"""สร้าง data/meta.json (ตัวเลขสรุปจากไฟล์ ListAll) และ series เริ่มต้นของ data/live.json
ใช้บนเครื่องที่มีไฟล์ .xls เท่านั้น ห้าม commit ไฟล์ .xls หรือข้อมูลรายคนขึ้น repo
usage: python3 build_static.py <หน่วย ทบ.xls> <ListAll.xls> <rcm.json จาก Dashboard หลัก> <out_dir>"""
import sys, json, datetime as dt, re
from collections import Counter, defaultdict
import xlrd

MIN = 5  # ตัดกลุ่มที่มีผู้สมัครน้อยกว่า 5 คน
GRPS = ['ทภ.1', 'ทภ.2', 'ทภ.3', 'ทภ.4', 'นสศ.', 'พล.ป.', 'นปอ.', 'สส.', 'ศบบ.']
EDU = ['ต่ำกว่า ม.3', 'ม.3', 'ม.6', 'ปวช.', 'ปวส.', 'ป.ตรี', 'สูงกว่า ป.ตรี']
AGE = ['16–17', '18–19', '20–21', '22–23', '24 ขึ้นไป']
SEL = ['ส. 28 พ.ย. 69', 'ส. 19 ธ.ค. 69', 'ส. 23 ม.ค. 70', 'อา. 24 ม.ค. 70', 'ไม่ระบุ']
WDS = {'วันจันทร์': 'จ.', 'วันอังคาร': 'อ.', 'วันพุธ': 'พ.', 'วันพฤหัสบดี': 'พฤ.', 'วันศุกร์': 'ศ.', 'วันเสาร์': 'ส.', 'วันอาทิตย์': 'อา.'}

unit_xls, list_xls, rcm_json, out = sys.argv[1:5]
op = lambda f: xlrd.open_workbook(f, ignore_workbook_corruption=True).sheet_by_index(0)

us = op(unit_xls)
units = []
for i in range(3, us.nrows):
    r = us.row_values(i)
    if r[1] and str(r[0]).replace('.0', '').isdigit():
        units.append({'unit': r[1].strip(), 'grp': r[4], 'mtb': r[3], 'prov': r[5], 'quota': int(r[6])})
U = {u['unit']: u for u in units}
assert len(units) == 221, len(units)

ls = op(list_xls)
title = ls.row_values(0)[0]
apps = []
for i in range(2, ls.nrows):
    r = ls.row_values(i)
    if r[1] != 'ทบ.':
        continue
    d, m, y = map(int, r[5].split('/'))
    ts = r[18]; ad = dt.date.fromisoformat(ts[:10])
    age = ad.year - (y - 543) - ((ad.month, ad.day) < (m, d))
    sel = r[16]
    for k, v in WDS.items():
        sel = sel.replace(k, v)
    apps.append({'unit': r[19].strip(), 'date': ts[:10], 'hour': int(ts[11:13]), 'wd': ad.weekday(),
                 'age': age, 'edu': r[9], 'reason': r[13], 'channel': r[14], 'home': r[12], 'sel': sel})
assert all(a['unit'] in U for a in apps)
ab = lambda g: '16–17' if g <= 17 else '18–19' if g <= 19 else '20–21' if g <= 21 else '22–23' if g <= 23 else '24 ขึ้นไป'

def dist(rs, key, order=None, top=None):
    c = Counter(ab(a['age']) if key == 'age' else a[key] for a in rs)
    small = sum(v for v in c.values() if v < MIN)
    keys = [k for k in (order or sorted(c, key=lambda k: -c[k])) if c.get(k, 0) >= MIN]
    if top:
        keys = keys[:top]
    rows = [[k, c[k]] for k in keys]
    if small and not top:
        rows.append(['อื่น ๆ (กลุ่มเล็กกว่า %d คนรวมกัน)' % MIN, small])
    return rows

prof = {}
for scope in ['all'] + GRPS:
    rs = [a for a in apps if scope == 'all' or U[a['unit']]['grp'] == scope]
    seg = Counter((ab(a['age']), a['edu'], a['reason']) for a in rs)
    fl = Counter((a['home'], U[a['unit']]['prov']) for a in rs if a['home'] != U[a['unit']]['prov'])
    heat = [[0] * 24 for _ in range(7)]
    for a in rs:
        heat[a['wd']][a['hour']] += 1
    prof[scope] = {
        'n': len(rs),
        'edu': dist(rs, 'edu', EDU), 'reason': dist(rs, 'reason'), 'channel': dist(rs, 'channel'),
        'age': dist(rs, 'age', AGE), 'sel': dist(rs, 'sel', SEL), 'home': dist(rs, 'home', top=10),
        'seg': [[*k, v] for k, v in seg.most_common(10) if v >= MIN],
        'local': sum(1 for a in rs if a['home'] == U[a['unit']]['prov']),
        'flows': [[*k, v] for k, v in fl.most_common(15) if v >= MIN],
        'heat': heat,
    }
# ต่อหน่วย: สัดส่วนคนในจังหวัด (หน่วยมีผู้สมัครอย่างน้อย 5 คนทุกหน่วย)
loc = defaultdict(lambda: [0, 0])
for a in apps:
    x = loc[a['unit']]; x[1] += 1; x[0] += a['home'] == U[a['unit']]['prov']
home = Counter(a['home'] for a in apps)
outflow = Counter(a['home'] for a in apps if a['home'] != U[a['unit']]['prov'])
mt = re.search(r'ณ วันที่ (\S+)', title)
last_ts = max(a['date'] + ' ' + '%02d' % a['hour'] for a in apps)
meta = {
    'listall': {'title': title.strip(), 'asof': mt.group(1) if mt else '', 'n': len(apps),
                'first': min(a['date'] for a in apps), 'last': max(a['date'] for a in apps)},
    'minCell': MIN,
    'units': [[u['unit'], u['grp'], u['mtb'], u['prov'], round(loc[u['unit']][0] / loc[u['unit']][1] * 100, 1) if loc[u['unit']][1] else None] for u in units],
    'profile': prof,
    'provHome': {k: [v, outflow.get(k, 0)] for k, v in home.items() if v >= MIN},
}
json.dump(meta, open(out + '/meta.json', 'w'), ensure_ascii=False, separators=(',', ':'))

# series เริ่มต้น: ยอดสะสมรายหน่วยรายวันจาก ListAll (วันสุดท้ายคือเวลาที่ export ยังไม่ครบวัน)
names = [u['unit'] for u in units]
first = dt.date.fromisoformat(meta['listall']['first']); last = dt.date.fromisoformat(meta['listall']['last'])
byday = defaultdict(Counter)
for a in apps:
    byday[a['date']][a['unit']] += 1
cum = Counter(); dates = []; rows = []
d = first
while d <= last:
    cum.update(byday.get(d.isoformat(), {}))
    dates.append(d.isoformat()); rows.append([cum[n] for n in names]); d += dt.timedelta(1)

# snapshot ล่าสุดจากเว็บ (ผ่าน Dashboard หลัก) เป็นจุดตั้งต้นของ live
R = json.load(open(rcm_json))
web = {r[1]: [r[0]] + r[2:10] for r in R['rta']}
assert set(web) == set(names)
# วันสุดท้ายของ ListAll ยังไม่ครบวัน: ใช้ยอดจากเว็บรอบล่าสุดแทน (ใกล้สิ้นวันกว่า)
rows[-1] = [web[n][6] for n in names]
live = {'stamp': R['stamp'], 'date': R['date'], 'units': names,
        'cur': [web[n][1:] for n in names],  # [o,a,b,c,d,s,p1,p2]
        'series': {'dates': dates + [R['date']], 'cum': rows + [[web[n][6] for n in names]],
                   'src': ['listall'] * len(dates) + ['web']}}
for n in names:
    assert web[n][0] == U[n]['grp'], n
json.dump(live, open(out + '/live.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('OK units', len(names), 'apps', len(apps), 'series days', len(live['series']['dates']))
