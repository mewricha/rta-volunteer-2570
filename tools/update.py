#!/usr/bin/env python3
"""ตรวจข้อมูลที่ดึงจากเว็บ (tools/extract.js v2) แล้วอัปเดต data/live.json — ใช้ข้อมูลจากเว็บ rcm อย่างเดียว
usage: python3 tools/update.py delta.json  (รันที่โฟลเดอร์ราก repo)
exit 0 = อัปเดตแล้ว (ให้ commit/push) · 2 = ข้อมูลยังเป็นชุดเดิม (ไม่ต้องทำอะไร) · 1 = ตรวจไม่ผ่าน (ห้าม push)
cur ต่อหน่วย = [o,a,b,c,d,s,p1,p2,ch1,ch2,ch3,ch4]  (ch = รับรู้ผ่าน หน่วยทหาร/หน่วยสัสดี/Social Media/กอ.รมน.จว.)"""
import json, sys

def fail(m):
    print('FAIL:', m); sys.exit(1)

d = json.load(open(sys.argv[1], encoding='utf-8'))
L = json.load(open('data/live.json', encoding='utf-8'))
if not d.get('ok'):
    fail('สคริปต์ดึงข้อมูลรายงานปัญหา: ' + '; '.join(d.get('problems', [])))
if d.get('v') != 2:
    fail('ต้องใช้ tools/extract.js รุ่น v2 (อ่าน data2.rep.php)')
rows = {r[1]: r for r in d['rta']}
if len(rows) != len(d['rta']):
    fail('มีชื่อหน่วยซ้ำในข้อมูลจากเว็บ')
if set(rows) != set(L['units']):
    fail('รายชื่อหน่วยเปลี่ยน เพิ่ม: %s ขาด: %s' % (sorted(set(rows) - set(L['units']))[:5], sorted(set(L['units']) - set(rows))[:5]))
for i, n in enumerate(L['units']):
    r = rows[n]
    if len(r) != 15:
        fail(f'{n} จำนวนช่องไม่ใช่ 15')
    if r[0] != L['grp'][i] or r[2] != L['mtb'][i]:
        fail(f'{n} ย้ายสังกัด/มทบ. {L["grp"][i]}/{L["mtb"][i]} -> {r[0]}/{r[2]} ต้องตรวจด้วยมือ')
    o, a, b, c, dd, s, p1, p2, *ch = r[3:15]
    if a + b + c + dd != s or p1 + p2 != s or sum(ch) != s:
        fail(f'{n} ผลรวมประเภท/ผลัด/ช่องทางรับรู้ไม่เท่ายอดสมัคร')
    if min(r[3:15]) < 0 or o <= 0:
        fail(f'{n} มีค่าติดลบหรือยอดเปิดรับเป็นศูนย์')
cur = [rows[n][3:15] for n in L['units']]
so, ss = sum(x[0] for x in cur), sum(x[5] for x in cur)
if [so, ss] != d['card']:
    fail(f'ผลรวมรายหน่วย {so}/{ss} ไม่เท่ายอดสรุป {d["card"]}')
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
if d['stamp'] == L['stamp'] and not moved and cur == L['cur']:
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
