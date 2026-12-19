#!/usr/bin/env python3
"""Erzeugt die Firebase-Variante der App aus dem Master.

  src/cafe-notes.html  (Master, läuft allein/lokal, auch als Claude-Artifact-Vorschau)
        + tools/fb_patches.json  (25 Ersetzungen: Firebase-Login, Firestore, Passwort-Reset ...)
  =>  app/src/main/assets/index.html  (APK + GitHub Pages)

Aufruf:   python3 tools/mkfb.py          schreibt die Datei
          python3 tools/mkfb.py --check  prüft nur, ob sie aktuell ist (Exit 1 wenn nicht)

Wenn eine Ersetzung nicht mehr passt (weil der Master an genau dieser Stelle geändert wurde),
bricht das Skript mit der betroffenen Nummer ab: dann den "old"-Text in tools/fb_patches.json
an den neuen Master anpassen (und "new" entsprechend).
"""
import json, sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
src = (R / "src/cafe-notes.html").read_text(encoding="utf8")
patches = json.loads((R / "tools/fb_patches.json").read_text(encoding="utf8"))
s = src
for n, p in enumerate(patches, 1):
    c = s.count(p["old"])
    if c != 1:
        sys.exit(f"Ersetzung {n}: Anker kommt {c}x vor (erwartet 1x):\n{p['old'][:200]}")
    s = s.replace(p["old"], p["new"], 1)
out = R / "app/src/main/assets/index.html"
if "--check" in sys.argv:
    ok = out.exists() and out.read_text(encoding="utf8") == s
    print("aktuell" if ok else "VERALTET – python3 tools/mkfb.py ausführen")
    sys.exit(0 if ok else 1)
out.write_text(s, encoding="utf8")
print(len(s), "Bytes ->", out.relative_to(R))
