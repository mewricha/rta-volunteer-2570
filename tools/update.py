#!/usr/bin/env python3
"""ตรวจข้อมูลที่ดึงจากเว็บ แล้วอัปเดต data/live.json
usage: python3 tools/update.py delta.json  (รันที่โฟลเดอร์ราก repo)
exit 0 = อัปเดตแล้ว (ให้ commit/push) · 2 = ข้อมูลยังเป็นชุดเดิม (ไม่ต้องทำอะไร) · 1 = ตรวจไม่ผ่าน (ห้าม push)"""
import json, sys

def fail(m):
    print('FAIL:', m); sys.exit(1)

d = json.load(open(sys.argv[1], encoding='utf-8'))
L = json.load(open('data/live.json', encoding='utf-8'))
meta = json.load(open('data/meta.json', encoding='utf-8'))
if not d.get('ok'):
    fail('สคริปต์ดึงข้อมูลรายงานปัญหา: ' + '; '.join(d.get('problems', [])))
grp = {u[0]: u[1] for u in meta['units']}
rows = {r[1]: r for r in d['rta']}
if len(rows) != len(d['rta']):
    fail('มีชื่อหน่วยซ้ำในข้อมูลจากเว็บ')
if set(rows) != set(L['units']):
    fail('รายชื่อหน่วยเปลี่ยน เพิ่ม: %s ขาด: %s' % (sorted(set(rows) - set(L['units']))[:5], sorted(set(L['units']) - set(rows))[:5]))
for n, r in rows.items():
    if r[0] != grp[n]:
        fail(f'{n} ย้ายสังกัด {grp[n]} -> {r[0]}')
    o, a, b, c, dd, s, p1, p2 = r[2:10]
    if a + b + c + dd != s or p1 + p2 != s:
        fail(f'{n} ผลรวมประเภทหรือผลัดไม่เท่ายอดสมัคร')
    if min(r[2:10]) < 0 or o <= 0:
        fail(f'{n} มีค่าติดลบหรือยอดเปิดรับเป็นศูนย์')
cur = [rows[n][2:10] for n in L['units']]
so, ss = sum(x[0] for x in cur), sum(x[5] for x in cur)
if so != d['card'][0]:
    fail(f'ยอดเปิดรับรายหน่วยรวม {so} ไม่เท่าการ์ดสรุป {d["card"][0]}')
if abs(ss - d['card'][1]) > max(30, d['card'][1] * 0.005):
    fail(f'ยอดสมัครรายหน่วยรวม {ss} ห่างจากการ์ดสรุป {d["card"][1]}')
old_o, old_s = sum(x[0] for x in L['cur']), sum(x[5] for x in L['cur'])
if so != old_o:
    fail(f'ยอดเปิดรับรวม ทบ. เปลี่ยน {old_o} -> {so} ต้องตรวจด้วยมือ')
moved = [(n, L['cur'][i][0], cur[i][0]) for i, n in enumerate(L['units']) if L['cur'][i][0] != cur[i][0]]
if len(moved) > 30:
    fail(f'ยอดเปิดรับเปลี่ยนพร้อมกัน {len(moved)} หน่วย มากผิดปกติ')
if d['date'] < L['date']:
    fail(f'วันที่ข้อมูล {d["date"]} เก่ากว่าข้อมูลเดิม {L["date"]}')
if ss < old_s * 0.98:
    fail(f'ยอดสมัครลดลงผิดปกติ {old_s} -> {ss}')
if d['stamp'] == L['stamp'] and not moved:
    print('SKIP: ข้อมูลยังเป็นชุดเดิม', L['stamp']); sys.exit(2)
S = L['series']
snap = [x[5] for x in cur]
if S['dates'][-1] == d['date']:
    S['cum'][-1] = snap; S['src'][-1] = 'web'
else:
    S['dates'].append(d['date']); S['cum'].append(snap); S['src'].append('web')
old_stamp = L['stamp']
L.update({'stamp': d['stamp'], 'date': d['date'], 'cur': cur})
json.dump(L, open('data/live.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
mv = (' | ยอดเปิดรับย้าย: ' + ', '.join(f'{n} {a}->{b}' for n, a, b in moved)) if moved else ''
f = sum(min(x[5], x[0]) for x in cur)
print(f"OK: {old_stamp} -> {d['stamp']} | สมัคร {old_s:,} -> {ss:,} | ครบตามยอด {f:,}/{so:,} ({f/so*100:.1f}%){mv}")
