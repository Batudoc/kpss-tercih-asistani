import json, os, re, subprocess, glob, collections
B=os.path.expanduser("~/mnt/Desktop/ösym atama verileri")
d=json.load(open(f"{B}/kpss_2026_2_kadrolar.json"))
files={"Ortaöğretim":"tablo-1*","Ön Lisans":"tablo-2*","Lisans":"tablo-3*"}
problems=collections.defaultdict(list)
for lev,pat in files.items():
    fn=glob.glob(f"{B}/2026-2 tercih kılavuzu/{pat}")[0]
    lines=subprocess.run(["pdftotext","-layout",fn,"-"],capture_output=True,text=True).stdout.split("\n")
    idx={}
    for i,l in enumerate(lines):
        m=re.match(r"^\s*(\d{9})\s",l)
        if m: idx.setdefault(m.group(1),[]).append(i)
    K={k["o"]:k for k in d["duzeyler"][lev]["kadrolar"]}
    for o in set(idx)-set(K): problems[lev].append(("veride yok",o))
    for o,k in K.items():
        if o not in idx: problems[lev].append(("metinde yok",o)); continue
        if len(idx[o])>1: problems[lev].append(("metinde birden fazla",o))
        i=idx[o][0]; l=lines[i]
        toks=l.split()
        tail=[]
        for t in reversed(toks):
            if re.fullmatch(r"\d+",t): tail.insert(0,t)
            else: break
        nits=[t for t in tail if len(t)==4]
        rest=tail[:len(tail)-len(nits)]
        adet=int(rest[-1]) if rest else None
        if nits!=k["n"]: problems[lev].append(("nitelik farkı",o,k["n"],nits))
        if adet!=k["a"]: problems[lev].append(("adet farkı",o,k["a"],adet,l.strip()[-60:]))
        win=" ".join(lines[max(0,i-3):i+4])
        for field in ("i","ic","u","k"):
            for w in k[field].split():
                if w!="-" and w not in win: problems[lev].append((f"{field} kelimesi yakında yok",o,k[field],w)); break
    print(lev,"kadro",len(K),"sorun",len(problems[lev]))
    for p in problems[lev][:12]: print("  ",p)
