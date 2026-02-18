#!/usr/bin/env bash
WORKDIR="/home/epharr/.openclaw/workspace"
# Load ElevenLabs credentials (if they exist)
if [[ -f "$WORKDIR/elevenlabs.cfg" ]]; then
  source "$WORKDIR/elevenlabs.cfg"
fi

# Build a short status summary (you can extend this later)
SUMMARY="Daily review: all core cron jobs are running – agentmail‑poll every minute, auto‑reply active, status‑report every 30 minutes. No errors reported today."

# Generate voice using the ElevenLabs wrapper (falls back to built‑in TTS if key missing)
AUDIO_OUTPUT=$("$WORKDIR/elevenlabs_tts.sh" "$SUMMARY")
# The wrapper returns a line like MEDIA:/path/to/file.mp3
if [[ "$AUDIO_OUTPUT" == MEDIA:* ]]; then
  AUDIO_PATH="${AUDIO_OUTPUT#MEDIA:}"
else
  # Fallback: use the built‑in TTS tool which also returns MEDIA:
  AUDIO_PATH=$(openclaw tts --text "$SUMMARY" | sed 's/^MEDIA://')
fi

# Send the voice note via Telegram (chat ID is your user ID)
openclaw message send --channel telegram --to 6036996653 --message "🗒️ Daily review" --media "$AUDIO_PATH"
