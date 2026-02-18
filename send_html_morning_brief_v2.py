#!/usr/bin/env python3
import os, subprocess
from datetime import datetime
from agentmail import AgentMail

# Gather data
weather = subprocess.check_output([
    "curl", "-s", "wttr.in/66061?format=3"
], text=True).strip()
weather_line = f"Weather (ZIP 66061): {weather}"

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

# Plain‑text version (fallback)
plain_lines = [
    "Good morning!",
    datetime.now().strftime('%A, %B %d, %Y %I:%M %p'),
    "",
    weather_line,
    "",
    "AI News (top links):"
]
plain_lines.extend([f"- {l}" for l in ai_links])
plain_lines.append("")
plain_lines.append("Bio‑hacking & Wellness (top links):")
plain_lines.extend([f"- {l}" for l in bio_links])
plain_text = "\n".join(plain_lines)

# HTML version
html = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset='UTF-8'>
  <title>Daily Morning Brief</title>
  <style>
    body {{font-family:Arial,Helvetica,sans-serif; line-height:1.5;}}
    h1 {{font-size:1.4em;}}
    ul {{margin-top:0;}}
  </style>
</head>
<body>
  <h1>Good morning!</h1>
  <p>{datetime.now().strftime('%A, %B %d, %Y %I:%M %p')}</p>
  <p>{weather_line}</p>
  <h2>AI News (top links)</h2>
  <ul>
    {''.join([f'<li><a href="{l}">{l}</a></li>' for l in ai_links])}
  </ul>
  <h2>Bio‑hacking &amp; Wellness (top links)</h2>
  <ul>
    {''.join([f'<li><a href="{l}">{l}</a></li>' for l in bio_links])}
  </ul>
</body>
</html>
"""

client = AgentMail(api_key=os.getenv('AGENTMAIL_API_KEY'))
client.inboxes.messages.send(
    inbox_id='zara1@agentmail.to',
    to='wirelesseric1@gmail.com',
    subject='Daily Morning Brief (HTML + text)',
    text=plain_text,
    html=html
)
print('HTML + plain‑text morning brief sent')
