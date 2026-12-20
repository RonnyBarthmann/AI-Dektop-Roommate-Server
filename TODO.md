# TODO – AI Desktop Roommate Server

Legende: `[x]` fertig · `[~]` in Arbeit · `[ ]` offen · `[?]` Idee / unsicher

Ziel: Ein **Ollama-Ersatz** für den [AI Desktop Roommate](https://github.com/RonnyBarthmann/AI-Dektop-Roommate),
der ohne GPU und ohne Sprachmodell läuft. Er lauscht auf Port 11434, gibt sich als Ollama aus und simuliert eine
klassische **Software-NPC-KI** (Zustandsmaschine + Szenarien + Textdatensatz), die vor allem *idlet*.

## Erkenntnisse aus der Analyse des Clients

Der Client (`src/llm.c`, `src/main.c`, `src/prompt.c`, `src/cmd.c`) verhält sich so:

* Er nutzt nur **`GET /api/tags`** (Modellliste, `--model list`) und **`POST /api/chat`** (NDJSON-Stream,
  `message.content`, `done`). HTTP/1.1, `Connection: close`, chunked **oder** close-delimited.
* Eine Anfrage = System-Prompt + Verlauf + *eine* User-Nachricht der Form
  `[world]\n  pose=… emotion=… x=…% facing=… [using=…] [holding=…] [covered_by=…]\n  wearing: …\n  props: …\n[events]\n  <Ereignis>…`.
* Ereignisse: `startup: …(screen WxH)`, `user says: "…"`, `petted head|body (n strokes)`, `poked head|body|arm|leg`,
  `picked up by the user …`, `put down at x=NN% …`, `clicked prop <name>`, `the mouse pointer rests close to you`,
  `the user nudges you awake / asks what you are doing`, `idle <n>s. …`, `random event: …`.
* Die Antwort besteht **nur aus Befehlszeilen** (`SAY THINK EMOTE POSE ANIM WALK JUMP FACE LOOK WAIT WEAR COLOR PROP…END
  PLACE REMOVE USE DROP GETUP WAKE`). Blockierend: WALK, ANIM, JUMP, WAIT, USE. Neue Antwort verwirft *noch nicht
  gestartete* Befehle der alten → **Unterbrechung durch Benutzereingaben funktioniert von selbst**.
* Das Tempo bestimmt der Server über `WAKE <5–3600>`: Nach Ende des Skripts wartet der Client so lange und schickt dann
  das nächste `idle`/`random event`. Ohne `WAKE`: 14–36 s.
* Der System-Prompt enthält Sprache (`speak German|English`), Figurhöhe (`about N px tall`), Bildschirmbreite
  (`screen is about N px wide`) und alle gültigen Emotionen/Posen/Animationen/Kleidungsstile → der Server liest sie aus.
* Physik-Eigenheiten: `USE … sit|lie|sleep|stand_on` läuft erst hin, `GETUP` löst vom Möbel, `DROP` lässt Gehaltenes
  fallen (löst *nicht* vom Stuhl), `WALK` löst automatisch, `PROP` mit bekanntem Namen ersetzt das Objekt,
  max. ~24 Props / ~400 Formen pro Prop.

## Architektur

```
 Client ──POST /api/chat──▶ ollama_api ──▶ protocol (parse [world]/[events])
                                   │
                                   ▼
                          Session (pro Client-IP)
                                   │
                    ┌──────────────┴───────────────┐
                    ▼                              ▼
              Brain (FSM)                     WorldState (Spiegel des Clients)
   BOOT → SCENARIO → LIFE ⇄ ACTIVITY               ▲
        ↘ SLEEP / SULK / REACTION                  │ apply(cmd)
                    │                              │
                    ▼                              │
             Ctx / Script-Builder ─────────────────┘
        (Content-Pools, Props, Layout)
                    │
                    ▼
        Befehlszeilen als NDJSON-Stream
```

* **Brain**: Zustandsmaschine mit Szenarien (Startgeschichten), Aktivitäten (Schritte = „Beats“, ein Beat pro Anfrage),
  Reaktionen auf Benutzer-Ereignisse und einem kleinen Innenleben (Energie, Laune, Zuneigung, Genervtheit, Tageszeit).
* **Script-Builder** führt einen *virtuellen Client-Zustand* mit und erzeugt dadurch immer gültige Übergänge
  (kein `USE bed sleep` mit Ball in der Hand, kein WALK zu nicht existierenden Props …).
* **Prop-Bibliothek**: ~35 handgezeichnete Objekte in der Zeichensprache des Clients (mit Varianten, Spiegelung, Layout).
* **Content**: Textdatensätze (`content/de.lines`, `content/en.lines`) – leicht erweiterbar, ohne Code.
* **Offline-Simulator** (`tools/simulate.py`) spielt Stunden „Leben“ in Sekunden durch und prüft Invarianten;
  `tools/render_session.py` rendert Beats mit dem echten Client headless zu PNGs.

## Meilensteine

### M0 – Gerüst
- [x] Client analysiert (Protokoll, Ereignisse, Physik, Vokabular)
- [x] Entwicklungsumgebung: Client gebaut, Headless-Rendering funktioniert
- [x] Repo-Struktur, TODO.md, README, pyproject
- [x] Erster Push

### M1 – Fundament + Ollama-Fassade
- [x] `dsl.py` – Python-Port der Prop-Zeichensprache (Parser, Linter, Bounding-Box, Spiegeln)
- [x] `vocab.py` – Emotionen/Posen/Animationen/Garderobe (Default + aus System-Prompt)
- [x] `world_model.py` – virtueller Client-Zustand (parse `[world]`, `apply(cmd)`, `describe()`)
- [x] `protocol.py` – Anfrage → Systeminfo + Weltzustand + Ereignisse
- [x] `script.py` – Script-Builder mit Validierung und idempotenten Übergängen
- [x] `ollama_api.py` – `/`, `/api/version`, `/api/tags`, `/api/show`, `/api/ps`, `/api/chat`, `/api/generate`,
      `/api/pull`, `/api/delete`, `/api/embed*`, OpenAI-kompatibel `/v1/models`, `/v1/chat/completions`
- [x] CLI (`python -m roommate_server`), Banner, Logging, Port-belegt-Hinweis
- [x] Test: echter Client (`--headless … --model …`) gegen den Server

### M2 – Content
- [x] Loader für `.lines`-Dateien (Pools, Platzhalter, Anti-Wiederholung, Sprachfallback)
- [x] `de.lines` und `en.lines` (Schlüsselschema siehe `docs/AUTHORING.md`)
- [x] Stichwort-Erkennung (Gruß, Abschied, Dank, Lob, Beleidigung, Frage, „Ruhe!“, Liebe)
- [x] Tests: Schlüssel-Parität de/en, Längenlimit (≤ 100 Zeichen), keine Zeilenumbrüche

### M3 – Props
- [x] Prop-Registry, Varianten, Spiegelung, Layout-Planer (x-Positionen ohne Überlappung)
- [x] Möbel: chair bench sofa bed table rug bookshelf lamp window poster clock
- [x] Deko/Natur: plant flowerbed flower mushroom snail butterfly rainbow campfire fishtank catbasket tv radio easel fridge
- [x] Haltbares: book cup teapot ball guitar wateringcan walkman cookies parcel
- [x] Render-Kontaktbogen mit dem echten Client, visuelle Prüfung jedes Props

### M4 – Gehirn
- [x] Mind (Energie, Laune, Zuneigung, Genervtheit, Tageszeit, Wochentag, Ruhemodus)
- [x] FSM: BOOT → SCENARIO → LIFE ⇄ ACTIVITY, SLEEP, SULK, REACTION, Late-Join („Gehirn-Neustart“)
- [x] Aktivitäts-Framework (Schritte, Wiederholung, Abbruch/Fortsetzen, Cooldowns, Gewichte)
- [x] ~30 Aktivitäten (siehe Liste unten)
- [x] ≥ 8 Startszenarien
- [x] Reaktionen: user says / petted / poked / picked up / put down / clicked prop / mouse near / nudge
- [x] `random event:`-Texte des Clients erkennen und passend umsetzen (Blume, Schmetterling, Regen, Paket, Musik, Ball, …)

### M5 – Qualität & Doku
- [x] Offline-Simulator + Invarianten (gültige Befehle, Prop-Limit, keine Zustandskonflikte)
- [x] Render-Session mit echtem Client (Szenarien als PNG-Serie ansehen)
- [x] `docs/AUTHORING.md` (Aktivitäten, Props, Content erweitern), `docs/PROTOCOL.md` (Ollama-Fassade)
- [x] GitHub-Actions-Workflow (Tests auf 3.9–3.13)
- [x] README final, Start-Skripte (`start.sh`, `start.bat`)

## Aktivitäten (Zielliste)

Ruhig: look_around · stretch_yawn · daydream · sit_on_floor · hum_song · think_about_life · peek_at_user ·
read_book · tea_break · look_out_window · listen_music · watch_tv · watch_fish · visit_cat · eat_cookies · campfire ·
paint_picture · play_guitar · admire_flowers · nap · night_sleep

Aktiv: wander · exercise · dance_solo · dance_radio · play_ball · water_flowers · fashion_show · rearrange · tidy_up ·
build_something (Wunschliste je Szenario)

Events: open_parcel · flower_sprouts · butterfly_visit · rain_starts · neighbour_music · ball_rolls_in · cookie_smell ·
getting_dark · find_old_book · rainbow · mushroom_grows · silly_mood

Reaktionen: greet_user · pet · poke (eskaliert bis Schmollen) · carried · put_down · clicked_prop (interagiert passend
zum Objekt) · mouse_near · status_report · quiet_mode

## Szenarien (Zielliste)

einzug · gemütlicher Abend · Gartentag · Musikstunde · Kreativtag · Regentag · Faulenzertag · Haustiere ·
Sporttag · Nachteule (· Geburtstag?)

## Offene Fragen / Ideen

* [?] Mehrere gleichzeitige Clients (pro IP eine Session) – vorgesehen.
* [?] Zeitzone: es zählt die lokale Serverzeit (Tageszeit/Wochenende steuern Szenarienwahl und Schlafbedarf).
* [?] Persistenz der Session über Server-Neustarts (JSON-Datei) – nur falls gewünscht.
* [?] Eigene Sprachen: `content/<lang>.lines` kopieren und übersetzen.

## Offen nach dem ersten vollständigen Stand

* [ ] Echter Client Stunden am Stück gegen den Server laufen lassen (Langzeittest mit realen Wartezeiten)
* [ ] Sofa/TV-Ausrichtung (Blickrichtung) im Render prüfen, ggf. Layout verfeinern
* [ ] Gehaltene Gitarre überdeckt teilweise die Figur (Prop-Feinschliff), `plaid`-Decke
* [ ] Weitere Szenarien (Geburtstag, Umzugskartons, Lesenacht) und Sprachen
