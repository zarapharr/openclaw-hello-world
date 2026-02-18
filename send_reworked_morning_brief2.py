#!/usr/bin/env python3
import os, subprocess
from datetime import datetime
from agentmail import AgentMail

# Simple weather line (already works)
weather = subprocess.check_output([
    "curl", "-s", "wttr.in/66061?format=3"
], text=True).strip()
weather_line = f"Weather (ZIP 66061): {weather}"

# Helper to extract top article URLs
def get_top_links(query):
    raw = subprocess.check_output([
        "curl", "-s", f"https://news.google.com/search?q={query}&hl=en-US&gl=US&ceid=US:en"
    ], text=True)
    links = []
    for line in raw.splitlines():
        if line.startswith("https://news.google.com/articles/"):
            links.append(line.strip())
        if len(links) >= 5:
            break
    return links

ai_links = get_top_links('AI')
bio_links = get_top_links('biohacking%20OR%20wellness%20OR%20TRT%20OR%20HRT')

msg_lines = [
    "Good morning!",
    datetime.now().strftime('%A, %B %d, %Y %I:%M %p'),
    "",
    weather_line,
    "",
    "AI News (top links):"
]
msg_lines.extend([f"- {l}" for l in ai_links])
msg_lines.append("")
msg_lines.append("Bio‑hacking & Wellness (top links):")
msg_lines.extend([f"- {l}" for l in bio_links])

message_body = "\n".join(msg_lines)

client = AgentMail(api_key=os.getenv('AGENTMAIL_API_KEY'))
client.inboxes.messages.send(
    inbox_id='zara1@agentmail.to',
    to='wirelesseric1@gmail.com',
    subject='Daily Morning Brief (reworked)',
    text=message_body
)
print('Reworked morning brief emailed')
