# -*- coding: utf-8 -*-
# Probe: Warum bekommt man bei manchen Alben nur mp3-128?
# Dumpt relevante Felder aus data-tralbum + freeDownloadPage-Formate.
import re, json, sys, html as html_mod
import requests

def probe(url):
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"
    r = s.get(url, timeout=30)
    print("=" * 60)
    print("URL:", url, "->", r.status_code)
    if r.status_code != 200:
        return
    text = html_mod.unescape(r.text)
    idx = text.find('data-tralbum="')
    if idx < 0:
        print("kein data-tralbum")
        return
    try:
        info, _ = json.JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
    except json.JSONDecodeError as e:
        print("tralbum-JSON Fehler:", e)
        return
    print("freeDownloadPage:", str(info.get("freeDownloadPage"))[:120])
    # Alle Keys, die interessant sein Koennten
    for k in sorted(info.keys()):
        lk = k.lower()
        if any(t in lk for t in ("download", "encod", "audio", "quality", "price")):
            v = info[k]
            print("  INFO-KEY %s = %s" % (k, str(v)[:200]))
    ti = info.get("trackinfo") or []
    if ti:
        t0 = ti[0]
        print("  trackinfo[0] keys:", sorted(t0.keys()))
        print("  trackinfo[0]['file']:", {k: v[:80] for k, v in (t0.get("file") or {}).items()})
    cur = info.get("current") or {}
    print("  current keys:", sorted(cur.keys()))
    # data-audiourl Attribut (Redesign)
    for am in re.finditer(r'data-audiourl="([^"]*)"', text):
        try:
            au = json.loads(am.group(1))
            print("  data-audiourl:", {k: v[:70] for k, v in au.items()})
        except Exception as e:
            print("  data-audiourl Parse-Fehler:", e)
        break
    # freeDownloadPage -> Formate listen
    fdp = info.get("freeDownloadPage")
    if fdp:
        p = s.get(fdp, timeout=30)
        pt = html_mod.unescape(p.text)
        encs = re.findall(r'"url":"(https://[a-z0-9.]+\.bandcamp\.com/download/(?:track|album)\?[^"]+)"', pt)
        from urllib.parse import urlparse, parse_qs
        found = []
        for u in encs:
            enc = parse_qs(urlparse(u).query).get("enc", [""])[0]
            if enc not in found:
                found.append(enc)
        print("  freeDownloadPage-Formate:", found)

for u in sys.argv[1:]:
    try:
        probe(u)
    except Exception as e:
        print("FEHLER", u, e)