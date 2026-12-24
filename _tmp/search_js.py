# -*- coding: utf-8 -*-
import re, os
here = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(here, 'tralbum.js'), encoding='utf-8', errors='replace').read()
out = []
for pat in ["stream_redirect", "statdownload", "download?", "/download", "dload", "track_download", "encodings_id", "downloadUrl", "download_url", "paymentUrl", "album_download"]:
    idxs = [m.start() for m in re.finditer(re.escape(pat), text)]
    out.append(pat + " " + str(len(idxs)))
    for i in idxs[:4]:
        out.append("   ..." + text[max(0,i-200):i+250].replace("\n"," ")[:450])
open(os.path.join(here, 'search_result.txt'),'w',encoding='utf-8').write("\n".join(out))
print("done")
