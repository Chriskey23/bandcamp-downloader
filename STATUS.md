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
- Version `1.1.0` eingeführt (`__version__` in `bandcamp_downloader.py`, im Fenstertitel angezeigt), GitHub-Release `v1.1.0` mit EXE-Asset.

## Erledigt (2026-12-24)
- Downloader-Fixes für das Bandcamp-Redesign in `bandcamp_downloader.py`:
  - `stream_url_for_track`: liest Stream-URLs primär aus `info['trackinfo'][0]['file']` (der `current`-Block enthält kein `file`-Feld mehr); Fallback auf `current.file` für Abwärtskompatibilität.
  - `get_download_urls`: Regex auf `download/(?:track|album)\?` erweitert (freeDownloadPage liefert jetzt `download/album?`).
  - `fetch_audio`: statdownload-Ersetzung via `re.sub(r'/download/(track|album)', ...)`; robusteres JSON-Parsing.
  - `get_album_track_urls`: nutzt `title_link` statt `/track/<track_id>` (numerische IDs liefern teils 404).
  - CLI-`print`: UnicodeEncodeError abgefangen (Emojis in Dateinamen vs. cp1252-Konsole).
- Getestet: Paid-Track (mp3-128, 4,52 MB) ✓, Gratis-Album mit 22 Tracks ✓, Tags + APIC-Cover via mutagen verifiziert ✓.
- `_debug_stat.py` und `_probe.py` (temporäre Debug-Skripte) gelöscht.

## Übergabe-Workflow (Kontextverwaltung)
- STATUS.md ist die einzige Quelle für Projektstand und Konventionen. Jede Agent-Session beginnt mit dem Lesen dieser Datei.
- Wenn der Kontext einer Session sich dem Limit nähert oder die Session verwirrt wirkt: Neue Session im selben Projekt erstellen, deren Erst-Prompt auf diese Datei verweist (Inhalt übernehmen), alte Session löschen.
- Nach jedem Arbeitsabschluss: STATUS.md aktualisieren (Commit lokal, Push nur auf Nachfrage).
- Technical Notes:
  - PowerShell 5.1: keine komplexen Inline-`python -c`-Kommandos (ParserError); Skriptdatei schreiben. `.ps1`-Dateien ohne UTF-8-BOM werden als ANSI gelesen → ASCII-only oder BOM verwenden.
  - `git credential fill` über PowerShell-Pipe funktioniert nicht; stattdessen Temp-Datei mit `protocol=https\r\nhost=github.com\r\n\r\n` schreiben und per `cmd /c "git credential fill < datei"` lesen (Token steht in `password=`-Zeile).
  - GitHub-API-Uploads: POST `/releases` mit Bearer-Token, Asset via `upload_url` (Platzhalter abschneiden) + `Content-Type: application/octet-stream`.
  - EXE-Build: `python -m PyInstaller --noconfirm bandcamp-downloader.spec` (~18 MB, ~20 s).

## Offene Punkte
- Keine.