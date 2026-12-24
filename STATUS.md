# STATUS – Bandcamp-Downloader

> Interne Projektakte gegen schnellen Kontextverlust. Bei jedem Arbeitsabschluss aktualisieren.

## Projektübersicht
- **Was:** Bandcamp-Downloader – dunkle tkinter-GUI + CLI, lädt Tracks/Alben in Originalqualität, setzt ID3-Tags + APIC-Cover via mutagen.
- **Hauptdatei:** `bandcamp_downloader.py`
- **Build:** `bandcamp-downloader.spec` (PyInstaller), Icon `bandcamp.ico`, Ausgabe `dist\`.

## Konventionen
- **Nicht automatisch pushen** – nur auf explizite Aufforderung des Nutzers.
- Arbeits Sprache: **Deutsch**.
- Kein `run_python` für HTTP-Tests (Sandbox hat kein Netzwerk) – stattdessen `shell_command` im Projektordner; bei komplexem Code Skriptdatei statt `python -c` (PowerShell-Parserproblem).
- GUI-Titelleiste: dunkel via DWM; in `_use_dark_titlebar` ist `self.update()` VOR `GetParent` aufzurufen – Reihenfolge ist wichtig!
- Download-Ordner: `Downloads\Bandcamp` (Konstante `DOWNLOAD_DIR`), Format-Präferenz flac > wav > alac > mp3-v0 > mp3-320 > mp3-128.

## Letzter Commit
- `b053ab5` – EXE-Icon: offizieller Bandcamp-Logo (mehrstufige ICO, 16-256px) – gepusht.

## Erledigt (2026-12-24)
- Downloader-Fixes für das Bandcamp-Redesign in `bandcamp_downloader.py`:
  - `stream_url_for_track`: liest Stream-URLs primär aus `info['trackinfo'][0]['file']` (der `current`-Block enthält kein `file`-Feld mehr); Fallback auf `current.file` für Abwärtskompatibilität.
  - `get_download_urls`: Regex auf `download/(?:track|album)\?` erweitert (freeDownloadPage liefert jetzt `download/album?`).
  - `fetch_audio`: statdownload-Ersetzung via `re.sub(r'/download/(track|album)', ...)`; robusteres JSON-Parsing.
  - `get_album_track_urls`: nutzt `title_link` statt `/track/<track_id>` (numerische IDs liefern teils 404).
  - CLI-`print`: UnicodeEncodeError abgefangen (Emojis in Dateinamen vs. cp1252-Konsole).
- Getestet: Paid-Track (mp3-128, 4,52 MB) ✓, Gratis-Album mit 22 Tracks ✓, Tags + APIC-Cover via mutagen verifiziert ✓.
- `_debug_stat.py` und `_probe.py` (temporäre Debug-Skripte) gelöscht.

## Offene Punkte
- [ ] EXE unter `dist\` ist veraltet (vor den Fixes gebaut) – ggf. mit PyInstaller neu bauen (Nutzer-Zustimmung einholen).
- [ ] Commit der Fixes committen und (auf Rückfrage) pushen.