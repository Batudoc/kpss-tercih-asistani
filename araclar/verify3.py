import csv, os, re, subprocess, glob, collections
B=os.path.expanduser("~/mnt/Desktop/ösym atama verileri")
R=list(csv.DictReader(open(f"{B}/kpss_atama_verileri.csv",encoding="utf-8-sig"),delimiter=";"))
mine={(r["donem"],r["duzey"],r["program_kodu"]):r for r in R}
seen=set(); probs=[]
for fn in glob.glob(f"{B}/*.pdf"):
    t=subprocess.run(["pdftotext","-layout",fn,"-"],capture_output=True,text=True).stdout
    per=re.search(r"KPSS-(\d{4}/\d)",t).group(1); lev=re.search(r"\((Lisans|Ön Lisans|Ortaöğretim)\)",t.replace("\n"," ")).group(1)
    for l in t.split("\n"):
        m=re.match(r"^\s*(\d{9})\s.*?\s(\d+)\s+(\d+)\s+(\d+)\s+(\d{2,3},\d{5}|--)\s+(\d{2,3},\d{5}|--)\s*$",l)
        if not m:
            if re.match(r"^\s*\d{9}\s",l): probs.append(("satır okunamadı",per,lev,l.strip()[:120]))
            continue
        k=(per,lev,m.group(1)); seen.add(k)
        r=mine.get(k)
        if not r: probs.append(("veride yok",k)); continue
        exp=[r["kontenjan"],r["yerlesen"],r["bos"],r["en_kucuk"] or "--",r["en_buyuk"] or "--"]
        got=[m.group(i) for i in range(2,7)]
        if exp!=got: probs.append(("fark",k,exp,got))
for k in set(mine)-seen: probs.append(("metinde bulunamadı",k))
print("veri",len(mine),"metinde eşleşen",len(seen&set(mine)),"sorun",len(probs))
for p in probs[:15]: print(" ",p)
