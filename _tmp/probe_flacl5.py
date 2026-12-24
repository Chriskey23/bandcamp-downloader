# Probe 5: fsig/ts/track_id im HTML finden + statdownload-Hosts systematisch testen
import requests, re, sys, random

s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0"
url = sys.argv[1] if len(sys.argv) > 1 else "https://sylvie-music.bandcamp.com/album/new-season"
r = s.get(url, timeout=30)
text = r.text
print("Status:", r.status_code, "| Laenge:", len(text))

for token in ["fsig", "album_id", "track_id", "encodings_id"]:
    hits = list(re.finditer(token, text))
    print(f"'{token}': {len(hits)} Treffer")
    for m in hits[:5]:
        a, b = max(0, m.start() - 80), min(len(text), m.end() + 120)
        print("   ...", text[a:b].replace("\n", " "), "...")

# stream_redirect-Parameter extrahieren
m = re.search(r'stream_redirect\?([^"]+)"', text)
params = {}
if m:
    from urllib.parse import parse_qsl
    params = dict(parse_qsl(m.group(1)))
print("stream_redirect-Params:", {k: v[:40] for k, v in params.items()})

track_id = params.get("track_id", "")
ts = params.get("ts", "")
fsig = params.get("t", "")  # t-Param als fsig-Kandidat? nein, fsig woanders

# fsig-Variante aus t-Param probieren; auch ohne fsig
hosts = ["bandcamp.com", "www.bandcamp.com", "sylvie-music.bandcamp.com",
         "popplers5.bandcamp.com", "s1.bandcamp.com", "s10.bandcamp.com"]
variants = [
    ("mit t als fsig", f"enc=flac&id={track_id}&fsig={fsig}&ts={ts}&path=download&.rand=123&.vrs=1"),
    ("ohne fsig", f"enc=flac&id={track_id}&ts={ts}&path=download&.rand=123&.vrs=1"),
]
for label, qs in variants:
    print(f"=== Variante: {label} ===")
    for host in hosts:
        u = f"https://{host}/statdownload?{qs}"
        try:
            rr = s.get(u, timeout=30)
            body = rr.text[:200].replace("\n", " ")
            print(f"  {host}: {rr.status_code} | {body}")
        except Exception as e:
            print(f"  {host}: FEHLER {e}")