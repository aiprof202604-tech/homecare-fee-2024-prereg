"""Build the wave manifest (wave date -> file URL) for selected service codes
from the MHLW open-data page. Reads only the HTML page; never opens data files."""
import re, html, json, sys, urllib.request
PAGE = "https://www.mhlw.go.jp/stf/kaigo-kouhyou_opendata.html"
CODES = ["110", "130"]
def build(page_html):
    t = html.unescape(page_html)
    heads = [(m.start(), int(m.group(1)), int(m.group(2)))
             for m in re.finditer(r'(20\d\d)年\s*([0-9０-９]+)月末時点', t)]
    heads = [(p, y, int(str(mo).translate(str.maketrans('０１２３４５６７８９','0123456789')))) for p, y, mo in heads]
    out = {}
    for i, (p, y, mo) in enumerate(heads):
        end = heads[i+1][0] if i+1 < len(heads) else len(t)
        block = t[p:end]
        for code in CODES:
            m = re.search(r'href="([^"]+)"[^>]*>\s*' + code + r'_', block)
            if m:
                out.setdefault(f"{y}-{mo:02d}", {})[code] = "https://www.mhlw.go.jp" + m.group(1)
    return dict(sorted(out.items()))
if __name__ == "__main__":
    req = urllib.request.Request(PAGE, headers={"User-Agent": "hn-manifest/1.0"})
    man = build(urllib.request.urlopen(req, timeout=120).read().decode("utf-8"))
    json.dump(man, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    for k, v in man.items(): print(k, sorted(v))
