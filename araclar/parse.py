import pdfplumber, csv, re, sys, os, collections
D=sys.argv[1]; OUT=sys.argv[2]
LEV={"Lisans":"Lisans","Ön Lisans":"Ön Lisans","Ortaöğretim":"Ortaöğretim"}
rows=[]; summary=collections.OrderedDict(); problems=[]
def num(s):
    s=(s or "").strip().replace(".","").replace(",",".")
    return float(s) if s and s not in ("--","-") else None
for fn in sorted(os.listdir(D)):
    if not fn.lower().endswith(".pdf"): continue
    with pdfplumber.open(os.path.join(D,fn)) as pdf:
        head=pdf.pages[0].extract_text() or ""
        m=re.search(r"KPSS-(\d{4}/\d)",head); per=m.group(1) if m else "?"
        lm=re.search(r"\((Lisans|Ön Lisans|Ortaöğretim)\)",head.replace("\n"," "))
        lev=lm.group(1) if lm else "?"
        n=0
        for pi,p in enumerate(pdf.pages):
            for t in p.extract_tables():
                for r in t:
                    if not r or not r[0] or not re.fullmatch(r"\d{6,}",r[0].strip()):
                        if r and r[0] and r[0].strip() not in ("Program Kodu",) and any(c for c in r): problems.append((fn,pi+1,r))
                        continue
                    r=[(c or "").replace("\n"," ").strip() for c in r]
                    if len(r)!=8: problems.append((fn,pi+1,r)); continue
                    kod,ad,kadro,kont,yer,bos,mn,mx=r
                    parts=[x.strip() for x in ad.split(" / ")]
                    kurum=parts[0]; il=parts[1].rstrip(" /").strip() if len(parts)>1 else ""; birim=" / ".join(parts[2:]).strip(" /") if len(parts)>2 else ""
                    rows.append(dict(donem=per,duzey=lev,program_kodu=kod,kurum=kurum,il=il,birim=birim,kadro=kadro,
                        kontenjan=int(kont or 0),yerlesen=int(yer or 0),bos=int(bos or 0),en_kucuk=num(mn),en_buyuk=num(mx),program_adi=ad))
                    n+=1
        summary[(per,lev,fn)]=n
with open(OUT,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys()),delimiter=";"); w.writeheader()
    for r in rows:
        r2=dict(r); 
        for k in ("en_kucuk","en_buyuk"): r2[k]="" if r[k] is None else f"{r[k]:.5f}".replace(".",",")
        w.writerow(r2)
agg=collections.defaultdict(lambda:[0,0,0,0])
for r in rows:
    a=agg[(r["donem"],r["duzey"])]; a[0]+=1;a[1]+=r["kontenjan"];a[2]+=r["yerlesen"];a[3]+=r["bos"]
for k,v in sorted(agg.items()): print(k,"satır",v[0],"kontenjan",v[1],"yerleşen",v[2],"boş",v[3])
print("toplam satır",len(rows))
print("dosyalar:"); [print(" ",k,v) for k,v in summary.items()]
print("sorunlu satır sayısı",len(problems)); [print(" ",p) for p in problems[:15]]
bad=[r for r in rows if r["yerlesen"]>0 and (r["en_kucuk"] is None or r["en_buyuk"] is None or r["en_kucuk"]>r["en_buyuk"] or not(30<r["en_kucuk"]<=100))]
print("tutarsız puan",len(bad)); [print(" ",b) for b in bad[:5]]
print("kont!=yer+bos",sum(1 for r in rows if r["kontenjan"]!=r["yerlesen"]+r["bos"]))
print("il boş",sum(1 for r in rows if not r["il"]))
