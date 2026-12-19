import json, csv, os, sys, collections
# Kullanım: python3 build.py <kpss_2026_2_kadrolar.json> <kpss_atama_verileri.csv> <çıktı.json>
KAD, CSV, OUT = sys.argv[1:4]
d = json.load(open(KAD, encoding="utf-8"))
R = list(csv.DictReader(open(CSV, encoding="utf-8-sig"), delimiter=";"))
f = lambda s: float(s.replace(",", ".")) if s else None
ORD = ["2024/2", "2025/1", "2025/2", "2026/1"]
norm = lambda s: " ".join(s.upper().replace("A.Ş.", "A.Ş").split())

H = collections.defaultdict(list)   # aynı kurum + il + kadro
HK = collections.defaultdict(list)  # aynı kurum + kadro (başka iller)
for r in R:
    rec = (r["donem"], int(r["kontenjan"]), int(r["yerlesen"]), f(r["en_kucuk"]), f(r["en_buyuk"]))
    H[(r["duzey"], norm(r["kurum"]), norm(r["il"]), norm(r["kadro"]))].append(rec)
    HK[(r["duzey"], norm(r["kurum"]), norm(r["kadro"]))].append(rec)

def agg(recs):
    per = {}
    for dn, k, y, mn, mx in recs:
        o = per.setdefault(dn, {"k": 0, "y": 0, "t": [], "n": 0})
        o["k"] += k; o["y"] += y; o["n"] += 1
        if y > 0 and mn is not None: o["t"].append(mn)
    return [[dn, o["k"], o["y"], round(min(o["t"]), 5) if o["t"] else None, round(max(o["t"]), 5) if o["t"] else None, o["n"]]
            for dn, o in sorted(per.items(), key=lambda z: ORD.index(z[0]))]

out = {"donem": "2026/2", "ozel": d["ozel"], "duzeyler": {}}
stat = {}
for lev, v in d["duzeyler"].items():
    edu = v["egitim"]; kad = []; c = collections.Counter()
    for k in v["kadrolar"]:
        key = (lev, norm(k["k"]), norm(k["i"]), norm(k["u"]))
        k2 = (lev, norm(k["k"]), norm(k["u"]))
        if key in H: h, m = agg(H[key]), "il"
        elif k2 in HK: h, m = agg(HK[k2]), "kurum"
        else: h, m = [], ""
        c[m or "yok"] += 1
        kad.append({"o": k["o"], "k": k["k"], "s": k["s"], "u": k["u"], "i": k["i"], "ic": k["ic"], "b": k["b"], "t": k["t"], "a": k["a"],
                    "e": [n for n in k["n"] if n in edu], "z": [n for n in k["n"] if n not in edu], "h": h, "m": m})
    progs = sorted(v["programlar"].items(), key=lambda x: x[1])
    out["duzeyler"][lev] = {"programlar": progs, "egitim": {c2: [x["t"], x["p"]] for c2, x in edu.items()}, "kadrolar": kad}
    stat[lev] = dict(c)
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(stat, os.path.getsize(OUT))
