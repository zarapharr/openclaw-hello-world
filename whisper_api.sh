#!/usr/bin/env bash
# Usage: whisper_api.sh <path-to-audio-file>
AUDIO_PATH="$1"
if [[ -z "$AUDIO_PATH" ]]; then
  echo "Usage: $0 <audio‑file>"
  exit 1
fi
# Load API key
source /home/epharr/.openclaw/workspace/openai_whisper.cfg
# Call OpenAI Whisper API
RESPONSE=$(curl -s -X POST https://api.openai.com/v1/audio/transcriptions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: multipart/form-data" \
  -F file=@"$AUDIO_PATH" \
  -F model="whisper-1")
# Extract the plain‑text transcription (requires jq)
echo "$RESPONSE" | jq -r '.text'
