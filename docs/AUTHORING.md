# Autorenhandbuch: Props, Texte, Aktivitäten

Dieses Dokument beschreibt, wie man dem NPC neue Dinge beibringt. Es gilt für Menschen *und* für die Hilfs-Agenten,
die Props und Texte schreiben.

## 1. Texte (`roommate_server/content/<sprache>/*.lines`)

Format: `[pool.schlüssel]` auf eigener Zeile, darunter pro Zeile ein Satz, den der NPC sagen kann. `#` = Kommentar.
Mehrere Dateien pro Sprache sind erlaubt (`core.lines`, `activities.lines`, …); gleiche Schlüssel werden zusammengeführt.

```
[poked.head.1]
Hey! Das war mein Kopf!
Au – nicht auf den Kopf, bitte.
```

**Pflicht-Pools** stehen in `roommate_server/content_schema.py`. Prüfen:

```sh
python3 -m roommate_server.content_schema de     # zeigt fehlende / zu kurze / zu lange Pools
python3 -m roommate_server.content_schema en
```

### Persona & Stil

* Der NPC ist eine fröhliche, neugierige junge Frau, die auf dem Desktop des Benutzers wohnt (1. Person, „ich“).
  Sie hält sich selbst für eine kleine Mitbewohnerin; sie ist liebenswert, ein bisschen verspielt, manchmal albern.
* Deutsch: Du-Form, locker, natürliche Umgangssprache, echte Umlaute (ä ö ü ß). Englisch: casual, warm.
* **Maximal 100 Zeichen pro Zeile**, ein bis zwei kurze Sätze. Keine Zeilenumbrüche, kein Markdown, keine Emojis,
  keine `*Aktionen*`, keine Anführungszeichen um die ganze Zeile. Gedankenstriche und „…“ sind ok.
* Jede Zeile eines Pools muss **für sich allein** passen (der NPC wählt zufällig) und sollte sich vom Rest des
  Pools unterscheiden (Wortwahl, Länge, Stimmung). Keine Duplikate.
* Keine echten Liedtexte, Zitate aus Filmen/Büchern, Markennamen oder Reime bekannter Werke (Urheberrecht).
  Summen/Singen: nur eigene „La la la~“-Zeilen.
* Der NPC darf nichts behaupten, was er nicht sehen kann (kein „Du hast gerade X getippt“). Bezüge auf die
  Tageszeit sind ok, wenn der Pool dazu passt (`greet.morning` …).
* Platzhalter nur, wo das Schema es sagt: `{prop}` und `{n}`. Sonst keine geschweiften Klammern.
* `kw.*`-Pools enthalten **Stichwörter** (klein geschrieben, ein Wort oder eine kurze Wendung pro Zeile), mit denen
  Benutzereingaben grob einsortiert werden (`kw.greeting`: hallo, hi, moin …). Deutsch *und* Englisch gehören in
  beide Dateien (die Nachricht kann in jeder Sprache kommen).

### Bedeutung der Pool-Familien

| Schlüssel | Wann |
|---|---|
| `greet.<tageszeit>` | Begrüßung beim Start passend zur Uhrzeit |
| `startup.generic`, `rejoin` | Start ohne eigene Szenario-Zeile / „Gehirn neu gestartet“ (Server lief neu, Client schon) |
| `user.<klasse>` | Antwort auf eine Texteingabe (Klasse über `kw.*`), `user.sleeping` / `user.sulking` je nach Zustand |
| `petted.*`, `poked.*`, `carried.*`, `mouse.near*`, `nudge.*` | Reaktionen auf Berührung, Hochheben, Maus, Menü-„Was machst du?“ |
| `click.<prop>` / `click.generic` | Benutzer klickt ein Objekt an |
| `build.<prop>` / `build.generic` / `build.done` | Sie stellt etwas ins Zimmer |
| `idle.*`, `meta.joke`, `chatter.hint` | Selbstgespräche; `meta.joke` = Witze über „ich bin nur ein Skript“; `chatter.hint` = freundliche Tipps (Wasser trinken, Pause, Rücken gerade) |
| `<aktivität>.start/mid/end` | Sprüche zu Beginn, während, am Ende der Aktivität |
| `status.<aktivität>` | Antwort auf „Was machst du gerade?“ (beschreibt, was sie *gerade* tut) |
| `event.<id>.start/end` | Reaktion auf die zufälligen Ereignisse des Clients (Blume sprießt, Regen …) |
| `scenario.<id>.intro/mid/outro` | Erzählung der Startszenarien |
| `outfit.<id>` | Kommentar beim Umziehen |

## 2. Props (`roommate_server/props/*.py`)

```python
from .base import register

@register("chair", tags={"seat"}, placement="floor", gap_px=20)
def chair(variant: str):
    return [ "rect -22 0 7 56 fill=#7a4a22", ..., "anchor seat -2 60", "facing left" ]
```

* Die Funktion liefert die **Zeichenzeilen** (ohne `PROP …`/`END`) der **nach links schauenden** Version. Steht eine
  `facing left`-Zeile drin, spiegelt der Server das Prop automatisch, wenn es nach rechts schauen soll – alle
  `rect/circle/poly/curve/arc/line/anchor`-Koordinaten werden dabei gespiegelt. Symmetrische Props brauchen keine
  `facing`-Zeile.
* Koordinaten: Pixel, Ursprung = Mitte der Unterkante, **y nach oben**, Figur ≈ 238 px hoch, 70 px breit.
  Referenzgrößen: Stuhlsitz ~55 px hoch, Tischplatte ~100 px, Bett ~230 px lang / Matratze ~30 px, Tür ~260 px.
* Alles auf den Boden gestellt: Unterkante bei y = 0. Wandobjekte (Fenster, Poster, Uhr) hängen frei: ihre Zeichnung
  beginnt bei y ≥ 100 (`placement="wall"`). Teppich/Matte: flach (`placement="flat"`).
* `tags`: `seat` (Sitzanker), `bed` (Liegeanker), `holdable` (Haltepunkt), `small` (< 75 px: Figur geht in die Hocke),
  `decor`, `nature`, `wall`, `light`. `anchor seat|lie|top|hold x y` setzt die Ankerpunkte (Sitzfläche der Figur =
  Gesäß, Liegefläche = Mitte der Matratzenoberkante, Halte­punkt = wo die Hand greift).
* `variants=("day","night",…)`: `draw(variant)` bekommt den Namen; `""` ist die Standardvariante. Fenster zeigen
  Wetter/Tageszeit, die Staffelei den Fortschritt des Bildes, der Fernseher verschiedene Programme usw.
* Stil: Cartoon wie die Figur: dunkle Umrisse (`stroke=#3a2a1a sw=2`), flächige Farben, ein Verlauf oder eine
  Glanzkante genügt. Weiche, gemütliche Farben; Holz #7a4a22/#a56b34, Stoff in Pastell/gedeckten Tönen.
  Max. ~60 Formen pro Prop (Limit 400), max. 46 Zahlen pro `poly`-Zeile (Client-Limit 48 Token pro Zeile).
* Prop-Name = `kind` (Kleinbuchstaben). `unique=False` für Dinge, die mehrfach vorkommen dürfen (Blumen).

### Zeichensprache (Kurzfassung – Referenz ist `src/props.c` im Client)

```
rect x y w h [r=radius]      rrect x y w h r=…      circle cx cy r      ellipse cx cy rx ry
line x1 y1 x2 y2 [sw=…]      poly x1 y1 x2 y2 x3 y3 …     curve x0 y0 cx cy x1 y1  (oder 8 Zahlen: kubisch)
arc cx cy r a0 a1 (Grad)     text x y "Text" size=…
Attribute: fill=#rrggbb|name|none  stroke=…  sw=…  alpha=0..1  rot=grad  r=…  lin=c1,c2[,winkel]
           pattern=stripe|dot|check|grid|plaid[,farbe[,größe]]
layer front|back             (front = vor der Figur, z. B. Decke, Tischplatte)
anchor seat|lie|top|hold x y        facing left|right
```

### Prüfen (immer!)

```sh
python3 tools/render_props.py chair bed window            # Kontaktbogen -> out/props.png  (echter Client, headless)
python3 tools/render_props.py bed --variant night --facing right --figure
python3 -m pytest tests/test_props.py -q                  # Linter: DSL, Anker, Größen, Spiegelung
```

Das gerenderte PNG **ansehen** (Read-Tool) und beurteilen: erkennbar? Proportion zur Figur? Anker passend (sitzt sie
auf dem Stuhl, liegt sie im Bett)? Mit `--figure` interagiert die Figur mit jedem Prop.

## 3. Aktivitäten & Szenarien (Code)

Siehe `roommate_server/brain/` – jede Aktivität ist eine Klasse mit Schritten („Beats“); jeder Schritt baut mit dem
`Ctx` (`c.say("key")`, `c.s.walk(...)`, `c.ensure("book")`, …) ein kurzes Skript. Details im Kopf von
`brain/activity.py`.
