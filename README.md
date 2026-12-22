# accelith-charts

Chart-Vorlage und Chart-Skripte für die Social-Media-Posts von Accelith.

Maßgeblich für Farben und Schriften ist die Notion-Seite „Accelith Brand und Typografie“, für Post-Typen und Regeln das Wiki „Reichweite: Social-Media-Prozesse“.

## Aufbau

- `accelith_style.py`: Vorlage (Navy-Hintergrund, Gold als Akzent, Playfair Display und DM Sans, 1600 × 900 px)
- `cards.py`: Karten im Format 4:5 (Kennzahl mit Satz und Quelle, oder Textkarte) für Tagespost, Research Posts, Zitate und Persönliches
- `video.py`: animierte Linien-Charts als MP4 in 4:5, 9:16 oder 16:9
- `data.py`: Zugriff auf die Daten (Shiller, Federal Reserve, BLS, Yahoo Finance, Kenneth French, Damodaran)
- `fetch_data.py` und `.github/workflows/data-sync.yml`: täglicher Datenabruf (GitHub Action „Data sync“, gestartet von cron-job.org täglich 04:23 UTC, überwacht über healthchecks.io und Issues mit Label „fehler“) nach `data/`; Zinsen kommen von der Federal Reserve (H.15), Verbraucherpreise vom Bureau of Labor Statistics, nicht von FRED (dessen Bedingungen erlauben Speichern und Weitergabe nicht), die Dateien in `data/fred/` tragen nur noch die gewohnten FRED-Kürzel; die Cloud-Aufgaben erreichen die Quellen nicht direkt, wohl aber dieses Repository
- `data/catalog.json`: alle gespiegelten Datensätze mit Titel, Quelle, Quellseite und letzter Beobachtung
- `charts/build_savings_page.py` und `site/savings.html`: interaktiver Chart für die Startseite von accelith.com (100 US-Dollar im Monat über 30 Jahre in Aktien, Anleihen, Sparkonto und Bargeld, nach Inflation, Monatsdaten aus Shiller und Federal Reserve H.15), per GitHub Pages ausgeliefert und als iframe eingebunden; wird bei jedem Data sync neu gebaut
- `charts/series_line.py`: allgemeiner Linien-Chart aus einer oder zwei Zins- oder Preisreihen aus `data/fred/` (16:9 oder 4:5)
- `charts/`: ein Skript je Chart
- `fonts/`: Schriften unter der SIL Open Font License (Lizenztexte liegen bei)
- `posts/JJJJ-MM/`: veröffentlichte Bilder und Videos, abgerufen von Buffer
- `output/`: Arbeitsdateien (nicht im Repository)

## Nutzung

```
pip install -r requirements.txt
python charts/growth_10k_since_1950.py
python charts/growth_10k_since_1950_video.py 4x5
python charts/growth_10k_since_1950_video.py 9x16 preview
```

Mit `preview` entstehen statt des Videos einzelne Standbilder zur Kontrolle. Für Videos wird ffmpeg benötigt.

Das Bild liegt danach in `output/`. Jede Zahl im Begleittext eines Posts wird vor der Veröffentlichung an der Quelle geprüft.
