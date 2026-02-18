#!/usr/bin/env bash
WORKDIR="/home/epharr/.openclaw/workspace"
TEXT="Good morning, this is Zara speaking. Here is your daily voice reminder."
# Generate voice using the ElevenLabs wrapper
OUT=$("$WORKDIR/elevenlabs_tts.sh" "$TEXT")
if [[ $OUT == MEDIA:* ]]; then
  SRC=${OUT#MEDIA:}
  cp "$SRC" "$WORKDIR/media/inbound/zara_daily.mp3"
fi
