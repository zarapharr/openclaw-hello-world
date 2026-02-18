#!/usr/bin/env python3
import os, subprocess, xml.etree.ElementTree as ET
from datetime import datetime
from agentmail import AgentMail

# Simple weather line
weather = subprocess.check_output([
    "curl", "-s", "wttr.in/66061?format=3"
], text=True).strip()
weather_line = f"Weather (ZIP 66061): {weather}"

def get_top_links_rss(query, max_items=5):
    # Google News RSS feed
    rss_url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
    raw = subprocess.check_output(["curl", "-s", rss_url], text=True)
    root = ET.fromstring(raw)
    # Namespace handling – the feed uses default namespace
    ns = {'media': 'http://search.yahoo.com/mrss/'}
    links = []
    for item in root.findall('.//item')[:max_items]:
        link = item.find('link')
        if link is not None and link.text:
            links.append(link.text.strip())
    return links

ai_links = get_top_links_rss('AI')
bio_links = get_top_links_rss('biohacking%20OR%20wellness%20OR%20TRT%20OR%20HRT')

# Plain‑text fallback
plain = [
    "Good morning!",
    datetime.now().strftime('%A, %B %d, %Y %I:%M %p'),
    "",
    weather_line,
    "",
    "AI News (top links):"
]
plain.extend([f"- {l}" for l in ai_links])
plain.append("")
plain.append("Bio‑hacking & Wellness (top links):")
plain.extend([f"- {l}" for l in bio_links])
plain_text = "\n".join(plain)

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
    subject='Daily Morning Brief (fixed links)',
    text=plain_text,
    html=html
)
print('Fixed morning brief sent')
