# Protokoll (Ollama-Fassade)

Der Client nutzt nur zwei Endpunkte; der Server bedient zusätzlich weitere, damit auch andere Werkzeuge nicht stolpern.

| Methode | Pfad | Antwort |
|---|---|---|
| GET | `/`, `/api/version`, `/api/tags`, `/api/ps`, `/v1/models` | Ollama-typisches JSON (Modell `roommate-npc:latest`) |
| POST | `/api/chat`, `/api/generate` | NDJSON-Stream, eine Befehlszeile pro Chunk, letzte Zeile `done: true` |
| POST | `/v1/chat/completions`, `/v1/completions` | OpenAI-kompatibel (SSE) |
| POST | `/api/show`, `/api/embed*`, `/v1/embeddings`, `/api/pull|push|create|copy`, DELETE `/api/delete` | harmlose Attrappen |

Der Modellname wird ignoriert. Eine Session (= ein Brain) gehört zu einer Client-IP und verfällt nach 6 h Stille.

## Anfrage

Letzte User-Nachricht: `[world]` (Pose, Emotion, x %, Blickrichtung, using/holding/covered_by, wearing, props) und
`[events]` mit einer oder mehreren Zeilen: `startup`, `user says: "…"`, `petted head|body (n strokes)`,
`poked head|body|arm|leg`, `picked up by the user`, `put down at x=NN%`, `clicked prop <name>`,
`the mouse pointer rests close to you`, `the user nudges you awake / asks what you are doing`, `idle <n>s. …`
(optional mit `IDEA: …`), `random event: …`. Der System-Prompt liefert Sprache, Figurhöhe, Bildschirmbreite und die
gültigen Wörter (Emotionen, Posen, Animationen, Kleidung). Nachrichten ohne `[events]` zählen als „der Benutzer sagt“.

## Antwort

Nur Befehlszeilen: `SAY THINK EMOTE POSE ANIM WALK JUMP FACE LOOK WAIT WEAR COLOR PROP…END PLACE REMOVE USE DROP GETUP
WAKE`. Blockierend: WALK, ANIM, JUMP, WAIT, USE. `WAKE n` (5–3600 s) bestimmt, wann der Client wieder anfragt.
Der Server sendet nie Befehle, die der Client ablehnen würde (unbekannte Props/Posen, > 24 Props, Zeilen > 140 Zeichen).
