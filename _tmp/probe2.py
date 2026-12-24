# Probe 2: HTML nach Download-URLs durchsuchen
import sys, re
sys.path.insert(0, '.')
from bandcamp_downloader import make_session

s = make_session()
t = s.get('https://3rdavenue.bandcamp.com/album/fragments-vol-11-free-download', timeout=30).text
print('len', len(t))
print('freeDownloadPage vorkommen:', t.count('freeDownloadPage'))
for m in re.finditer(r'freeDownloadPage', t):
    print(repr(t[m.start()-50:m.start()+200]))
    break
urls = re.findall(r'https://[^\s"\\<>]+?/download/(?:track|album)\?[^\s"\\<>]+', t)
print('download-URLs:', len(urls))
for u in sorted(set(urls))[:8]:
    print(' ', u[:140])
