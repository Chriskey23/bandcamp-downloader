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
- Version auf 1.2.0 bump, EXE neu gebaut, GitHub-Release v1.2.0 erstellt (EXE-Asset), alles gepusht (siehe „Erledigt 2026-12-24 – Release v1.2.0“).

## Erledigt (2026-12-24) – FLAC-Album-Download
- **Neues Feature:** Album-Downloads kommen jetzt als ZIP-Archive vom freeDownloadPage und werden ENTSCHEt entpackt – jedes Land im höchstmöglichen Format (FLAC > WAV > ALAC > MP3), nicht mehr nur MP3-128.
- `download_album()` (neu): lädt ZIP, entpackt alle Audio-Dateien (`AUDIO_EXTS`), extrahiert `cover.jpg` als Artwork, taggt jeden Track via `embed_tags()` (inkl. Tracknummer), räumt ZIP + Cover auf.
- `parse_track_filename()` (neu): zerlegt `"Künstler - Album - NN Titel"` in `(Titel, Tracknummer)`; gieriger Regex findet den LETZTEN `" - NN"`-Trenner (Albumnamen können Bindestriche enthalten), En-Dash/Bindestrich nach der Nummer optional (Bandcamp nutzt `01 Titel` ohne Strich).
- `_is_audio()`: `application/zip` als gültiger Content-Type ergänzt.
- `embed_tags()`: Tracknummer-Support für MP3 (TRCK), FLAC (tracknumber), M4A (trkn).
- GUI (`_work`) und CLI nutzen `download_album()` mit Fortschritts-Callback; Statusmeldung zeigt Format an.
- Fortschrittsanzeige fix: Dezimal-MB (`%.1f/%.1f`) statt Ganzzahl (kleine Dateien zeigten sonst „0/0 MB“); Fallback „X MB geladen“ wenn Content-Length fehlt.
- E2E-Test ✓: `https://bandcamp.bandcamp.com/album/you-re-getting-warm` → 1 FLAC (16-bit/44,1 kHz), Tags korrekt (Titel/Track/Artist/Album), Cover eingebettet ✓.
- **Nicht getestet:** Multi-Track-Album (Schema identisch, sollte funktionieren); kein EXE-Release für dieses Feature gebaut.

## Erledigt (2026-12-24) – Redesign-Fixes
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

## Erledigt (2026-12-24) – Release v1.2.0
- `__version__` auf 1.2.0 bump.
- EXE neu gebaut (`dist\bandcamp-downloader.exe`, ~17 MB) und per CLI-Test verifiziert (Album → 1 FLAC, Tags/Format korrekt).
- GitHub-Release **v1.2.0** erstellt (Tag `v1.2.0`), EXE als Asset hochgeladen.
- Alle lokalen Commits (`d1d637d` Übergabe-Workflow, FLAC-Feature, Release-Commits) auf `origin/main` gepusht.

## Erledigt (2026-12-24) – FLAC-Analyse externer Downloader-Seiten (keine Code-Änderung)
- Nutzerfrage: Wie bekommen bandcampdownloader.app und ytiz.xyz FLAC, wenn Bandcamp nur MP3-128 liefert? Testfall: `https://djselphi.bandcamp.com/track/vida-r-pida`.
- **Ergebnis:** Der Track existiert bei Bandcamp NUR als mp3-128 (Stream-Token ist formatspezifisch signiert, URL-Tausch `mp3-128`→`flac` ergibt 403). Original-Stream verifiziert: exakt 128 kbps.
- **ytiz.xyz:** Backend (Flask auf Fly.io, Repo https://github.com/tizerk/ytiz) lädt den besten verfügbaren Stream und konvertiert per FFmpeg. Direkt-Test: `/api/download` + `/api/file_send` → 36,9 MB FLAC (24-bit/44,1 kHz) aus 3,2 MB MP3-128 – nur verlustfreier Wrapper, KEIN Qualitätsgewinn.
- **bandcampdownloader.app:** Hat gar keine FLAC-Option, nur MP3 128/320 (laut `_site_script.js`).
- **Entschieden:** Wir behalten das beste verfügbare Originalformat; keine MP3→FLAC-Konvertierung. Der Downloader verhält sich bereits korrekt.
- Debug-Dateien (`_probe_*.py`, `_ytiz_bundle.js`, `_site_script.js`, HTML-Dumps) gelöscht; Arbeitsverzeichnis sauber.

## Erledigt (2026-12-24) – EXE-Icon auf offizielles Bandcamp-Logo
- `bandcamp.ico` durch offizielles Bandcamp-Logo ersetzt (türkis `#1DA0C3`, schräger Balken auf Weiß), 7 Größen (16–256 px), 8.631 Bytes. Altes Icon gesichert: `_tmp\bandcamp.ico.bak`; 1024-px-Vorschau: `_tmp\bandcamp_1024.png`.
- **Wichtig:** PyInstaller cached die EXE – bei nur geänderter Icon-Datei bleibt die alte EXE stehen (und laufende App-Instanzen sperren sie). Lösung: `build\` + `dist\` löschen bzw. laufende Prozesse beenden, dann clean rebuild.
- EXE neu gebaut (`dist\bandcamp-downloader.exe`, ~18 MB), alle 7 Icon-Größen per Byte-Abgleich in der EXE verifiziert.
- Nicht gepusht (wie usual, bis Nutzer es sagt).

## Erledigt (2026-12-24) – Cover-Qualität verbessert
- Nutzerwunsch: schärferes/besseres Cover in der GUI-Vorschau.
- **Ursache gefunden:** `fetch_cover_bytes()` probierte zuerst Size-Codes 344/638/1200/161 – diese liefern HTTP 404 (existieren nicht!). Gültige Codes: 1 (1600×1600, ~5,6 MB, beste Qualität), 0 (1600×1600, ~1,9 MB), 10 (1200), 5 (700), 2 (350), 4 (300), 9 (210), 7 (150), 8 (124), 6/3 (100).
- Fixes in `bandcamp_downloader.py`:
  - Default-Sizes auf `(1, 0, 10, 5, 2, 4)` korrigiert – Code 1 zuerst (3× mehr JPEG-Daten als Code 0 bei gleicher Auflösung).
  - GUI-Preview nutzt jetzt `sizes=(1, 0, 5)` und resizet 1600×1600 → 280×280 LANCZOS (vorher 200×200 aus Code 0 bzw. 404-Umweg).
  - Placeholder-Cover auf 280×280 vergrößert; Fenster 720×540 / minsize 620×500 angepasst.
  - **DPI-Awareness** (neu, `_enable_dpi_awareness()` in `main()`): `SetProcessDpiAwarenessContext(-4)` (Per-Monitor-v2) bzw. Fallback `SetProcessDPIAware()` – bei Windows-Skalierung >100 % rendert Tk native Pixel → scharfe Bilder/Text statt unscharfem Upscaling.
- Verifiziert: Test-Link `vida-r-pida` → Code 1 direkt, 5.748.554 Bytes, 1600×1600 ✓; GUI-Smoketest mit echter `mainloop()` ohne Fehler ✓. `_test_cover_sizes.py` gelöscht.
- **Nur lokal committed, NICHT gepusht.** EXE in `dist\` ist noch OHNE diese Änderungen.

## Offene Punkte
- Keine. Arbeitsverzeichnis sauber, Release online, alles gepusht.
- **Nicht getestet:** Multi-Track-Album (Schema identisch zum getesteten 1-Track-Album, sollte funktionieren).

## Erledigt (2026-12-24) – GUI-Umbau: modernes dunkles Design + Cover-Vorschau
- GUI-Komplettumbau in `bandcamp_downloader.py`: dunkles Farbschema, abgerundete Ecken, Hover-Effekte, größere Fenstergröße, modernes Aussehen.
- **Live-Vorschau:** Bei Eingabe eines Tracks/Albums werden sofort Cover (200×200), Künstler, Titel+Album und erkannte Formate angezeigt (`_preview_worker` → `self.after(0, ...)` → `_show_preview`).
- **Thread-Bug fix:** `ImageTk.PhotoImage` darf NUR im Main-Thread erzeugt werden (Sonst `RuntimeError: main thread is not in main loop`, wurde vorher von `except Exception: pass` geschluckt). Fix: `_preview_worker` liefert PIL-Bild (`Image.open(BytesIO(data))`) zurück, `ImageTk.PhotoImage()` entsteht erst in `_show_preview()` im Main-Thread.
- **Tkinter-Falle:** `tk.Label(width=…, height=…)` rechnet in Zeichen, nicht Pixel. Placeholder-Cover jetzt als festes 200×200-PIL-Bild via `ImageTk.PhotoImage`; Label ohne width/height.
- **Neue Dependency:** Pillow → `requirements.txt` angepasst; EXE dadurch ~35 MB (vorher ~18 MB).
- `fetch_cover_bytes()` refaktoriert (gibt Bytes zurück, PIL-Konvertierung im Aufrufer).
- Verifiziert: `python bandcamp_downloader.py` + Test-Link → Cover, „DJ Selphi / Vida Rápida“, „Format: MP3-128“ erscheinen korrekt; EXE-Start ✓; CLI-Download ✓.
- **Nur lokal committed, NICHT gepusht** (wie usual, bis Nutzer es sagt).
- **Wichtig für GUI-Tests:** Nach `after()`-Callback-Tests mit Thread-Workern nicht nur manuell `update()`-loopen – echte `mainloop()` verwenden (`app.after(N, app.quit); app.mainloop()`), sonst werden Worker-Callbacks nie verarbeitet.