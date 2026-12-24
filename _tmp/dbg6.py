# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
info, final = bd.get_trackinfo(s, "https://bandcamp.bandcamp.com/track/warm-2")
ti = info.get("trackinfo") or []
if ti and isinstance(ti[0], dict):
    files = ti[0].get("file", {}) or {}
    print("file-Keys:", list(files.keys()))
    for k, v in files.items():
        print("  ", k, "=", str(v)[:100])
print("album_url:", info.get("album_url"))
