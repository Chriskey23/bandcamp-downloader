# -*- coding: utf-8 -*-
"""End-to-End-Test: laedt einen FLAC-Track mit dem echten Downloader-Modul."""
import os, sys
sys.path.insert(0, r"C:\Users\chris\Documents\AI Agent\bandcamp-downloader")
import bandcamp_downloader as bd

s = bd.make_session()
album = "https://bandcamp.bandcamp.com/album/"
urls = bd.get_album_track_urls(s, album)
print("Anzahl Tracks:", len(urls))
dest = os.path.join(os.environ["TEMP"], "bctest")
os.makedirs(dest, exist_ok=True)
path = bd.download_track(s, urls[0], dest)
size = os.path.getsize(path)
with open(path, "rb") as f:
    magic = f.read(4)
print("Datei:", path)
print("Groesse:", size)
print("Magic:", magic)
