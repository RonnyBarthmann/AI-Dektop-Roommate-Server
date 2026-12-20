#!/bin/sh
# Starts the Ollama replacement on port 11434 (stop a real Ollama first). Extra options are passed on.
cd "$(dirname "$0")" && exec python3 -m roommate_server "$@"
