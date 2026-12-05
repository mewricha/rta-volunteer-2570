// วางโค้ดนี้ทั้งหมดใน javascript_tool บนหน้า https://rcm.rta.mi.th/mod/report/rep.php (อ่านจาก data2.rep.php ซึ่งเป็น JSON ที่หน้า rep.php รุ่น ธ.ค. 2569 ใช้)
// คืนค่าเป็นสตริง JSON: {ok, problems, stamp, date, card:[เปิดรับ ทบ., สมัคร ทบ.], rta:[[นขต., หน่วย, o,a,b,c,d,s,p1,p2]...]}
await (async()=>{
const B='https://rcm.rta.mi.th/mod/report/';
const bad=m=>JSON.stringify({ok:false,problems:[m]});
const THS=['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.'];
const TH=['มกราคม','กุมภาพันธ์','มีนาคม','เมษายน','พฤษภาคม','มิถุนายน','กรกฎาคม','สิงหาคม','กันยายน','ตุลาคม','พฤศจิกายน','ธันวาคม'];
const P=[];
const r=await fetch(B+'data2.rep.php',{cache:'no-store'});
if(!r.ok)return bad('data2.rep.php ตอบ HTTP '+r.status);
let J;try{J=await r.json();}catch(e){return bad('data2.rep.php ไม่ใช่ JSON');}
if(!J||typeof J.asof!=='string'||!Array.isArray(J.deps)||!Array.isArray(J.rta))return bad('โครงสร้าง data2.rep.php เปลี่ยน (ไม่พบ asof/deps/rta)');
const dm=J.asof.replace(/ /g,' ').match(/(\d+)\s*(\S+)\s*(\d{4})\s*เวลา\s*(\d+):(\d+)/);
if(!dm)return bad('อ่านวันที่ข้อมูลไม่ได้: '+J.asof);
let mi=THS.indexOf(dm[2]);if(mi<0)mi=TH.indexOf(dm[2]);
if(mi<0)return bad('อ่านชื่อเดือนไม่ได้: '+dm[2]);
const date=`${+dm[3]-543}-${String(mi+1).padStart(2,'0')}-${String(+dm[1]).padStart(2,'0')}`;
const stamp=`${+dm[1]} ${THS[mi]} ${dm[3]} เวลา ${dm[4].padStart(2,'0')}:${dm[5]} น.`;
// ทบ. = หน่วยที่ มทบ. 1-35 (เงื่อนไขเดียวกับ corpsFilter(1) ในหน้า rep.php)
const army=J.deps.filter(d=>d&&d.mtb>=1&&d.mtb<=35);
if(!army.length)return bad('ไม่พบหน่วย ทบ. ใน deps');
if(army.some(d=>!Array.isArray(d.c)||d.c.length<7))return bad('โครงสร้าง deps[].c เปลี่ยน');
const I=v=>Number.isInteger(v)?v:null;
const rn=new Map(J.rta.map(x=>[x.id,String(x.name).trim()]));
// c = [18-20, 22-26, กองหนุน, จะปลดฯ, รวม, ผลัด1, ผลัด2, ...] · แสดงเฉพาะหน่วยที่เปิดรับปีนี้ (re) เหมือนตารางหน่วยเปิดรับ
const rta=army.filter(d=>d.re).map(d=>{const a=I(d.c[0]),b=I(d.c[1]),c=I(d.c[2]),e=I(d.c[3]);
  return [rn.has(d.rta)?rn.get(d.rta):null,String(d.name).trim(),I(d.open),a,b,c,e,(a===null||b===null||c===null||e===null)?null:a+b+c+e,I(d.c[5]),I(d.c[6])];});
if(rta.some(x=>x[0]===null))P.push('มีหน่วยที่ไม่พบ นขต.ทบ. ต้นสังกัด');
if(rta.some(x=>x.slice(2).some(v=>v===null)))P.push('มีช่องตัวเลขที่อ่านไม่ได้');
// การ์ด ทบ. : เปิดรับ = รวม open ของหน่วยที่ m, สมัคร = รวม c[4] ของหน่วย ทบ. ทั้งหมด (เหมือนการ์ดเหล่าทัพในหน้า rep.php)
const card=[army.filter(d=>d.m).reduce((s,d)=>s+(I(d.open)||0),0),army.reduce((s,d)=>s+(I(d.c[4])||0),0)];
return JSON.stringify({ok:P.length===0,problems:P,v:1,stamp,date,card,rta});
})()
