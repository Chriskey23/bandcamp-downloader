# -*- coding: utf-8 -*-
"""
Bandcamp-Downloader
Lädt Tracks/Alben von Bandcamp in Originalqualität (FLAC > WAV > ALAC > MP3).
Enthält Kernlogik, Tag-Einbetten (mutagen) und tkinter-GUI.
"""
import ctypes
import html as html_mod
import io
import json
import os
import re
import sys
import shutil
import threading
import tkinter as tk
import zipfile
from tkinter import messagebox, ttk
from urllib.parse import urlparse, parse_qs, quote

import requests

try:
    from mutagen.id3 import ID3, TIT2, TPE1, TALB, TRCK, APIC, ID3NoHeaderError
    from mutagen.flac import FLAC, Picture
    from mutagen.mp4 import MP4, MP4Cover
    MUTAGEN_OK = True
except ImportError:
    MUTAGEN_OK = False

# Pillow wird nur für die Cover-Vorschau in der GUI benötigt
try:
    from PIL import Image, ImageDraw, ImageFont, ImageTk
    PIL_OK = True
except ImportError:
    ImageDraw = ImageFont = None
    PIL_OK = False


def _placeholder_cover_image(size=(280, 280)):
    """Erzeugt ein Platzhalter-Bild (Notensymbol auf dunklem Grund).

    So hat das Cover-Feld immer eine feste Pixelgroesse, unabhaengig
    von den Text-Massen der tkinter-Labels (width/height zaehlen dort
    sonst in Zeichen, nicht Pixel!).
    """
    img = Image.new("RGB", size, "#262b33")
    draw = ImageDraw.Draw(img)
    font = None
    for fname in ("segoeui.ttf", "arial.ttf"):
        try:
            font = ImageFont.truetype(fname, 84)
            break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()
    draw.text((size[0] // 2, size[1] // 2), "\u266a", fill="#6b7681",
              anchor="mm", font=font)
    return img

__version__ = "1.2.0"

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
    for u in re.findall(r'"url":"(https://[a-z0-9.]+\.bandcamp\.com/download/(?:track|album)\?[^"]+)"', page):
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
    """Prüft, ob die Antwort eine audiostreamable Antwort ist.

    Achtung: freeDownloadPage liefert Album-ZIP-Archive mit Content-Type
    application/zip – die sind für den Album-Download genauso gültig."""
    ct = resp.headers.get("Content-Type", "")
    return resp.status_code == 200 and (
        ct.startswith("audio") or "octet-stream" in ct or "application/zip" in ct)


def fetch_audio(session, url, progress_cb=None, dest_path=None, chunk=256 * 1024):
    """
    Lädt eine Audiodatei. Direkt-URL -> oft 403 'Download Expired',
    dann /statdownload/track-Variante -> retry_url -> echte Audiodaten.
    progress_cb(geladene_bytes, gesamt_bytes_oder_-1)
    """
    r = session.get(url, stream=True, timeout=60)
    if not _is_audio(r):
        r.close()
        stat_url = re.sub(r'/download/(track|album)', r'/statdownload/\1', url)
        r2 = session.get(stat_url, timeout=60)
        if r2.status_code != 200:
            raise BandcampError("Download fehlgeschlagen (HTTP %d)." % r2.status_code)
        body = r2.text.strip()
        body = re.sub(r'^var\s+_statDL_result\s*=\s*', '', body).rstrip().rstrip(';')
        j = None
        for candidate in (body, body.strip('{}"')):
            try:
                j = json.loads(candidate)
                break
            except json.JSONDecodeError:
                continue
        if not isinstance(j, dict):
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


# Gültige Bandcamp-Bildcodes (getestet): 0 = Original (1600x1600),
# 10 = 1200, 5 = 700, 2 = 350, 4 = 300, 9 = 210, 7 = 150, 8 = 124, 6/3 = 100.
# Achtung: 344/638/1200/161 liefern HTTP 404 – diese Codes existieren nicht!
# Code 1 ist 1600x1600 wie Code 0, hat aber meist deutlich mehr JPEG-Daten
# (hoehere Qualitaet) -> zuerst probieren, Code 0 als Fallback.
def fetch_cover_bytes(session, art_id, sizes=(1, 0, 10, 5, 2, 4)):
    """Lädt das Cover-Bild (Bytes); probiert Größen von groß nach klein durch."""
    if not art_id:
        return None
    for size in sizes:
        url = "https://f4.bcbits.com/img/a%s_%d.jpg" % (art_id, size)
        try:
            r = session.get(url, timeout=30)
        except requests.RequestException:
            continue
        if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"):
            return r.content
    return None


def download_cover(session, art_id, dest_dir):
    """Cover als JPG speichern; Größen durchprobieren (siehe fetch_cover_bytes)."""
    data = fetch_cover_bytes(session, art_id)
    if not data:
        return None
    path = os.path.join(dest_dir, "cover_%s.jpg" % art_id)
    with open(path, "wb") as f:
        f.write(data)
    return path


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
            if meta.get("tracknum"):
                tags.add(TRCK(encoding=3, text=[str(meta["tracknum"])]))
            if with_cover:
                tags.add(APIC(encoding=3, mime="image/jpeg", type=3, desc="Cover", data=with_cover))
            tags.save(path, v2_version=3)
        elif ext == ".flac":
            f = FLAC(path)
            f["title"] = meta["title"]
            f["artist"] = meta["artist"]
            f["album"] = meta["album"]
            if meta.get("tracknum"):
                f["tracknumber"] = str(meta["tracknum"])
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
            if meta.get("tracknum"):
                m["trkn"] = [(meta["tracknum"], 0)]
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
    # Fallback: Streaming-URL aus trackinfo. Seit dem Bandcamp-Redesign steht
    # 'file' nicht mehr in info['current'], sondern in info['trackinfo'][0].
    files = {}
    trackinfo = info.get("trackinfo") or []
    if trackinfo and isinstance(trackinfo[0], dict):
        files = trackinfo[0].get("file", {}) or {}
    if not files:
        files = (info.get("current", {}) or {}).get("file", {}) or {}
    for k in FORMAT_PREFERENCE + ["aac", "aac-hi"]:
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
        # Titel-Link ist der zuverlässige Pfad; /track/<id> liefert seit
        # dem Redesign teils 404.
        link = t.get("title_link") or ""
        tid = t.get("track_id")
        if link:
            urls.append(base + link)
        elif tid:
            urls.append("%s/track/%s" % (base, tid))
    if not urls:
        raise BandcampError("Keine Track-IDs gefunden.")
    return urls


def is_album_url(url):
    return "/album/" in urlparse(url).path


# ---------------------------- Album-ZIP-Download ----------------------------

AUDIO_EXTS = (".flac", ".wav", ".alac", ".m4a", ".mp4", ".mp3")


def parse_track_filename(stem):
    """Zerlegt "bandcamp - Album - 01 Titel" bzw. "01 - Titel" in (Titel, Tracknummer)."""
    s = stem.strip()
    low = s.lower()
    prefix = "bandcamp - "
    if low.startswith(prefix):
        s = s[len(prefix):]
    # Gierig: der letzte " - NN"-Trenner separiert Track von Titel; Bandcamp nutzt "Album - NN Titel" (ohne Strich)
    m = re.match(r"^(.*) - (\d{1,3})\s*[\u2013-]?\s*(.*)$", s)
    if m:
        try:
            return m.group(3).strip(), int(m.group(2))
        except (IndexError, ValueError):
            pass
    m = re.match(r"^(\d{1,3})\s*[-\u2013]\s*(.*)$", s)
    if m:
        try:
            return m.group(2).strip(), int(m.group(1))
        except (IndexError, ValueError):
            pass
    return s, None


def download_album(session, album_url, dest_dir, progress_cb=None):
    """Lädt ein komplettes Album als ZIP und entpackt alle Tracks.

    freeDownloadPage liefert ein ZIP mit allen Tracks im gewählten Format
    (bevorzugt FLAC) – deutlich höhere Qualität als die MP3-128-Streaming-URLs.
    Das ZIP enthält zusätzlich cover.jpg, das als Artwork eingebettet wird."""
    info, final_url = get_trackinfo(session, album_url)
    free_url = get_free_download_url(session, final_url)
    if not free_url:
        raise BandcampError("Keine Download-Seite für dieses Album gefunden.")
    urls = get_download_urls(session, free_url)
    if not urls:
        raise BandcampError("Keine Download-Formate gefunden.")
    fmt, dl_url = pick_format(urls)

    album_name = info.get("_album_name") or ""
    zip_path = os.path.join(dest_dir, sanitize(album_name or "album") + ".zip")
    fetch_audio(session, dl_url, progress_cb=progress_cb, dest_path=zip_path)

    audio_files = []
    cover_path = None
    with zipfile.ZipFile(zip_path) as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            base = os.path.basename(name)
            if not base or base.startswith("."):
                continue
            ext = os.path.splitext(base)[1].lower()
            if ext in (".jpg", ".jpeg"):
                target = os.path.join(dest_dir, base)
                cover_path = target
            elif ext in AUDIO_EXTS:
                target = os.path.join(dest_dir, base)
                audio_files.append(target)
            else:
                continue  # z. B. instructions.mp3.memfrob überspringen
            if os.path.exists(target):
                os.remove(target)
            with zf.open(name) as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)

    artist = info.get("artist") or ""
    for audio_path in sorted(audio_files):
        stem = os.path.splitext(os.path.basename(audio_path))[0]
        title, tracknum = parse_track_filename(stem)
        meta = {"artist": artist, "album": album_name, "title": title,
                "tracknum": tracknum}
        embed_tags(audio_path, meta, cover_path)

    if cover_path and os.path.exists(cover_path):
        try:
            os.remove(cover_path)
        except OSError:
            pass
    try:
        os.remove(zip_path)
    except OSError:
        pass
    return len(audio_files), fmt


# ---------------------------- GUI ----------------------------

# Fester Zielordner: Songs landen automatisch in Downloads\Bandcamp
DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Bandcamp")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        # Modernes dunkles Farbschema
        self._bg = "#14161a"
        self._bg2 = "#1f2329"
        self._fg = "#f2f3f5"
        self._fg_dim = "#9aa4ad"
        self._accent = "#1da0c3"
        self._accent_hover = "#28bce4"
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
        style.configure("Horizontal.TProgressbar", background=self._accent,
                        troughcolor=self._bg2, bordercolor=self._bg)
        self.configure(bg=self._bg)
        self.title(f"Bandcamp Downloader {__version__}")
        self.geometry("720x540")
        self.minsize(620, 500)
        self._use_dark_titlebar()
        self.url_var = tk.StringVar()
        self.busy = False
        self._cover_photo = None
        self._previewed_url = None
        self._preview_running = False
        self._preview_timer = None

        frm = ttk.Frame(self, padding=16)
        frm.pack(fill="both", expand=True)

        # Kopfbereich
        head = ttk.Frame(frm)
        head.pack(fill="x", pady=(0, 12))
        ttk.Label(head, text="Bandcamp Downloader",
                  font=("Segoe UI", 15, "bold")).pack(side="left")
        ttk.Label(head, text="  v" + __version__,
                  foreground=self._fg_dim).pack(side="left", pady=(7, 0))

        # URL-Eingabe mit Download-Button
        row = ttk.Frame(frm)
        row.pack(fill="x", pady=(0, 14))
        self.entry = ttk.Entry(row, textvariable=self.url_var,
                               font=("Segoe UI", 10))
        self.entry.pack(side="left", fill="x", expand=True, ipady=5)
        self.entry.focus_set()
        self.dl_btn = tk.Button(row, text="  Download  ", command=self.start,
                                bg=self._accent, fg="#ffffff",
                                activebackground=self._accent_hover,
                                activeforeground="#ffffff",
                                relief="flat", bd=0, cursor="hand2",
                                font=("Segoe UI", 10, "bold"))
        self.dl_btn.pack(side="left", padx=(10, 0))
        self.dl_btn.bind("<Enter>", lambda e: self.dl_btn.config(bg=self._accent_hover))
        self.dl_btn.bind("<Leave>", lambda e: self.dl_btn.config(bg=self._accent))

        # Vorschau-Karte: Cover + Metadaten
        card = tk.Frame(frm, bg=self._bg2)
        card.pack(fill="x", pady=(0, 12))
        inner = tk.Frame(card, bg=self._bg2)
        inner.pack(fill="x", padx=14, pady=14)
        # Platzhalter-Cover immer als festes 280x280-Bild (sonst waechst
        # das Label in tkinter-Masseneinheiten auf die ganze Karte an)
        self._placeholder_img = None
        if PIL_OK:
            self._placeholder_img = ImageTk.PhotoImage(_placeholder_cover_image())
        self.cover_label = tk.Label(inner, bg=self._bg2,
                                    image=self._placeholder_img if self._placeholder_img else "",
                                    text="" if self._placeholder_img else "\u266a",
                                    fg=self._fg_dim,
                                    font=("Segoe UI", 40),
                                    width=0 if self._placeholder_img else 26,
                                    height=0 if self._placeholder_img else 9)
        self.cover_label.pack(side="left")
        info = tk.Frame(inner, bg=self._bg2)
        info.pack(side="left", fill="both", expand=True, padx=(16, 0))
        self.lbl_artist = tk.Label(info, text="Cover & Infos", anchor="w",
                                   bg=self._bg2, fg=self._fg,
                                   font=("Segoe UI", 13, "bold"))
        self.lbl_artist.pack(fill="x")
        self.lbl_title = tk.Label(info, text="Link einf\u00fcgen, um Vorschau zu laden\n(Track oder Album)",
                                  anchor="w", bg=self._bg2, fg=self._fg_dim,
                                  font=("Segoe UI", 10), justify="left")
        self.lbl_title.pack(fill="x", pady=(4, 10))
        self.lbl_fmt = tk.Label(info, text="", anchor="w", bg=self._bg2,
                                fg=self._accent, font=("Segoe UI", 10, "bold"))
        self.lbl_fmt.pack(fill="x")

        self.progress = ttk.Progressbar(frm, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(4, 4))
        self.status = ttk.Label(frm, text="Bereit.", foreground=self._fg_dim)
        self.status.pack(anchor="w")

        self.bind("<Return>", lambda e: self.start())
        self.url_var.trace_add("write", self._on_url_change)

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
        self.status.config(text=text, foreground=self._fg_dim if not busy else self._accent)

    # ---------------- Link-Vorschau (Cover + Metadaten) ----------------

    def _on_url_change(self, *args):
        """Lädt die Vorschau automatisch kurze Zeit nach der Eingabe."""
        if self._preview_timer is not None:
            try:
                self.after_cancel(self._preview_timer)
            except ValueError:
                pass
            self._preview_timer = None
        url = self.url_var.get().strip()
        if not url or url == self._previewed_url:
            return
        self._preview_timer = self.after(700, self._load_preview)

    def _load_preview(self):
        self._preview_timer = None
        if self._preview_running:
            return
        url = self.url_var.get().strip()
        if not url or "bandcamp.com" not in url:
            return
        self._preview_running = True
        threading.Thread(target=self._preview_worker, args=(url,), daemon=True).start()

    def _preview_worker(self, url):
        try:
            if is_album_url(url):
                self.after(0, lambda: self._show_preview(url, None, "Album",
                                                         "Album-Link erkannt – es werden alle Tracks geladen.",
                                                         ""))
                return
            session = make_session()
            info, final_url = get_trackinfo(session, url)
            meta = track_meta(info)
            fmt = ""
            try:
                _dl_url, fmt, _info = stream_url_for_track(session, final_url)
            except Exception:
                pass
            cover = None
            if PIL_OK and meta.get("art_id"):
                data = fetch_cover_bytes(session, meta["art_id"], sizes=(1, 0, 5))
                if data:
                    try:
                        img = Image.open(io.BytesIO(data))
                        # Original ist 1600x1600 -> scharf auf 280x280 downsamplen
                        img = img.resize((280, 280), Image.LANCZOS)
                        # Wichtig: PIL-Bild als Rohdaten zurueckgeben und
                        # PhotoImage erst im Main-Thread erzeugen
                        # (Tkinter erlaubt Tk-Objekte nur aus der main loop).
                        cover = img
                    except Exception:
                        cover = None
            self.after(0, lambda: self._show_preview(
                url, cover, meta.get("artist") or "Unbekannt",
                meta.get("title") or "", meta.get("album") or "",
                ("Format: %s" % fmt.upper()) if fmt else ""))
        except Exception:
            pass
        finally:
            self._preview_running = False

    def _show_preview(self, url, cover, artist, title, album="", fmt=""):
        self._previewed_url = url
        if cover is not None:
            self._cover_photo = ImageTk.PhotoImage(cover)
            self.cover_label.config(image=self._cover_photo)
        else:
            self._cover_photo = None
            self.cover_label.config(image=self._placeholder_img or "",
                                    text="" if self._placeholder_img else "\u266a")
        self.lbl_artist.config(text=artist)
        self.lbl_title.config(text=title + (("\n" + album) if album else ""))
        self.lbl_fmt.config(text=fmt)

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
        dest = DOWNLOAD_DIR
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
        else:
            # Gesamtgröße unbekannt (Content-Length fehlt) -> nur geladene MB zeigen
            self.after(0, lambda: self.set_status("Lade... %.1f MB geladen" % (done / 1e6)))

    def _work(self, url, dest):
        session = make_session()
        try:
            if is_album_url(url):
                self.after(0, lambda: self.set_status("Album erkannt, lade ZIP..."))
                n, fmt = download_album(session, url, dest, progress_cb=self._progress_cb)
                self.after(0, lambda: self._done("Fertig: %d Tracks (%s)." % (n, fmt.upper())))
            else:
                download_track(session, url, dest, progress_cb=self._progress_cb)
                self.after(0, lambda: self._done("Fertig!"))
        except Exception as e:
            self.after(0, lambda: self._fail(str(e)))

    def _done(self, msg):
        self.busy = False
        self.progress["value"] = 100
        self.set_status(msg + "  ->  " + DOWNLOAD_DIR, busy=False)

    def _fail(self, msg):
        self.busy = False
        self.progress["value"] = 0
        self.set_status("Fehler: " + msg, busy=False)
        messagebox.showerror("Download-Fehler", msg)


def _enable_dpi_awareness():
    """Macht das Fenster DPI-bewusst (nur Windows).

    Ohne DPI-Awareness skaliert Windows das gesamte Fenster bei
    Bildschirmskalierung >100 % hoch -> das Cover wird unscharf.
    Mit DPI-Awareness rendert Tk native Pixel -> scharfe Bilder/Text.
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes
        try:
            # Per-Monitor-v2 (beste Option unter Windows 10/11)
            ctypes.windll.shcore.SetProcessDpiAwarenessContext(-4)
        except Exception:
            # Älteres Windows: klassischer System-DPI-Awareness-Aufruf
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def main():
    if len(sys.argv) > 1:
        # CLI-Modus: bandcamp_downloader.py <url> [zielordner]
        dest = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
            os.path.expanduser("~"), "Downloads", "Bandcamp")
        os.makedirs(dest, exist_ok=True)
        s = make_session()
        if is_album_url(sys.argv[1]):
            # Album als ZIP laden: alle Tracks in höchstem Format (FLAC > MP3)
            def _album_cb(done, total):
                # Console kann Emojis (cp1252) nicht ausgeben -> nicht abbrechen
                if total and total > 0:
                    line = "Album: %.1f/%.1f MB" % (done / 1e6, total / 1e6)
                else:
                    # Gesamtgröße unbekannt (Content-Length fehlt) -> nur geladene MB zeigen
                    line = "Album: %.1f MB geladen" % (done / 1e6)
                try:
                    print(line)
                except UnicodeEncodeError:
                    pass
            n, fmt = download_album(s, sys.argv[1], dest, progress_cb=_album_cb)
            print('OK: Album "%s" – %d Tracks (%s)' % (os.path.basename(dest), n, fmt.upper()))
        else:
            p = download_track(s, sys.argv[1], dest)
            # Console kann Emojis (cp1252) nicht ausgeben -> nicht abbrechen
            try:
                print("OK:", p)
            except UnicodeEncodeError:
                print("OK:", p.encode(sys.stdout.encoding, "replace").decode(sys.stdout.encoding))
    else:
        _enable_dpi_awareness()
        App().mainloop()


if __name__ == "__main__":
    main()