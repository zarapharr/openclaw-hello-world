import os
from dotenv import load_dotenv
from agentmail import AgentMail

load_dotenv()
api_key = os.getenv('AGENTMAIL_API_KEY')
if not api_key:
    raise RuntimeError('AGENTMAIL_API_KEY not set')
client = AgentMail(api_key=api_key)
INBOX_ID = 'zara1@agentmail.to'
resp = client.inboxes.messages.list(inbox_id=INBOX_ID, limit=5)
messages = getattr(resp, 'messages', [])
for i, msg in enumerate(messages, 1):
    try:
        data = msg.dict()
    except Exception:
        data = str(msg)
    print(f"Message {i}: {data}\n---")
