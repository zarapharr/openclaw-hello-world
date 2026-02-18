#!/home/epharr/.openclaw/workspace/venv_agentmail/bin/python3
import os, subprocess, textwrap
from agentmail import AgentMail

# Build the same brief as the Telegram script
weather = subprocess.check_output(["curl", "-s", "wttr.in/66061?format=3"], text=True).strip()

# Fetch AI links
ai_raw = subprocess.check_output([
    "curl", "-s",
    "https://news.google.com/search?q=AI&hl=en-US&gl=US&ceid=US:en"
], text=True)
ai_links = [line for line in ai_raw.splitlines() if line.startswith("https://news.google.com/articles/")][:5]

# Fetch bio‑hacking links
bio_raw = subprocess.check_output([
    "curl", "-s",
    "https://news.google.com/search?q=biohacking%20OR%20wellness%20OR%20TRT%20OR%20HRT&hl=en-US&gl=US&ceid=US:en"
], text=True)
bio_links = [line for line in bio_raw.splitlines() if line.startswith("https://news.google.com/articles/")][:5]

# Assemble plain‑text message (Telegram markdown stripped)
msg_lines = []
msg_lines.append("Good morning!")
msg_lines.append("")
msg_lines.append("Weather (ZIP 66061):")
msg_lines.append(weather)
msg_lines.append("")
msg_lines.append("AI News (top links):")
for link in ai_links:
    msg_lines.append(f"- {link}")
msg_lines.append("")
msg_lines.append("Bio‑hacking & Wellness (top links):")
for link in bio_links:
    msg_lines.append(f"- {link}")

message_body = "\n".join(msg_lines)

# Send via AgentMail (using the zara1 inbox you already have)
client = AgentMail(api_key=os.getenv("AGENTMAIL_API_KEY"))
client.inboxes.messages.send(
    inbox_id="zara1@agentmail.to",
    to="wirelesseric1@gmail.com",
    subject="Daily Morning Brief",
    text=message_body
)
print("Email sent")
