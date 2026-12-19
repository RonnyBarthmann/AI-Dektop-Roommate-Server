# AI Desktop Roommate – NPC-Server

Ein **Ollama-Ersatz ohne Sprachmodell** für den [AI Desktop Roommate](https://github.com/RonnyBarthmann/AI-Dektop-Roommate).

Nicht jeder hat eine Grafikkarte mit 32 GB VRAM. Dieser Server lauscht auf Port **11434**, gibt sich als Ollama aus und
steuert die Figur mit einer klassischen **Software-NPC-KI**: Zustandsmaschine, Startszenarien, handgezeichnete Möbel und
ein Datensatz an Sprüchen. Sie baut sich ihr Zimmer, liest, trinkt Tee, tanzt, gärtnert, malt, schläft – und lässt sich
jederzeit durch Anstupsen, Streicheln, Hochheben, Anklicken oder Ansprechen unterbrechen.

> Status: im Aufbau – siehe [TODO.md](TODO.md).

## Starten

```sh
python3 -m roommate_server            # Python >= 3.9, keine Abhängigkeiten
```

Dann den Client wie gewohnt starten:

```sh
./ai-desktop-roommate --server 127.0.0.1:11434 --model roommate-npc
```

## Lizenz / Hinweise

Der Server enthält keine KI im Sinne von Machine Learning. Alle „Gedanken“ sind Skripte und Textbausteine.
