// วางโค้ดนี้ทั้งหมดใน javascript_tool บนหน้า https://rcm.rta.mi.th/mod/report/rep.php
// คืนค่าเป็นสตริง JSON: {ok, problems, stamp, date, card:[เปิดรับ ทบ., สมัคร ทบ.], rta:[[นขต., หน่วย, o,a,b,c,d,s,p1,p2]...]}
await (async()=>{
const B='https://rcm.rta.mi.th/mod/report/';
const post=async b=>{const r=await fetch(B+'data.rep.php',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b,cache:'no-store'});if(!r.ok)throw new Error('HTTP '+r.status+' '+b);return r.text();};
const dom=h=>new DOMParser().parseFromString(h,'text/html');
const N=s=>{const v=parseInt(String(s).replace(/[^\d-]/g,''),10);return isNaN(v)?null:v;};
const THS=['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.'];
const TH=['มกราคม','กุมภาพันธ์','มีนาคม','เมษายน','พฤษภาคม','มิถุนายน','กรกฎาคม','สิงหาคม','กันยายน','ตุลาคม','พฤศจิกายน','ธันวาคม'];
const P=[];
const home=dom(await (await fetch(B+'rep.php',{cache:'no-store'})).text()).body.innerText.replace(/ /g,' ');
const dm=home.match(/ข้อมูล ณ วันที่\s*(\d+)\s*(\S+)\s*(\d{4})\s*เวลา\s*(\d+):(\d+)/);
if(!dm)return JSON.stringify({ok:false,problems:['ไม่พบวันที่ข้อมูลในหน้า rep.php']});
let mi=THS.indexOf(dm[2]);if(mi<0)mi=TH.indexOf(dm[2]);
if(mi<0)return JSON.stringify({ok:false,problems:['อ่านชื่อเดือนไม่ได้: '+dm[2]]});
const date=`${+dm[3]-543}-${String(mi+1).padStart(2,'0')}-${String(+dm[1]).padStart(2,'0')}`;
const stamp=`${+dm[1]} ${THS[mi]} ${dm[3]} เวลา ${dm[4].padStart(2,'0')}:${dm[5]} น.`;
const tp=dom(await post('action=statTP')).body.innerText.replace(/ /g,' ');
const cm=tp.match(/ทบ\.\s*เปิดรับ\s*:\s*([\d,]+)\s*สมัคร\s*:\s*([\d,]+)/);
if(!cm)return JSON.stringify({ok:false,problems:['ไม่พบการ์ดสรุป ทบ.']});
const rtaH=await post('action=statRta');
const grp=[...dom(rtaH).querySelectorAll('tr[onclick*="showRtaDep"]')].map(tr=>[tr.children[0].textContent.trim(),tr.getAttribute('onclick').match(/'(\d+)'\s*\)/)[1]]);
const rta=[];
for(const [g,id] of grp){const h=await post(`action=statDep&type=rta&id=${id}`);
  for(const tr of dom(h).querySelectorAll('tbody tr')){const c=[...tr.children].map(x=>x.textContent.trim());
    if(c.length>=10&&/^\d+$/.test(c[0]))rta.push([g,c[1],...c.slice(2,10).map(N)]);}}
if(rta.some(r=>r.slice(2).some(v=>v===null)))P.push('มีช่องตัวเลขที่อ่านไม่ได้');
return JSON.stringify({ok:P.length===0,problems:P,v:1,stamp,date,card:[N(cm[1]),N(cm[2])],rta});
})()
