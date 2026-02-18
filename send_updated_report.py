import os
from dotenv import load_dotenv
from agentmail import AgentMail
from datetime import datetime

load_dotenv()
api_key = os.getenv('AGENTMAIL_API_KEY')
if not api_key:
    raise RuntimeError('AGENTMAIL_API_KEY not set')
client = AgentMail(api_key=api_key)

INBOX_ID = 'zara1@agentmail.to'
RECIPIENT = 'wirelesseric1@gmail.com'
subject = 'Sub‑Agent Status Report (updated)'
body = f"""Current sub‑agents (as of {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}):
- Cedar Ridge Farm – idle
- Cedar Ridge Sourdough – idle

All agents are idle; no active tasks reported.
"""
client.inboxes.messages.send(
    inbox_id=INBOX_ID,
    to=[RECIPIENT],
    subject=subject,
    text=body
)
print('Updated report sent')
