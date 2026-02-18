#!/usr/bin/env bash
# Enhanced morning‑brief – includes clickable links for AI and bio‑hacking news

# 1️⃣ Weather (ZIP 66061)
WEATHER=$(openclaw weather now 66061 2>/dev/null || echo "Weather unavailable")

# 2️⃣ AI news – fetch raw HTML and pull first few article URLs
AI_RAW=$(openclaw web_fetch "https://news.google.com/search?q=AI&hl=en-US&gl=US&ceid=US:en" 2>/dev/null || echo "")
# Extract URLs (Google News links are of the form https://news.google.com/...)
AI_LINKS=$(echo "$AI_RAW" | grep -oE 'https://news\.google\.com[^"\) ]+' | head -n 5)

# 3️⃣ Bio‑hacking / wellness news – same approach
BIO_RAW=$(openclaw web_fetch "https://news.google.com/search?q=biohacking%20OR%20wellness%20OR%20TRT%20OR%20HRT&hl=en-US&gl=US&ceid=US:en" 2>/dev/null || echo "")
BIO_LINKS=$(echo "$BIO_RAW" | grep -oE 'https://news\.google\.com[^"\) ]+' | head -n 5)

# Build the message (Telegram supports Markdown links)
MESSAGE="🗓️ Good morning!\n\n*Weather (ZIP 66061)*:\n$WEATHER\n\n*AI News (top links):*"
for link in $AI_LINKS; do
  # Try to extract a readable title from the URL (fallback to the URL itself)
  TITLE=$(basename "$link" | sed 's/[-_]/ /g' | sed -E 's/\?.*//')
  MESSAGE+="\n- [$TITLE]($link)"
done

MESSAGE+="\n\n*Bio‑hacking & Wellness (top links):*"
for link in $BIO_LINKS; do
  TITLE=$(basename "$link" | sed 's/[-_]/ /g' | sed -E 's/\?.*//')
  MESSAGE+="\n- [$TITLE]($link)"
 done

# 4️⃣ Send via Telegram (your chat ID)
openclaw message send --channel telegram --target 6036996653 --message "$MESSAGE"
