# Team-Board – Projektleitfaden für Claude Code

Mitarbeiter-App (deutsche Oberfläche) für ein Restaurant/Café. Der Besitzer schreibt auf **Russisch** – Antworten an ihn auf Russisch, App-Texte auf Deutsch.

## Aufbau
| Pfad | Was |
|---|---|
| `src/cafe-notes.html` | **Master** (eine Datei, ~290 KB, HTML+CSS+JS). Läuft allein mit lokalem Speicher; dient auch als Claude-Artifact-Vorschau. **Hier wird entwickelt.** |
| `tools/mkfb.py` + `tools/fb_patches.json` | Erzeugt aus dem Master die Firebase-Variante (25 Textersetzungen: Login, Firestore, Passwort-Reset, Claude-Ersatz …). |
| `app/src/main/assets/index.html` | **Generiert** (nie von Hand ändern). Wird in die APK gepackt und per GitHub Pages veröffentlicht. |
| `app/src/main/java/de/teamboard/app/` | Kotlin: `MainActivity.kt` (WebView, `AndroidBridge`, nativer KDS-WebView, Benachrichtigungen, Mikrofon), `Updater.kt`. |
| `firestore.rules` | Sicherheitsregeln – **der Besitzer muss sie selbst in der Firebase-Konsole veröffentlichen**. |
| `worker/worker.js` | Cloudflare-Worker für den KI-Assistenten „Schnorki“ (Claude > Gemini > Workers AI). Secrets nur im Cloudflare-Store. |
| `tests/` | Browser-Rauchtest mit Firebase-Mock (`python3 tests/smoke.py`, braucht Playwright + Chromium). |
| `.github/workflows/` | `android.yml` (APK bauen) und `pages.yml` (Web-App veröffentlichen). |

Live: https://nazar465kras-sudo.github.io/teamboard-android/ · Repo: NaZAr465kras-sudo/teamboard-android · Vorschau-Artifact (öffentlich): https://claude.ai/artifact/6hbBGZifppeX6tGX7EGH7q (slug `2e2881a6-ac5a-4100-a538-621d0ce4c5b4`, wird aus `src/cafe-notes.html` veröffentlicht).

## Release-Routine (jede Änderung)
1. Master `src/cafe-notes.html` ändern.
2. Version erhöhen: `APPV="alNN.CCCf"` im Master, **CHANGELOG-Eintrag** (Array oben im Master, deutsch, `{v,d,t:[…]}`), `app/build.gradle.kts` (`versionCode` +1, `versionName` = `0.NN.CCCf`).
   - Schema `Version alNN.CCCf`: NN = Feature-Stufe, CCC = laufende Nummer. Das Kürzel „DSG“ nur nach bestandenem Stress-/DDoS-Test anhängen.
3. `python3 tools/mkfb.py` (bricht mit Nummer ab, wenn ein Anker nicht mehr passt → `fb_patches.json` anpassen). `--check` prüft, ob das Asset aktuell ist.
4. `python3 tests/smoke.py`; bei UI-Änderungen zusätzlich Kontrast/Layout bei 390, 820 und 1280 px in beiden Themes prüfen.
5. Commit + Push auf `main` (löst APK-Build und Pages aus). CI mit `gh run list` prüfen.
   - Pages schlägt manchmal mit „No artifacts named github-pages“ fehl (GitHub-Störung): erneut auslösen `gh api -X POST repos/NaZAr465kras-sudo/teamboard-android/actions/workflows/pages.yml/dispatches -f ref=main`.
6. Vorschau-Artifact aus `src/cafe-notes.html` neu veröffentlichen (Web, APK und Vorschau müssen dieselbe Version haben).

## Feste Regeln des Besitzers
- **API-Schlüssel nie im Chat/Code**, nur im Cloudflare-Secret-Store (`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`).
- Web, APK und Vorschau immer synchron halten; jede Version bekommt einen CHANGELOG-Eintrag.
- Neue Firestore-Sammlungen brauchen eine Regel in `firestore.rules` und der Besitzer muss sie veröffentlichen – das immer ausdrücklich sagen.
- Ehrlich berichten, was nicht auf echten Geräten geprüft wurde (Android-Funktionen sind nur per CI-Build, nicht per Test abgedeckt).

## Technik in Kürze
- Master: DOM-Helfer `h(tag,class,text)`, globaler Zustand `A`, Daten `data.<sammlung>`, Schreiben `put/patch/patchN/del`, `render()` baut die aktuelle Ansicht, `modal()`/`A.mdl`, `toast`, `logA`, `sure(btn,text)` (Zwei-Tipp-Bestätigung).
- Navigation: Tabs `today, orders, planen (heißt „Kalender“), team, ops, help`; Ziele `DL`, Abschnitte `SECS`, `goTop/secGo`. **Module**: nur `cal, news, notes, orders` sind Standard; alle weiteren sind unter Einstellungen → Persönlich (`cfg.mods`, `MODL`, `modOn`) zuschaltbar. Entwickler-Schalter `FL.off` (`off(k)`).
- Team-Einstellungen `PF` (Firestore `config/prefs`, nur Admin schreibt, z. B. `kdsUrl`, `otypes` = Bestelltypen mit Vorlaufzeit).
- Kalender 2.0: Events `{text,date,time,end,allday,kind,rep(d|wd|w|m|y),wd[],until,ex[],rem,sec,…}`, `evHit(e,tag)`.
- Anmeldung (Firebase): E-Mail aus `id` + Passwort-Generation (`gens/{id}`), Passwort-Reset legt per Zweit-App (`"sec"`) ein neues Konto an und setzt `members.mustChange`.
- News-Medien: Foto (verkleinert, Base64 im Dokument), kurze Sprache/Video inline, Video ≤ 1:30 wird im Browser komprimiert und in Teilen in `media` gespeichert (nur Admin darf schreiben).
- CSS-Variablen `--bg --tx --ac --bd --sr --sy --sg --card --mut --on`; **`--sr` ist semantisches Rot**, nie als neutraler Hintergrund; für Tönungen Hex+Alpha statt `color-mix()`.
- Benachrichtigungen: `AndroidBridge.notify/notifPerm`; nur bei laufender App (echter Push bräuchte FCM).
- Küche: Lightspeed-KDS in nativem WebView (`kdsShow/kdsHide`), URL in `PF.kdsUrl`.

## Offene Punkte / Wünsche
- Besitzer-Aufgaben: `firestore.rules` veröffentlichen, `worker.js` (v6) in Cloudflare deployen, KDS-Station einmal anlegen und Neustart-Persistenz prüfen, Echtgerät-Test (Sprachaufnahme, Benachrichtigungen, Video).
- Bekannte Risiken: signierter Schlüssel (`app/keystore/teamboard.jks`) liegt im Repo; Passwort-Hashes mit öffentlichem Salz – Entscheidung über Rotation steht aus.
- Mögliche nächste Schritte: echter Push (FCM + Worker), Firebase Storage für lange Videos, Team-Chat/Umfragen (neue Sammlung + Regeln), Stress-/DDoS-Test.
