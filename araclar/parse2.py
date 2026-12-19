import pdfplumber, json, re, glob, collections, sys
D=sys.argv[1]
F=lambda pat: glob.glob(f"{D}/{pat}")[0]
cl=lambda s:re.sub(r"\s+"," ",(s or "")).strip()
def tables(fn):
    with pdfplumber.open(fn) as pdf:
        for p in pdf.pages:
            for t in p.extract_tables():
                for r in t: yield [cl(c) for c in r]
out={"donem":"2026/2","duzeyler":{}}
LV=[("Ortaöğretim","tablo-1*","ortaogretim-mezunlari*","mezun-olunan-ortaogretim*"),
    ("Ön Lisans","tablo-2*","on-lisans-mezunlari*","mezun-olunan-on-lisans*"),
    ("Lisans","tablo-3*","lisans-mezunlari*","mezun-olunan-lisans*")]
ozel={}
for r in tables(F("ozel-kosullar*")):
    if re.fullmatch(r"\d{4}",r[0] or ""): ozel[r[0]]=r[1]
rep=[]
for lev,tb,nk,mo in LV:
    # programs
    progs={}
    for r in tables(F(mo)):
        if lev=="Ortaöğretim":
            if re.fullmatch(r"\d+",r[0] or ""):
                dal=r[2] if r[2] not in ("","-") else "-"
                progs[f"{r[0]}:{dal}"]=f"{r[1]} / {r[3]}"
        elif re.fullmatch(r"\d{3,5}",r[0] or ""): progs[r[0]]=r[1]
    # education codes
    edu=collections.OrderedDict(); last=None
    for r in tables(F(nk)):
        c=r[0]
        if lev=="Ortaöğretim":
            if re.fullmatch(r"\d{4}",c or ""): last=c
            elif c=="" and last: pass
            else: continue
            e=edu.setdefault(last,{"t":r[1] or "","p":[]})
            if r[1] and not e["t"]: e["t"]=r[1]
            if re.fullmatch(r"\d+",r[2] or ""): e["p"].append(f"{r[2]}:{r[3] if r[3] not in ('','-') else '-'}")
        else:
            if re.fullmatch(r"\d{4}",c or ""): last=c; edu.setdefault(c,{"t":r[1],"p":[]})
            elif c=="" and last:
                if r[1]: edu[last]["t"]=(edu[last]["t"]+" "+r[1]).strip()
            else: continue
            edu[last]["p"]+= [x for x in r[2:] if re.fullmatch(r"\d{3,5}",x or "")]
    # kadrolar
    kad=[]; hdr=None
    for r in tables(F(tb)):
        if r[0].startswith("ÖSYM"): hdr=r; continue
        if not re.fullmatch(r"\d{9}",r[0] or ""): 
            if any(r): rep.append((lev,"satır?",r[:6]))
            continue
        H={h.replace(" ",""):j for j,h in enumerate(hdr)}
        g=lambda name:(r[H[name]] if name in H and H[name]<len(r) else "")
        n0=H["Nit1"]
        nits=[x for x in r[n0:] if re.fullmatch(r"\d{4}",x or "")]
        b=g("BİRİMADI")
        kad.append({"o":r[0],"k":g("KURUMADI"),"s":g("İSTİHDAMŞEKLİ"),"u":g("KADRO-ÜNVANI"),"i":g("İL"),"ic":g("İLÇE"),"b":"" if b=="-" else b,"t":g("TEŞKİLAT"),"a":int(g("ADET") or 0),"n":nits})
    unknown=collections.Counter(n for k in kad for n in k["n"] if n not in edu and n not in ozel)
    noedu=sum(1 for k in kad if not any(n in edu for n in k["n"]))
    print(lev,"program",len(progs),"eğitim kodu",len(edu),"kadro satırı",len(kad),"toplam adet",sum(k["a"] for k in kad),"eğitim kodu olmayan kadro",noedu,"bilinmeyen kod",dict(unknown.most_common(8)))
    badp=[(c,p) for c,e in edu.items() for p in e["p"] if lev!="Ortaöğretim" and p not in progs]
    if lev=="Ortaöğretim":
        alans={k.split(":")[0] for k in progs}
        badp=[(c,p) for c,e in edu.items() for p in e["p"] if p.split(":")[0] not in alans]
    print("  listede olmayan program kodu",len(badp),badp[:5])
    out["duzeyler"][lev]={"programlar":progs,"egitim":edu,"kadrolar":kad}
out["ozel"]=ozel
print("özel koşul",len(ozel),"sorunlu satır",len(rep)); [print(" ",x) for x in rep[:8]]
json.dump(out,open(f"{D}/../kpss_2026_2_kadrolar.json","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
