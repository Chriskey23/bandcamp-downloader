# -*- coding: utf-8 -*-
# Probe 2: data-audiourl (raw_decode), encodings_id, statdownload-Test fuer Bezahl-Alben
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
        print("kein data-tralbum"); return
    info, _ = json.JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
    ti = info.get("trackinfo") or []
    if ti:
        t0 = ti[0]
        print("  encodings_id:", t0.get("encodings_id"), "| track_id:", t0.get("track_id"),
              "| is_downloadable:", t0.get("is_downloadable"),
              "| encoding_error:", t0.get("encoding_error"),
              "| encoding_pending:", t0.get("encoding_pending"),
              "| streaming:", str(t0.get("streaming"))[:80])
    print("  current.download_pref:", str((info.get("current") or {}).get("download_pref"))[:200])
    # data-audiourl per raw_decode
    idx2 = text.find('data-audiourl="')
    if idx2 >= 0:
        try:
            au, _ = json.JSONDecoder().raw_decode(text[idx2 + len('data-audiourl="'):])
            print("  data-audiourl Keys:", list(au.keys()))
            for k, v in au.items():
                print("    ", k, "->", str(v)[:100])
        except json.JSONDecodeError as e:
            print("  data-audiourl Fehler:", e)
    else:
        print("  kein data-audiourl")
    # freeDownloadPage-Formate + statdownload-Variante
    fdp = info.get("freeDownloadPage")
    if fdp:
        p = s.get(fdp, timeout=30)
        pt = html_mod.unescape(p.text)
        from urllib.parse import urlparse, parse_qs
        encs = []
        for u in re.findall(r'"url":"(https://[a-z0-9.]+\.bandcamp\.com/download/(?:track|album)\?[^"]+)"', pt):
            enc = parse_qs(urlparse(u).query).get("enc", [""])[0]
            if enc and enc not in encs:
                encs.append(enc)
        print("  freeDownloadPage-Formate:", encs)
        if info.get("encodings_id") or (ti and ti[0].get("encodings_id")):
            eid = info.get("encodings_id") or (ti[0].get("encodings_id") if ti else None)
            host = "popplers5.bandcamp.com"
            m = re.search(r'https://([a-z0-9]+)\.bandcamp\.com/download\?', fdp)
            if m: host = m.group(1) + ".bandcamp.com"
            u2 = "https://%s/statdownload/album?enc=flac&id=%s&fsig=%s&ts=%s" % (
                host, info["current"]["id"], parse_qs(urlparse(fdp).query).get("fsig", [""])[0],
                parse_qs(urlparse(fdp).query).get("ts", [""])[0])
            try:
                r2 = s.get(u2, timeout=30)
                print("  statdownload-Test:", r2.status_code, str(r2.text)[:200])
            except Exception as e:
                print("  statdownload-Fehler:", e)

for u in sys.argv[1:]:
    try:
        probe(u)
    except Exception as e:
        print("FEHLER", u, e)