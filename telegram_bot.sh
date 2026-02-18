#!/usr/bin/env bash
# Telegram voice‑to‑text + ElevenLabs reply bot
WORKDIR="/home/epharr/.openclaw/workspace"
source "$WORKDIR/telegram_bot.cfg"
OFFSET=0
while true; do
  # Pull updates (long‑poll 30 s)
  RESP=$(curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getUpdates?offset=${OFFSET}&timeout=30")
  if [[ -z "$RESP" ]]; then sleep 2; continue; fi
  # Process each update individually
  echo "$RESP" | jq -c '.result[]' | while read -r UPDATE; do
    UPDATE_ID=$(echo "$UPDATE" | jq '.update_id')
    OFFSET=$((UPDATE_ID+1))
    CHAT_ID=$(echo "$UPDATE" | jq -r '.message.chat.id')
    FILE_ID=$(echo "$UPDATE" | jq -r '.message.voice.file_id // empty')
    if [[ -z "$FILE_ID" ]]; then continue; fi
    # Get the download path for the voice file
    FILE_INFO=$(curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getFile?file_id=${FILE_ID}")
    FILE_PATH=$(echo "$FILE_INFO" | jq -r '.result.file_path')
    LOCAL_FILE="/tmp/voice_${UPDATE_ID}.ogg"
    curl -s "https://api.telegram.org/file/bot${BOT_TOKEN}/${FILE_PATH}" -o "$LOCAL_FILE"
    # Transcribe via OpenAI Whisper API
    TRANSCRIPT=$("$WORKDIR/whisper_api.sh" "$LOCAL_FILE")
    # Send back the text transcription
    curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
      -d "chat_id=${CHAT_ID}&text=${TRANSCRIPT}"
    # Generate spoken reply with ElevenLabs
    AUDIO_OUT=$("$WORKDIR/elevenlabs_tts.sh" "$TRANSCRIPT")
    AUDIO_PATH=$(echo "$AUDIO_OUT" | cut -d':' -f2-)
    # Send the voice reply
    curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendVoice" \
      -F "chat_id=${CHAT_ID}" -F "voice=@${AUDIO_PATH}"
  done
  sleep 1
done
