# Probe 7: token-/download-Buttons im HTML
import sys, re, html as html_mod
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
t = html_mod.unescape(s.get('https://3rdavenue.bandcamp.com/track/remedy-hot-tuneik-remix-2', timeout=30).text)
# Alle Vorkommen von 'token'
toks = set(re.findall(r'"[a-zA-Z_]*token[a-zA-Z_]*":"[^"]{0,80}', t))
print('token-keys:', len(toks))
for x in sorted(toks)[:20]:
    print(' ', x[:120])
# download-link Kontext (data-Attribute?)
for m in list(re.finditer(r'download-link', t))[:5]:
    print('CTX:', t[max(0,m.start()-400):m.start()+100].replace('\n',' ')[-500:])
    print()
