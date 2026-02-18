import os
from agentmail import AgentMail
from datetime import datetime

api_key = os.getenv('AGENTMAIL_API_KEY')
if not api_key:
    raise RuntimeError('AGENTMAIL_API_KEY not set')

client = AgentMail(api_key=api_key)

inbox_id = 'zara1@agentmail.to'
recipients = ['wirelesseric1@gmail.com']
subject = 'Sub‑Agent Status Report'
body = f"""Current sub‑agents (as of {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}):
- Cedar Ridge Farm (team file empty)
- Cedar Ridge Sourdough (team file empty)

All agents are idle; no active tasks reported.
"""

client.inboxes.messages.send(
    inbox_id=inbox_id,
    to=recipients,
    subject=subject,
    text=body
)
print('Report sent')
