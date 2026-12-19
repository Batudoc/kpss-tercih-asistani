const S=require('./sim.js');
const V=require('./veri.json');
const gecerli={};for(const [l,v] of Object.entries(V.duzeyler))gecerli[l]=new Set(v.kadrolar.map(k=>k.o));
const kont={};for(const v of Object.values(V.duzeyler))for(const k of v.kadrolar)kont[k.o]=k.a;
// 1) CSV round-trip incl. quotes, commas, newlines
const rows=[['Zaman damgası','kayit']];
let rnd=1;const R=()=>{rnd=(rnd*16807)%2147483647;return rnd/2147483647};
const L=V.duzeyler['Lisans'].kadrolar.map(k=>k.o);
const recs=[];
for(let i=0;i<3000;i++){const n=1+Math.floor(R()*30);const set=new Set();while(set.size<n)set.add(L[Math.floor(R()*L.length)]);
 const id=S.katilimKoduUret(R);const p=50+R()*50;recs.push({id,p:Number(p.toFixed(5)),c:[...set]});rows.push(['19.12.2026 00:00:'+i,S.kayitYaz('Lisans',p,[...set],id,i%3?String(i):'')]);}
rows.push(['x','TEST|silinecek']);rows.push(['x','v1;L;101;302010101;abcdefgh;']);rows.push(['x','v1;L;80;999999999;abcdefgh;']);rows.push(['x','v1;L;80;302010101-302010101;abcdefgh;']);
// duplicate id override: resubmit rec0 with different score
rows.push(['y',S.kayitYaz('Lisans',99.5,recs[0].c,recs[0].id,'')]);recs[0].p=99.5;
const csv=rows.map(r=>r.map(f=>/[",\n]/.test(f)?'"'+f.replace(/"/g,'""')+'"':f).join(',')).join('\r\n');
const t=S.kayitlariTopla(csv,gecerli);
console.log('kayıt',t.kayitlar.length,'beklenen',3000,'geçersiz',t.gecersiz,'beklenen 4');
// 2) independent brute-force placement
const order=recs.map((r,i)=>({...r,i:i===0?3001:i})).sort((a,b)=>b.p-a.p||a.i-b.i);
const left={...kont};const exp={};
for(const a of order){let y=null;for(const c of a.c){if(left[c]>0){left[c]--;y=c;break}}exp[a.id]=y}
const res=S.yerlestir(t.kayitlar,kont);
let bad=0;for(const r of recs){if(res.aday[r.id].yer!==exp[r.id])bad++}
console.log('yerleştirme farkı',bad);
// 3) kontenjan never exceeded, taban = min placed score
let over=0;for(const [c,o] of Object.entries(res.kadro)){if(o.yerlesen>kont[c])over++;const ps=recs.filter(r=>exp[r.id]===c).map(r=>r.p);if(Math.abs(Math.min(...ps)-o.taban)>1e-9||ps.length!==o.yerlesen)over++}
console.log('kontenjan/taban hatası',over);
