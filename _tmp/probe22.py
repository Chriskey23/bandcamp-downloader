# Probe 22: Hash-Struktur der Stream-URL knacken + Legacy-UA-Test + 403-Body
import sys, json, re, hashlib, hmac
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
html = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
m = re.search(r'data-tralbum="([^"]+)"', html)
data = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&'))
ti = data['trackinfo'][0]
url = ti['file']['mp3-128']
path_hash = 'f3c672e463e37d65c6bafe8885c5066a'
tid = str(ti['track_id'])
enc_id = str(ti['encodings_id'])
ts = '1798209898'

# Kandidaten fuer den Pfad-Hash (md5?)
cands = {
 'md5(tid)': hashlib.md5(tid.encode()).hexdigest(),
 'md5(enc_id)': hashlib.md5(enc_id.encode()).hexdigest(),
 'md5(tid+enc_id)': hashlib.md5((tid+enc_id).encode()).hexdigest(),
 'md5(enc_id+tid)': hashlib.md5((enc_id+tid).encode()).hexdigest(),
 'md5("t"+tid+"e"+enc_id)': hashlib.md5(f"t{tid}e{enc_id}".encode()).hexdigest(),
}
for k, v in cands.items():
    print(k, '=', v, 'MATCH' if v == path_hash else '')

# 403-Body ansehen
r = s.get(url.replace('/mp3-128/', '/flac/'), timeout=20)
print('403 body:', r.text[:400])

# Legacy-UA: bekommt die Seite dann das alte data-tralbum mit allen Encodings?
for ua in ['Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
           'Mozilla/5.0 (Windows NT 6.1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/49.0 Safari/537.36']:
    h2 = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', headers={'User-Agent': ua}, timeout=30).text
    m2 = re.search(r'data-tralbum="([^"]+)"', h2)
    d2 = json.loads(m2.group(1).replace('&quot;', '"').replace('&amp;', '&'))
    fk = list(d2['trackinfo'][0]['file'].keys())
    print('UA', ua[:40], '-> file keys:', fk)
