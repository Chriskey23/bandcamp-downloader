# Probe 20: encodings_id + free_album_download Werte + Download-API-Varianten testen
import sys, json, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
html = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
m = re.search(r'data-tralbum="([^"]+)"', html)
data = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&'))
ti = data['trackinfo'][0]
print('encodings_id =', ti['encodings_id'])
print('free_album_download =', ti['free_album_download'])
print('has_free_download =', ti['has_free_download'])
print('is_downloadable =', ti['is_downloadable'])
print('encoding_pending =', ti['encoding_pending'])
print('license =', ti['license_type'])
stream_url = ti['file']['mp3-128']
print('stream_url =', stream_url)

# URL-Parameter parsen
from urllib.parse import urlparse, parse_qs
p = urlparse(stream_url)
q = parse_qs(p.query)
print('query keys:', {k: v for k, v in q.items()})

# Test: encoding-Wechsel im Pfad, aber Token neu berechnen ist nicht moeglich.
# Stattdessen: gibt es einen Endpoint, der frische Stream-URLs fuer andere Encodings liefert?
# Bekannte Kandidaten:
for url in [
    f"https://bandcamp.com/api/tralbum/1/initial?encodings_id={ti['encodings_id']}",
    f"https://bandcamp.com/api/encodings/1/{ti['encodings_id']}",
    f"https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2/download",
]:
    try:
        r = s.get(url, timeout=20)
        print(url, '->', r.status_code, r.text[:300])
    except Exception as e:
        print(url, '-> ERR', e)
