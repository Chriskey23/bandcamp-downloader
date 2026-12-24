# -*- coding: utf-8 -*-
# Probe 3: 1) stream_redirect mit fremdem enc-Parameter (Bezahl-Album)
#          2) statdownload mit zusaetzlichen Parametern
import re, json, sys, html as html_mod
import requests
from urllib.parse import urlparse, parse_qs

def probe(url, encs=("flac", "mp3-320", "mp3-v0", "alac", "wav")):
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"
    r = s.get(url, timeout=30)
    print("=" * 60)
    print("URL:", url, "->", r.status_code)
    if r.status_code != 200:
        return
    text = html_mod.unescape(r.text)
    idx2 = text.find('data-audiourl="')
    if idx2 < 0:
        print("  kein data-audiourl"); return
    au, _ = json.JSONDecoder().raw_decode(text[idx2 + len('data-audiourl="'):])
    base = au.get("mp3-128")
    if not base:
        print("  keine mp3-128 URL"); return
    q = parse_qs(urlparse(base).query)
    print("  Basis-stream_redirect:", base[:120])
    from urllib.parse import urlencode
    for enc in encs:
        params = {k: v[0] for k, v in q.items()}
        params["enc"] = enc
        u = urlparse(base)
        newurl = "%s://%s%s?%s" % (u.scheme, u.netloc, u.path, urlencode(params))
        try:
            rr = s.get(newurl, allow_redirects=True, stream=True, timeout=60)
            loc = rr.headers.get("Location", "")
            fin = rr.url
            ct = rr.headers.get("Content-Type", "")
            cl = rr.headers.get("Content-Length", "?")
            # Bei Redirect-Kette: erst finale URL prüfen
            print("  enc=%-10s -> %s | final=%s | ct=%s | len=%s" % (
                enc, rr.status_code, fin[:90], ct, cl))
            rr.close()
        except Exception as e:
            print("  enc=%-10s -> FEHLER %s" % (enc, e))
    # statdownload Varianten
    fdp_idx = text.find('freeDownloadPage&quot;') 
    m = re.search(r'"freeDownloadPage":"([^"]+)"', text)
    if m:
        fdp = m.group(1).replace("\\/", "/")
        qs = parse_qs(urlparse(fdp).query)
        host = urlparse(fdp).netloc
        for extra in ("&.rand=1234&.vrs=1&path=download", ""):
            u2 = "https://%s/statdownload/album?enc=flac&id=%s&fsig=%s&ts=%s%s" % (
                host, qs.get("id", [""])[0], qs.get("fsig", [""])[0], qs.get("ts", [""])[0], extra)
            try:
                r2 = s.get(u2, timeout=30)
                print("  statdownload(%s): %s | %s" % (extra or "plain", r2.status_code, r2.text[:300]))
            except Exception as e:
                print("  statdownload-Fehler:", e)

for u in sys.argv[1:]:
    try:
        probe(u)
    except Exception as e:
        print("FEHLER", u, e)