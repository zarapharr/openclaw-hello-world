#!/usr/bin/env bash
# Simple wrapper around OpenAI Whisper (tiny model) for speech‑to‑text
AUDIO_PATH="$1"
if [[ -z "$AUDIO_PATH" ]]; then
  echo "Usage: $0 <audio‑file>"
  exit 1
fi
python - <<PY
import whisper, sys, os
model = whisper.load_model('tiny')
result = model.transcribe(sys.argv[1])
print(result['text'])
PY
