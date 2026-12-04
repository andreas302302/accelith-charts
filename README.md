# accelith-charts

Chart-Vorlage und Chart-Skripte für die Social-Media-Posts von Accelith.

Maßgeblich für Farben und Schriften ist die Notion-Seite „Accelith Brand und Typografie“, für Post-Typen und Regeln das Wiki „Reichweite: Social-Media-Prozesse“.

## Aufbau

- `accelith_style.py`: Vorlage (Navy-Hintergrund, Gold als Akzent, Playfair Display und DM Sans, 1600 × 900 px)
- `data.py`: öffentliche Datenquellen, die aus der Cloud erreichbar sind
- `charts/`: ein Skript je Chart
- `fonts/`: Schriften unter der SIL Open Font License (Lizenztexte liegen bei)
- `output/`: erzeugte Bilder (nicht im Repository)

## Nutzung

```
pip install -r requirements.txt
python charts/growth_10k_since_1950.py
```

Das Bild liegt danach in `output/`. Jede Zahl im Begleittext eines Posts wird vor der Veröffentlichung an der Quelle geprüft.
