# Probe 4: Suche im rohen Album-HTML nach FLAC-Tokens (ausserhalb data-tralbum)
import requests, re, sys

s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0"
url = sys.argv[1] if len(sys.argv) > 1 else "https://sylvie-music.bandcamp.com/album/new-season"
r = s.get(url, timeout=30)
text = r.text
print("Status:", r.status_code, "| Laenge:", len(text))
hits = list(re.finditer(r'flac', text, re.IGNORECASE))
print("Treffer 'flac':", len(hits))
seen = set()
for m in hits[:60]:
    a, b = max(0, m.start() - 150), min(len(text), m.end() + 150)
    snippet = text[a:b].replace("\n", " ")
    key = re.sub(r'[^a-z]', '', snippet.lower())[:60]
    if key in seen:
        continue
    seen.add(key)
    print("...", snippet, "...")
    print("-" * 90)