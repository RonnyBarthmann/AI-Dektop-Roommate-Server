# AI Desktop Roommate – Server (Ollama-Ersatz ohne Sprachmodell)

Ein kleiner Server für den [AI Desktop Roommate](https://github.com/RonnyBarthmann/AI-Dektop-Roommate), der **Ollama
vortäuscht** (Port 11434), aber statt eines LLM eine klassische **Software-NPC-KI** antreibt: Zustandsmaschine,
Startszenarien, ~30 Aktivitäten, Reaktionen auf alles, was du tust – und ein Textdatensatz (Deutsch/Englisch) für die
Sprüche. Läuft auf jedem Rechner, **ohne GPU**, nur Python ≥ 3.9 (keine Abhängigkeiten).

*A drop-in Ollama replacement for the roommate: no LLM, no GPU - a scripted NPC with a state machine, start scenarios,
activities, reactions and a dialogue dataset (German + English).*

## Benutzung

```sh
./start.sh                       # Windows: start.bat   (ein echtes Ollama vorher beenden – gleicher Port)
./ai-desktop-roommate --server 127.0.0.1:11434 --model roommate-npc
```

Optionen (`python3 -m roommate_server --help`):

| Option | Wirkung |
|---|---|
| `--scenario ID` / `--list-scenarios` | Startszenario erzwingen (sonst nach Tageszeit/Wochentag/Zufall) |
| `--lang de\|en` | Sprache, falls der Client keine nennt (der Client-Prompt hat Vorrang) |
| `--chattiness 0..2` | wie gesprächig (0 ≈ stumm) |
| `--lively 0.5..2` | wie geschäftig (kürzere Pausen) |
| `--no-circadian` | kein Tag/Nacht-Rhythmus |
| `--no-meta` | keine Witze über „ich bin nur ein Skript“ |
| `--seed N` | reproduzierbares Verhalten |
| `-v` | zeigt die gesendeten Befehle |

## Wie es funktioniert

Der Client schickt bei jedem Ereignis `[world]` + `[events]` an `/api/chat` und führt die Befehlszeilen der Antwort aus
(`SAY`, `WALK`, `USE`, `PROP … END`, `WAKE` …). Der Server liest das, führt einen **virtuellen Client-Zustand** mit und
antwortet mit gültigen Befehlen. Eine neue Antwort verwirft noch nicht gestartete Befehle – deshalb ist alles
**jederzeit durch Benutzereingaben unterbrechbar**.

* `brain/` – Zustandsmaschine `BOOT → SCENARIO → LIFE ⇄ ACTIVITY (+ EVENT, SLEEP, SULK, REACTION)`; Innenleben
  (Energie, Laune, Zuneigung, Genervtheit, Tageszeit); Aktivitäten sind Generatoren (ein `yield` = eine Antwort).
* `props/` – 35 handgezeichnete Objekte in der Zeichensprache des Clients, die bei Bedarf gebaut werden.
* `content/de|en/*.lines` – Sprüche in Pools (`[schluessel]` + Zeilen), ohne Code erweiterbar.
* Szenarien: `python3 -m roommate_server --list-scenarios`.
* Er idlet viel: zwischen Aktivitäten liegen oft 20–60 s Ruhe (`WAKE`).

Erweitern: `docs/AUTHORING.md` · Protokoll: `docs/PROTOCOL.md` · Planung: `TODO.md`.

## Entwicklung

```sh
python3 -m unittest discover -s tests        # Props, Content, Simulator, HTTP
python3 tools/simulate.py --hours 24 -v      # Stunden „Leben“ in Sekunden, mit Invarianten
python3 tools/render_session.py --scenario abend --beats 4 --out /abs/pfad/abend.png   # mit dem echten Client (headless)
python3 tools/render_props.py --all --out /abs/pfad/props.png
```
