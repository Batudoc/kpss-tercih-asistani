import json, os, re, subprocess, glob, collections
B=os.path.expanduser("~/mnt/Desktop/ösym atama verileri"); K=f"{B}/2026-2 tercih kılavuzu"
d=json.load(open(f"{B}/kpss_2026_2_kadrolar.json"))
txt=lambda pat:subprocess.run(["pdftotext","-layout",glob.glob(f"{K}/{pat}")[0],"-"],capture_output=True,text=True).stdout.split("\n")
for lev,nk,mo in [("Lisans","lisans-mezunlari*","mezun-olunan-lisans*"),("Ön Lisans","on-lisans-mezunlari*","mezun-olunan-on-lisans*")]:
    v=d["duzeyler"][lev]
    # nitelik -> programs
    got=collections.defaultdict(set); cur=None
    for l in txt(nk):
        m=re.match(r"^\s{0,3}(\d{4})\s",l)
        if m: cur=m.group(1); rest=l[m.end():]
        elif cur: rest=l
        else: continue
        if re.search(r"Sayfa|NİTELİK|ÖĞRENİM KOŞULU|Mezuniyet Alanı",l): continue
        for t in re.findall(r"(?<![\d,.])\d{4}(?![\d,.])",rest): got[cur].add(t)
    mine={c:set(x["p"]) for c,x in v["egitim"].items()}
    diff=[(c,sorted(mine.get(c,set())^got.get(c,set()))) for c in set(mine)|set(got) if mine.get(c,set())!=got.get(c,set())]
    print(lev,"nitelik kodu",len(mine),"metinde",len(got),"farklı",len(diff)); [print("  ",x) for x in diff[:10]]
    # programs
    P={}
    for l in txt(mo):
        m=re.match(r"^\s*(\d{4})\s+(.+?)\s*$",l)
        if m: P[m.group(1)]=" ".join(m.group(2).split())
    mp=v["programlar"]; pd={k:" ".join(x.split()) for k,x in mp.items()}
    dif=[(k,pd.get(k),P.get(k)) for k in set(pd)|set(P) if pd.get(k)!=P.get(k)]
    print("  program",len(pd),"metinde",len(P),"farklı",len(dif)); [print("   ",x) for x in dif[:8]]
    names=collections.Counter(pd.values()); dup={n:[k for k in pd if pd[k]==n] for n,c in names.items() if c>1}
    print("  aynı adlı farklı program kodu:",len(dup), list(dup.items())[:8])
# ortaöğretim
v=d["duzeyler"]["Ortaöğretim"]; names=collections.Counter(v["programlar"].values())
print("Ortaöğretim aynı adlı:",[(n,[k for k,x in v["programlar"].items() if x==n]) for n,c in names.items() if c>1][:8])
got=collections.defaultdict(set); cur=None
for l in txt("ortaogretim-mezunlari*"):
    m=re.match(r"^\s{0,3}(\d{4})\s",l)
    if m: cur=m.group(1)
    if cur:
        for a,dl in re.findall(r"\s(6\d{3})\s+(\*|\d{1,3}|-)\s",l): got[cur].add(f"{a}:{dl if dl!='-' else '-'}")
mine={c:set(x["p"]) for c,x in v["egitim"].items()}
diff=[(c,sorted(mine.get(c,set())^got.get(c,set()))) for c in set(mine)|set(got) if mine.get(c,set())!=got.get(c,set())]
print("Ortaöğretim nitelik",len(mine),"metinde",len(got),"farklı",len(diff)); [print("  ",x) for x in diff[:10]]
