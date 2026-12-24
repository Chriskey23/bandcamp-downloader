# Probe 21: Varianten fuer FLAC-Download-URL
import sys, json, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
html = s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text
m = re.search(r'data-tralbum="([^"]+)"', html)
data = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&'))
ti = data['trackinfo'][0]
base = ti['file']['mp3-128']
hash_ = 'f3c672e463e37d65c6bafe8885c5066a'

variants = {
  'stream+flac (Path-Replace)': base.replace('/stream/', '/download/').replace('/mp3-128/', '/flac/'),
  'stream+flac, nur Encoding-Path': base.replace('/mp3-128/', '/flac/'),
  'download+flac, token weglassen': base.replace('/stream/', '/download/').replace('/mp3-128/', '/flac/').split('?')[0] + '?p=0&ts=1798209898&t=f6703c86aceaccbdc84f946118d262bee70589cb',
  'stream+flac, t-Parameter auf /flac/?': base.replace('/mp3-128/', '/flac/') + '&x=1',
}
for name, url in variants.items():
    try:
        r = s.get(url, headers={'Range': 'bytes=0-15'}, timeout=20)
        magic = r.content[:4]
        print(name, '->', r.status_code, 'magic:', magic, 'len:', len(r.content))
    except Exception as e:
        print(name, '-> ERR', e)

# FLAC-Magic ist typically 'fLaC'; MP3 bei 128kbps startet oft mit ID3 oder 0xFFF8/0xFFF3
# Teste auch: t-Parameter ist evtl. HMAC von Pfad -> pruefe sha1/hmac rateversuche
import hashlib, hmac
ts = '1798209898'
t_val = 'f6703c86aceaccbdc84f946118d262bee70589cb'
token = '1798209898_bba8ed261c8eb1fb3d3105c34b0d86963415c19f'
tok_hash = token.split('_')[1]
print('sha1(ts)?', hashlib.sha1(ts.encode()).hexdigest() == tok_hash)
print('sha1(hash+ts)?', hashlib.sha1((hash_+ts).encode()).hexdigest() == tok_hash)
print('sha1(ts+hash)?', hashlib.sha1((ts+hash_).encode()).hexdigest() == tok_hash)
print('sha1(t)?', hashlib.sha1(t_val.encode()).hexdigest() == tok_hash)
