#!/usr/bin/env bash
# ElevenLabs Streaming TTS Wrapper - StreamMode Enabled
# Enhanced version with real-time streaming support

WORKDIR="/home/epharr/.openclaw/workspace"
STREAM_SCRIPT="$WORKDIR/elevenlabs_tts_stream_final.py"
CONFIG="$WORKDIR/elevenlabs.cfg"

# Load config if it exists
if [[ -f "$CONFIG" ]]; then
  source "$CONFIG"
fi

TEXT="$1"
OUTPUT_FILE="$2"  # Optional output file

if [[ -z "$TEXT" ]]; then
  echo "Usage: elevenlabs_stream_tts.sh <text> [output_file]" >&2
  exit 1
fi

# Check if streaming is enabled via environment variable or config
STREAM_MODE="${ELEVENLABS_STREAM_MODE:-false}"

# Check if we have API key for streaming
if [[ "$STREAM_MODE" == "true" && -n "$ELEVENLABS_API_KEY" && -n "$VOICE_ID" ]]; then
  # Use the new streaming implementation
  echo "🎤 Using ElevenLabs StreamMode..." >&2
  if [[ -n "$OUTPUT_FILE" ]]; then
    python3 "$STREAM_SCRIPT" "$TEXT" "$OUTPUT_FILE"
  else
    python3 "$STREAM_SCRIPT" "$TEXT"
  fi
else
  # Use the original implementation for compatibility
  echo "🎤 Using standard ElevenLabs API..." >&2
  
  if [[ -z "$ELEVENLABS_API_KEY" || -z "$VOICE_ID" ]]; then
    # No API key – use built-in TTS tool
    echo "⚠️  No ElevenLabs API key found, using fallback TTS" >&2
    openclaw tts --text "$TEXT"
    exit 0
  fi

  # Original ElevenLabs API call
  OUTFILE="$WORKDIR/elevenlabs_output_$(date +%s).mp3"
  curl -s -X POST "https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}" \
    -H "xi-api-key: ${ELEVENLABS_API_KEY}" \
    -H "Content-Type: application/json" \
    -d "{\"text\": \"${TEXT}\", \"model_id\": \"eleven_multilingual_v2\", \"voice_settings\": {\"stability\": 0.5, \"similarity_boost\": 0.75}}" \
    --output "$OUTFILE"

  if [[ -s "$OUTFILE" ]]; then
    echo "✅ Audio generated successfully" >&2
    echo "MEDIA:$OUTFILE"
  else
    # Fallback if something went wrong
    echo "⚠️  ElevenLabs API failed, using fallback TTS" >&2
    openclaw tts --text "$TEXT"
  fi
fi