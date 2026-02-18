#!/usr/bin/env python3
import os, subprocess, textwrap
from datetime import datetime
from agentmail import AgentMail

# Get weather (simple description)
weather_raw = subprocess.check_output([
    "curl", "-s", "wttr.in/66061?format=%C+%t"
], text=True).strip()
# Example output: "Clear +51°F"
weather_line = f"Weather (ZIP 66061): {weather_raw}"

# Fetch AI news headlines (titles only)
ai_html = subprocess.check_output([
    "curl", "-s", "https://news.google.com/search?q=AI&hl=en-US&gl=US&ceid=US:en"
], text=True)
# Simple extraction of titles using grep (rough)
ai_titles = []
for line in ai_html.splitlines():
    if '<a' in line and 'title=' in line:
        # naive extract between title=" and "
        start = line.find('title="')
        if start != -1:
            start += len('title="')
            end = line.find('"', start)
            ai_titles.append(line[start:end])
    if len(ai_titles) >= 5:
        break

# Fetch bio‑hacking news titles similarly
bio_html = subprocess.check_output([
    "curl", "-s", "https://news.google.com/search?q=biohacking%20OR%20wellness%20OR%20TRT%20OR%20HRT&hl=en-US&gl=US&ceid=US:en"
], text=True)
bio_titles = []
for line in bio_html.splitlines():
    if '<a' in line and 'title=' in line:
        start = line.find('title="')
        if start != -1:
            start += len('title="')
            end = line.find('"', start)
            bio_titles.append(line[start:end])
    if len(bio_titles) >= 5:
        break

msg_lines = [
    "Good morning!",
    f"{datetime.now().strftime('%A, %B %d, %Y %I:%M %p')}",
    "",
    weather_line,
    "",
    "AI News (top headlines):"
]
msg_lines.extend([f"- {t}" for t in ai_titles])
msg_lines.append("")
msg_lines.append("Bio‑hacking & Wellness (top headlines):")
msg_lines.extend([f"- {t}" for t in bio_titles])

message_body = "\n".join(msg_lines)

client = AgentMail(api_key=os.getenv('AGENTMAIL_API_KEY'))
client.inboxes.messages.send(
    inbox_id='zara1@agentmail.to',
    to='wirelesseric1@gmail.com',
    subject='Daily Morning Brief (reworked)',
    text=message_body
)
print('Reworked morning brief emailed')
