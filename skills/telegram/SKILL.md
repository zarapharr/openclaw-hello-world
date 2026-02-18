# Telegram Skill

This skill defines how the assistant should interact with Telegram via the built‑in `message` tool.

## Core guidelines (also stored in memory)
1. **Use `message` with `action:"send"`** – all outbound messages must go through this tool.
2. **Media only from `~/.openclaw/media/inbound/`** – move generated files (audio, images, etc.) there before attaching.
3. **Rate limiting** – never exceed 1 message per second; the assistant throttles automatically.
4. **Formatting** – Telegram supports MarkdownV2; escape special characters as needed.
5. **Privacy** – never expose raw email bodies, API keys, or personal identifiers in public chats; use direct DM when needed.
6. **Error handling** – if `message` returns an error (e.g., bad media path), fix the path and retry, logging the failure in `memory/`.
7. **Idempotence & deduplication** – include timestamps or unique IDs in recurring status updates to avoid duplicate alerts.
8. **Clean‑up** – prune old media files from `media/inbound/` regularly (e.g., keep the last 7 days).

## Example usage
```bash
openclaw message send \
  --channel telegram \
  --message "Your daily summary is ready" \
  --media /home/epharr/.openclaw/media/inbound/daily_summary.mp3
```

The assistant will automatically apply the above rules for every Telegram interaction.

### Voice exchange (Zara)
When you want the assistant to speak using Zara’s custom ElevenLabs voice (ID `09GeWGLd4l3yWMDqUxs4`), generate the audio with the `elevenlabs_tts.sh` wrapper (or `openclaw tts` if the wrapper is configured) and place the resulting MP3 in `~/.openclaw/media/inbound/`. Then send it with:
```bash
openclaw message send \
  --channel telegram \
  --message "<optional caption>" \
  --media /home/epharr/.openclaw/media/inbound/<your‑file>.mp3
```
You can reuse the `zara_10sec_test.mp3` example as a template for any voice‑exchange you need.

