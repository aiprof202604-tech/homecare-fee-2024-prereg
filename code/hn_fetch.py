"""Download all manifest files (resumable, parallel, with progress) and parse each
wave to a compact table: wave, service, est_no, corp_no, corp_name, muni_code, pref."""
import json, sys, os, io, zipfile, hashlib, subprocess, concurrent.futures as cf
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw", "waves"); CACHE = os.path.join(ROOT, "cache", "waves")
os.makedirs(RAW, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
Z2H = str.maketrans("０１２３４５６７８９", "0123456789")
def fetch(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return dest
    tmp = dest + ".part"
    subprocess.run(["curl", "-s", "-f", "-m", "900", "-o", tmp, url], check=True)
    os.replace(tmp, dest); return dest
def read_any(path):
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path); name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        b = z.read(name)
    else:
        b = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp932"):
        try: return pd.read_csv(io.BytesIO(b), dtype=str, encoding=enc)
        except UnicodeDecodeError: continue
    raise ValueError(path)
def parse(wave, code, url):
    out = os.path.join(CACHE, f"{wave}_{code}.pkl")
    if os.path.exists(out): return out
    p = fetch(url, os.path.join(RAW, f"{wave}_{code}_" + url.rsplit("/", 1)[1]))
    df = read_any(p); cols = {c.strip(): c for c in df.columns}
    g = lambda k: df[cols[k]] if k in cols else pd.Series([None]*len(df))
    t = pd.DataFrame({"wave": wave, "service": code,
        "est_no": g("事業所番号").astype(str).str.strip().str.translate(Z2H),
        "corp_no": g("法人番号").astype(str).str.strip().str.translate(Z2H),
        "corp_name": g("法人の名称"), "muni_code": g("都道府県コード又は市町村コード").astype(str).str.strip(),
        "pref": g("都道府県名"), "svc_label": g("サービスの種類")})
    t.attrs["sha256"] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    t.to_pickle(out); return out
if __name__ == "__main__":
    man = json.load(open(os.path.join(ROOT, "LEDGERS", "manifest.json")))
    jobs = [(w, c, u) for w, d in man.items() for c, u in d.items()]
    with cf.ThreadPoolExecutor(4) as ex:
        futs = {ex.submit(parse, *j): j for j in jobs}
        for i, f in enumerate(cf.as_completed(futs), 1):
            print(f"[{i}/{len(jobs)}] {futs[f][0]} {futs[f][1]} -> {os.path.basename(f.result())}", flush=True)
