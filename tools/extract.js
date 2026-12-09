// วางโค้ดนี้ทั้งหมดใน javascript_tool บนหน้า https://rcm.rta.mi.th/mod/report/rep.php
// v2 (9 ธ.ค. 69): หน้า rep.php เปลี่ยนเป็นหน้า JS ที่โหลด data2.rep.php (JSON ก้อนเดียว) จึงอ่านจาก JSON นี้ครั้งเดียว
// คืนค่าสตริง JSON: {ok, problems, v:2, stamp, date, card:[เปิดรับ ทบ., สมัคร ทบ.],
//   rta:[[นขต., หน่วย, มทบ., o,a,b,c,d,s,p1,p2,ch1,ch2,ch3,ch4]...]}
//   o=เปิดรับ a-d=ประเภท s=รวม p1,p2=ผลัด ch1-4=รับรู้ผ่าน หน่วยทหาร/หน่วยสัสดี/Social Media/กอ.รมน.จว.
await (async()=>{
const P=[];
const r=await fetch('https://rcm.rta.mi.th/mod/report/data2.rep.php',{cache:'no-store'});
if(!r.ok)return JSON.stringify({ok:false,problems:['data2.rep.php HTTP '+r.status]});
let D;try{D=await r.json();}catch(e){return JSON.stringify({ok:false,problems:['data2.rep.php ไม่ใช่ JSON']});}
const THS=['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.'];
const TH=['มกราคม','กุมภาพันธ์','มีนาคม','เมษายน','พฤษภาคม','มิถุนายน','กรกฎาคม','สิงหาคม','กันยายน','ตุลาคม','พฤศจิกายน','ธันวาคม'];
const dm=String(D.asof||'').match(/(\d+)\s*(\S+)\s*(\d{4})\s*เวลา\s*(\d+):(\d+)/);
if(!dm)return JSON.stringify({ok:false,problems:['อ่านวันที่ข้อมูล (asof) ไม่ได้: '+String(D.asof).slice(0,40)]});
let mi=THS.indexOf(dm[2]);if(mi<0)mi=TH.indexOf(dm[2]);
if(mi<0)return JSON.stringify({ok:false,problems:['อ่านชื่อเดือนไม่ได้: '+dm[2]]});
const date=`${+dm[3]-543}-${String(mi+1).padStart(2,'0')}-${String(+dm[1]).padStart(2,'0')}`;
const stamp=`${+dm[1]} ${THS[mi]} ${dm[3]} เวลา ${dm[4].padStart(2,'0')}:${dm[5]} น.`;
const deps=D.deps||[], MN=Object.fromEntries((D.mtb||[]).map(m=>[m.id,m.name])), RN=Object.fromEntries((D.rta||[]).map(x=>[x.id,x.name]));
const ok=v=>Number.isInteger(v)&&v>=0;
if(!deps.length||deps.some(d=>!Array.isArray(d.c)||d.c.length<11||!d.c.slice(0,11).every(ok)||!ok(d.open)))P.push('โครงสร้าง deps ไม่ตรงที่คาด (c ต้องมี 11 ช่อง)');
const allOpen=deps.reduce((a,d)=>a+(d.open||0),0);
if(D.target&&allOpen!==D.target)P.push(`ยอดเปิดรับรวมทุกเหล่าทัพ ${allOpen} ไม่เท่า target ${D.target}`);
const R=deps.filter(d=>d.mtb<=35);   // ทบ. = มทบ. 1-35 (ตามโค้ดหน้าเว็บ corpsFilter)
const rta=R.map(d=>[RN[d.rta]||'',String(d.name).trim(),MN[d.mtb]||'',d.open,...d.c.slice(0,4),d.c[4],d.c[5],d.c[6],...d.c.slice(7,11)]);
if(rta.some(x=>!x[0]||!x[2]))P.push('มีหน่วยที่หาชื่อ นขต./มทบ. ไม่เจอ');
const card=[R.reduce((a,d)=>a+d.open,0),R.reduce((a,d)=>a+d.c[4],0)];
return JSON.stringify({ok:P.length===0,problems:P,v:2,stamp,date,card,rta});
})()
