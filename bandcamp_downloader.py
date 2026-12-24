# -*- coding: utf-8 -*-
"""
Bandcamp-Downloader
Lädt Tracks/Alben von Bandcamp in Originalqualität (FLAC > WAV > ALAC > MP3).
Enthält Kernlogik, Tag-Einbetten (mutagen) und tkinter-GUI.
"""
import ctypes
import html as html_mod
import json
import os
import re
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from urllib.parse import urlparse, parse_qs, quote

import requests

try:
    from mutagen.id3 import ID3, TIT2, TPE1, TALB, TRCK, APIC, ID3NoHeaderError
    from mutagen.flac import FLAC, Picture
    from mutagen.mp4 import MP4, MP4Cover
    MUTAGEN_OK = True
except ImportError:
    MUTAGEN_OK = False

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

# Format-Präferenz (höchste Qualität zuerst)
FORMAT_PREFERENCE = ["flac", "wav", "alac", "mp3-v0", "mp3-320", "mp3-128"]

EXT_BY_ENC = {
    "flac": ".flac",
    "wav": ".wav",
    "alac": ".m4a",
    "aac": ".m4a",
    "mp3-v0": ".mp3",
    "mp3-320": ".mp3",
    "mp3-128": ".mp3",
}


class BandcampError(Exception):
    pass


def make_session():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "*/*"})
    return s


def sanitize(name):
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip().rstrip(". ")[:180]


def get_trackinfo(session, track_url):
    """Lädt eine Track-Seite und liefert (data-tralbum-dict, finale URL)."""
    r = session.get(track_url, timeout=30, allow_redirects=True)
    r.raise_for_status()
    text = html_mod.unescape(r.text)
    idx = text.find('data-tralbum="')
    if idx < 0:
        raise BandcampError("Keine data-tralbum-Daten auf der Seite gefunden.")
    try:
        info, _ = json.JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
    except json.JSONDecodeError:
        raise BandcampError("Konnte Track-Metadaten nicht lesen.")
    info["_album_name"] = _extract_album_name(text)
    return info, r.url


def _extract_album_name(page_html):
    """Album-Name aus dem application/ld+json-Block (zuverlässigste Quelle)."""
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', page_html, re.S)
    if not m:
        return ""
    try:
        d = json.loads(m.group(1))
    except json.JSONDecodeError:
        return ""
    if d.get("@type") == "MusicAlbum":
        return d.get("name") or ""
    in_album = d.get("inAlbum")
    if isinstance(in_album, dict):
        return in_album.get("name") or ""
    if isinstance(in_album, list) and in_album:
        first = in_album[0]
        if isinstance(first, dict):
            return first.get("name") or ""
    return ""


def get_free_download_url(session, track_url):
    """Extrahiert die freeDownloadPage-URL aus der Track-Seite."""
    r = session.get(track_url, timeout=30)
    r.raise_for_status()
    text = html_mod.unescape(r.text)
    m = re.search(r'"freeDownloadPage":"(https://bandcamp\.com/download\?[^"]+)"', text)
    if not m:
        return None
    return m.group(1)


def get_download_urls(session, free_download_url):
    """Liefert {enc: url} für alle angebotenen Downloads."""
    page = html_mod.unescape(session.get(free_download_url, timeout=30).text)
    urls = {}
    for u in re.findall(r'"url":"(https://[a-z0-9.]+\.bandcamp\.com/download/track\?[^"]+)"', page):
        enc = parse_qs(urlparse(u).query).get("enc", [""])[0].lower()
        if enc and enc not in urls:
            urls[enc] = u
    return urls


def pick_format(download_urls):
    """Wählt die beste Qualität gemäß FORMAT_PREFERENCE."""
    for fmt in FORMAT_PREFERENCE:
        if fmt in download_urls:
            return fmt, download_urls[fmt]
    if download_urls:
        enc, url = next(iter(download_urls.items()))
        return enc, url
    raise BandcampError("Keine Download-Formate auf freeDownloadPage gefunden.")


def _is_audio(resp):
    ct = resp.headers.get("Content-Type", "")
    return resp.status_code == 200 and (ct.startswith("audio") or "octet-stream" in ct)


def fetch_audio(session, url, progress_cb=None, dest_path=None, chunk=256 * 1024):
    """
    Lädt eine Audiodatei. Direkt-URL -> oft 403 'Download Expired',
    dann /statdownload/track-Variante -> retry_url -> echte Audiodaten.
    progress_cb(geladene_bytes, gesamt_bytes_oder_-1)
    """
    r = session.get(url, stream=True, timeout=60)
    if not _is_audio(r):
        r.close()
        stat_url = url.replace("/download/track", "/statdownload/track")
        r2 = session.get(stat_url, timeout=60)
        if r2.status_code != 200:
            raise BandcampError("Download fehlgeschlagen (HTTP %d)." % r2.status_code)
        body = r2.text.strip()
        body = re.sub(r'^var\s+_statDL_result\s*=\s*', '', body).rstrip().rstrip(';')
        try:
            j = json.loads(body)
        except json.JSONDecodeError:
            raise BandcampError("Statdownload-Antwort nicht lesbar.")
        retry = j.get("retry_url")
        if not retry:
            raise BandcampError("Bandcamp: %s" % (j.get("errortype") or "kein retry_url"))
        r = session.get(retry, stream=True, timeout=60)
        if not _is_audio(r):
            raise BandcampError("Unerwartete Antwort (HTTP %d)." % r.status_code)

    total = int(r.headers.get("Content-Length") or -1)
    tmp = dest_path + ".part" if dest_path else None
    try:
        if tmp:
            done = 0
            with open(tmp, "wb") as f:
                for chunk_data in r.iter_content(chunk_size=chunk):
                    f.write(chunk_data)
                    done += len(chunk_data)
                    if progress_cb:
                        progress_cb(done, total)
            os.replace(tmp, dest_path)
        else:
            buf = []
            done = 0
            for chunk_data in r.iter_content(chunk_size=chunk):
                buf.append(chunk_data)
                done += len(chunk_data)
                if progress_cb:
                    progress_cb(done, total)
            data = b"".join(buf)
            return data
    finally:
        r.close()
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
    return None


def download_cover(session, art_id, dest_dir):
    """Cover von f4.bcbits.com/img/<art_id>_<größe>.jpg; Größen durchprobieren."""
    if not art_id:
        return None
    for size in (1200, 638, 344, 161, 0):
        url = "https://f4.bcbits.com/img/a%s_%d.jpg" % (art_id, size)
        try:
            r = session.get(url, timeout=30)
        except requests.RequestException:
            continue
        if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"):
            path = os.path.join(dest_dir, "cover_%s.jpg" % art_id)
            with open(path, "wb") as f:
                f.write(r.content)
            return path
    return None


def track_meta(info):
    """Liefert Metadaten-Dict aus data-tralbum JSON."""
    cur = info.get("current", {}) if isinstance(info, dict) else {}
    title = cur.get("title") or ""
    if not title:
        tracks = info.get("trackinfo") or []
        if tracks and isinstance(tracks[0], dict):
            title = tracks[0].get("title") or ""
    return {
        "artist": info.get("artist") or "",
        "album": info.get("_album_name") or "",
        "title": title,
        "track_id": cur.get("track_id") or "",
        "art_id": info.get("art_id") if isinstance(info, dict) else None,
    }


def embed_tags(path, meta, cover_path):
    """Bettet Metadaten + Cover ein (MP3: ID3, FLAC: Vorbis, M4A: MP4)."""
    if not MUTAGEN_OK:
        return
    with_cover = None
    if cover_path and os.path.exists(cover_path):
        with open(cover_path, "rb") as f:
            with_cover = f.read()
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".mp3":
            try:
                tags = ID3(path)
            except ID3NoHeaderError:
                tags = ID3()
            tags.add(TIT2(encoding=3, text=[meta["title"]]))
            tags.add(TPE1(encoding=3, text=[meta["artist"]]))
            tags.add(TALB(encoding=3, text=[meta["album"]]))
            if with_cover:
                tags.add(APIC(encoding=3, mime="image/jpeg", type=3, desc="Cover", data=with_cover))
            tags.save(path, v2_version=3)
        elif ext == ".flac":
            f = FLAC(path)
            f["title"] = meta["title"]
            f["artist"] = meta["artist"]
            f["album"] = meta["album"]
            if with_cover and not f.pictures:
                pic = Picture()
                pic.type = 3
                pic.mime = "image/jpeg"
                pic.desc = "Cover"
                pic.data = with_cover
                f.add_picture(pic)
            f.save()
        elif ext in (".m4a", ".mp4"):
            m = MP4(path)
            m["\xa9nam"] = meta["title"]
            m["\xa9ART"] = meta["artist"]
            m["\xa9alb"] = meta["album"]
            if with_cover:
                m["covr"] = [MP4Cover(with_cover, imageformat=MP4Cover.FORMAT_JPEG)]
            m.save()
    except Exception:
        pass  # Taggen darf den Download nie kaputtmachen


def stream_url_for_track(session, track_url):
    """
    kompletter Ablauf für einen Track:
    gibt (download_url, fmt, info) zurück; download_url kann None sein
    (dann Fallback auf info['current']['file']['mp3-128']).
    """
    info, final_url = get_trackinfo(session, track_url)
    free_url = get_free_download_url(session, final_url)
    if free_url:
        urls = get_download_urls(session, free_url)
        if urls:
            fmt, dl_url = pick_format(urls)
            return dl_url, fmt, info
    # Fallback: Streaming-URL aus trackinfo
    cur = info.get("current", {})
    files = cur.get("file", {}) or {}
    for k in ("mp3-320", "mp3-v0", "aac", "aac-hi", "mp3-128"):
        if k in files:
            return files[k], k, info
    return None, None, info


def extension_for(fmt, content_type):
    if content_type:
        ct = content_type.lower()
        if "flac" in ct:
            return ".flac"
        if "wav" in ct or "x-wav" in ct:
            return ".wav"
        if "mp4" in ct or "aac" in ct or "m4a" in ct:
            return ".m4a"
        if "mpeg" in ct or "mp3" in ct:
            return ".mp3"
    return EXT_BY_ENC.get((fmt or "").lower(), ".mp3")


def download_track(session, track_url, dest_dir, progress_cb=None):
    """Lädt einen einzelnen Track herunter. Gibt Pfad zur Datei zurück."""
    dl_url, fmt, info = stream_url_for_track(session, track_url)
    meta = track_meta(info)
    cover_path = download_cover(session, meta.get("art_id"), dest_dir)

    if dl_url:
        # Endung primär per Content-Type bestimmen
        probe_headers = {}
        ext = None
        # erst laden, dann ext ermitteln: wir schreiben in tmp und benennen um
        base = sanitize("%s - %s - %s" % (meta["artist"], meta["album"], meta["title"])) \
            if meta["album"] else sanitize("%s - %s" % (meta["artist"], meta["title"]))
        path = os.path.join(dest_dir, base + extension_for(fmt, None))
        fetch_audio(session, dl_url, progress_cb=progress_cb, dest_path=path)
    else:
        path = os.path.join(dest_dir, sanitize("%s - %s" % (meta["artist"], meta["title"])) + ".mp3")
        fetch_audio(session, track_url, progress_cb=progress_cb, dest_path=path)

    embed_tags(path, meta, cover_path)
    if cover_path and os.path.exists(cover_path):
        try:
            os.remove(cover_path)
        except OSError:
            pass
    return path


def get_album_track_urls(session, album_url):
    """Für Album-Seiten: Liste von Track-URLs."""
    r = session.get(album_url, timeout=30)
    r.raise_for_status()
    text = html_mod.unescape(r.text)
    idx = text.find('data-tralbum="')
    info, _ = json.JSONDecoder().raw_decode(text[idx + len('data-tralbum="'):])
    tracks = info.get("trackinfo") or []
    if not tracks:
        raise BandcampError("Album lädt nichts.")
    base = re.sub(r'/album/[^/]*.*$', '', album_url).rstrip('/')
    urls = []
    for t in tracks:
        tid = t.get("track_id")
        if tid:
            urls.append("%s/track/%s" % (base, tid))
    if not urls:
        raise BandcampError("Keine Track-IDs gefunden.")
    return urls


def is_album_url(url):
    return "/album/" in urlparse(url).path


# ---------------------------- GUI ----------------------------

def config_path():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, "bandcamp-downloader")
    if not os.path.isdir(d):
        os.makedirs(d)
    return os.path.join(d, "config.json")


def load_config():
    try:
        with open(config_path(), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg):
    try:
        with open(config_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f)
    except Exception:
        pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        # Dunkles Farbschema
        self._bg = "#1e1e1e"
        self._bg2 = "#2d2d30"
        self._fg = "#e0e0e0"
        self._accent = "#4ea1ff"
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background=self._bg, foreground=self._fg,
                        fieldbackground=self._bg2, bordercolor=self._bg,
                        troughcolor=self._bg2)
        style.configure("TFrame", background=self._bg)
        style.configure("TLabel", background=self._bg, foreground=self._fg)
        style.configure("TEntry", fieldbackground=self._bg2, foreground=self._fg,
                        insertcolor=self._fg, bordercolor=self._bg2)
        style.configure("TButton", background=self._bg2, foreground=self._fg,
                        bordercolor=self._bg)
        style.map("TButton", background=[("active", "#3f3f46")])
        style.configure("Horizontal.TProgressbar", background=self._accent,
                        troughcolor=self._bg2)
        self.configure(bg=self._bg)
        self.title("Bandcamp Downloader")
        self.geometry("560x240")
        self.resizable(False, False)
        self._use_dark_titlebar()
        cfg = load_config()
        default_dir = os.path.join(os.path.expanduser("~"), "Downloads", "Bandcamp")
        self.dest_dir = tk.StringVar(value=cfg.get("dest_dir", default_dir))
        self.url_var = tk.StringVar()
        self.busy = False

        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Bandcamp-Link (Track oder Album):").pack(anchor="w")
        row = ttk.Frame(frm)
        row.pack(fill="x", pady=(2, 8))
        ent = ttk.Entry(row, textvariable=self.url_var)
        ent.pack(side="left", fill="x", expand=True)
        ent.focus_set()
        ttk.Button(row, text="Download", command=self.start).pack(side="left", padx=(8, 0))

        row2 = ttk.Frame(frm)
        row2.pack(fill="x", pady=(0, 8))
        ttk.Label(row2, textvariable=self.dest_var_text()).pack(side="left")
        ttk.Button(row2, text="Ordner wählen...", command=self.choose_dir).pack(side="right")

        self.progress = ttk.Progressbar(frm, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(4, 4))
        self.status = ttk.Label(frm, text="Bereit.", foreground="#9a9a9a")
        self.status.pack(anchor="w")

        self.bind("<Return>", lambda e: self.start())

    def dest_var_text(self):
        class _V:
            def __init__(self, outer):
                self.outer = outer

            def __str__(self):
                return "Ziel: %s" % self.outer.dest_dir.get()
        self._dv = _V(self)
        return self._dv

    def choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.dest_dir.get() or os.path.expanduser("~"))
        if d:
            self.dest_dir.set(d)
            save_config({"dest_dir": d})

    def _use_dark_titlebar(self):
        """Stellt die Titelleiste unter Windows 10/11 auf dunkel um (DWM)."""
        if not sys.platform.startswith("win"):
            return
        try:
            # Fenster erst realisieren, sonst ignoriert DWM den Aufruf
            self.update()
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            value = ctypes.c_int(1)
            # Attribut 20: Windows 11; Fallback 19: ältere Windows-10-Builds
            for attr in (20, 19):
                try:
                    result = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                        hwnd, attr, ctypes.byref(value), ctypes.sizeof(value))
                    if result == 0:
                        break
                except OSError:
                    continue
        except Exception:
            pass

    def set_status(self, text, busy=True):
        self.status.config(text=text, foreground="#9a9a9a" if not busy else self._accent)

    def start(self):
        if self.busy:
            return
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Fehlt", "Bitte einen Bandcamp-Link eingeben.")
            return
        if "bandcamp.com" not in url:
            if not url.startswith("http"):
                url = "https://" + url
        dest = self.dest_dir.get() or os.path.join(os.path.expanduser("~"), "Downloads", "Bandcamp")
        os.makedirs(dest, exist_ok=True)
        self.busy = True
        self.progress["value"] = 0
        self.set_status("Lade...")
        threading.Thread(target=self._work, args=(url, dest), daemon=True).start()

    def _progress_cb(self, done, total):
        if total and total > 0:
            pct = done * 100 // total
            self.after(0, lambda: self.progress.config(value=pct))
            self.after(0, lambda: self.set_status("Lade... %d%% (%.1f MB)" % (pct, done / 1e6)))

    def _work(self, url, dest):
        session = make_session()
        try:
            if is_album_url(url):
                self.after(0, lambda: self.set_status("Album erkannt, lade Trackliste..."))
                track_urls = get_album_track_urls(session, url)
                n = len(track_urls)
                for i, tu in enumerate(track_urls, 1):
                    self.after(0, lambda i=i: self.set_status("Track %d/%d..." % (i, n)))
                    download_track(session, tu, dest, progress_cb=self._progress_cb)
                self.after(0, lambda: self._done("Fertig: %d Tracks." % n))
            else:
                download_track(session, url, dest, progress_cb=self._progress_cb)
                self.after(0, lambda: self._done("Fertig!"))
        except Exception as e:
            self.after(0, lambda: self._fail(str(e)))

    def _done(self, msg):
        self.busy = False
        self.progress["value"] = 100
        self.set_status(msg + "  ->  " + self.dest_dir.get(), busy=False)

    def _fail(self, msg):
        self.busy = False
        self.progress["value"] = 0
        self.set_status("Fehler: " + msg, busy=False)
        messagebox.showerror("Download-Fehler", msg)


def main():
    if len(sys.argv) > 1:
        # CLI-Modus: bandcamp_downloader.py <url> [zielordner]
        dest = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
            os.path.expanduser("~"), "Downloads", "Bandcamp")
        os.makedirs(dest, exist_ok=True)
        s = make_session()
        urls = get_album_track_urls(s, sys.argv[1]) if is_album_url(sys.argv[1]) else [sys.argv[1]]
        for u in urls:
            p = download_track(s, u, dest)
            print("OK:", p)
    else:
        App().mainloop()


if __name__ == "__main__":
    main()