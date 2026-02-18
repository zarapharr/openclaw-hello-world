#!/usr/bin/env python3
import os, subprocess, xml.etree.ElementTree as ET
from datetime import datetime
from agentmail import AgentMail

weather = subprocess.check_output([
    "curl", "-s", "wttr.in/66061?format=3"
], text=True).strip()
weather_line = f"Weather (ZIP 66061): {weather}"

def get_top_items_rss(query, max_items=5):
    rss_url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
    raw = subprocess.check_output(["curl", "-s", rss_url], text=True)
    root = ET.fromstring(raw)
    items = []
    for item in root.findall('.//item')[:max_items]:
        title_el = item.find('title')
        link_el = item.find('link')
        if title_el is not None and link_el is not None:
            items.append((title_el.text.strip(), link_el.text.strip()))
    return items

ai_items = get_top_items_rss('AI')
bio_items = get_top_items_rss('biohacking%20OR%20wellness%20OR%20TRT%20OR%20HRT')

# Plain‑text version with titles
plain = [
    "Good morning!",
    datetime.now().strftime('%A, %B %d, %Y %I:%M %p'),
    "",
    weather_line,
    "",
    "AI News (top items):"
]
for title, link in ai_items:
    plain.append(f"- {title}\n  {link}")
plain.append("")
plain.append("Bio‑hacking & Wellness (top items):")
for title, link in bio_items:
    plain.append(f"- {title}\n  {link}")
plain_text = "\n".join(plain)

# HTML version with titles as link text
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
    li {{margin-bottom:0.5em;}}
  </style>
</head>
<body>
  <h1>Good morning!</h1>
  <p>{datetime.now().strftime('%A, %B %d, %Y %I:%M %p')}</p>
  <p>{weather_line}</p>
  <h2>AI News (top items)</h2>
  <ul>
    {''.join([f'<li><a href="{link}">{title}</a></li>' for title, link in ai_items])}
  </ul>
  <h2>Bio‑hacking &amp; Wellness (top items)</h2>
  <ul>
    {''.join([f'<li><a href="{link}">{title}</a></li>' for title, link in bio_items])}
  </ul>
</body>
</html>
"""

client = AgentMail(api_key=os.getenv('AGENTMAIL_API_KEY'))
client.inboxes.messages.send(
    inbox_id='zara1@agentmail.to',
    to='wirelesseric1@gmail.com',
    subject='Daily Morning Brief (with titles)',
    text=plain_text,
    html=html
)
print('Morning brief with titles sent')
