# 🎵 Bandcamp Downloader

Ein unkomplizierter Downloader für Musik von **Bandcamp** – mit einfacher GUI, Originalqualität und automatischer Einbettung von Metadaten und Cover-Artwork.

![Screenshot der Anwendung](docs/screenshot.png)

## ✨ Funktionen

- **Einfache GUI** auf Basis von tkinter: Bandcamp-Link einfügen, Ordner wählen, auf *Download* klicken – fertig.
- **Originalqualität**: Die Downloads laufen über die `freeDownloadPage` / `statdownload`-Workflow-Adressen von Bandcamp und laden die Dateien in der von Bandcamp bereitgestellten Originalqualität.
- **Intelligente Format-Präferenz**: Das Skript wählt automatisch das beste verfügbare Format in dieser Reihenfolge:
  `FLAC > WAV > ALAC > MP3-V0 > MP3-320 > MP3-128`
- **Album-Support**: Sowohl einzelne Tracks als auch ganze Alben werden unterstützt – beim Album-Link werden alle Tracks automatisch nacheinander geladen.
- **Metadaten & Cover**: Über [mutagen](https://github.com/quodlibet/mutagen) werden Titel-, Interpret- und Album-Informationen sowie das **Cover-Artwork (APIC)** direkt in die Audiodateien eingebettet – bei MP3 als ID3-Tag, bei FLAC als Vorbis-Picture, bei M4A als `covr`-Atom.
- **Wählbarer Download-Ordner**: Der Zielordner kann jederzeit über die GUI geändert werden und wird persistent in der Konfigurationsdatei gespeichert:
  `%APPDATA%\bandcamp-downloader\config.json`
  (Standard-Ziel: `Downloads\Bandcamp`)

## 🚀 Verwendung

### Variante 1: Fertige .exe (ohne Installation)

Im Ordner [`dist\`](dist) liegt die fertige Anwendung:

```text
dist\bandcamp-downloader.exe
```

Einfach starten, Bandcamp-Link einfügen, **Download** klicken. Es wird keine Installation und kein Python benötigt.

> Hinweis: Da die .exe gebuildete Einzel-datei ist, kann das erste Starten etwas dauern.

### Variante 2: Python-Quelle

Voraussetzungen: Python 3 und die Abhängigkeiten aus [requirements.txt](requirements.txt):

```bash
pip install -r requirements.txt
```

Dann die GUI starten:

```bash
python bandcamp_downloader.py
```

Alternativ gibt es einen **Kommandozeilen-Modus**:

```bash
python bandcamp_downloader.py <bandcamp-url> [zielordner]
```

Beispiel:

```bash
python bandcamp_downloader.py https://kuenstler.bandcamp.com/album/beispielalbum
```

## 🔨 Selbst builden (PyInstaller)

Um die Anwendung selbst als .exe zu bauen:

```bash
pip install pyinstaller
pyinstaller bandcamp-downloader.spec
```

Die fertige Datei findet sich anschließend unter `dist\bandcamp-downloader.exe`.

Alternativ ohne die Spec-Datei:

```bash
pyinstaller --onefile --windowed --name bandcamp-downloader bandcamp_downloader.py
```

## 📦 Abhängigkeiten

| Paket     | Zweck                                          |
|-----------|------------------------------------------------|
| `requests`| HTTP-Requests für Seiten und Audiodateien     |
| `mutagen` | Einbetten von Metadaten und Cover (optional – ohne `mutagen` läuft der Download trotzdem, nur ohne Tags) |

## 📄 Lizenz

Privates Projekt – Nutzung wie gewünscht. 🎧