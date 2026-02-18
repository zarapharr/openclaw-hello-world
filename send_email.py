import os
from agentmail import AgentMail
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('AGENTMAIL_API_KEY')
if not api_key:
    raise RuntimeError('API key not set')
client = AgentMail(api_key=api_key)
# Create an inbox
inbox = client.inboxes.create()
# inbox is likely a dict with 'inboxId'
inbox_id = inbox.get('inboxId') if isinstance(inbox, dict) else getattr(inbox, 'inbox_id', None)
if not inbox_id:
    raise RuntimeError('Failed to get inbox ID')
# Send email
client.inboxes.messages.send(
    inbox_id,
    {
        'to': 'wirelesseric1@gmail.com',
        'subject': 'Test email from Zara',
        'text': 'This is a test email sent by your OpenClaw assistant.'
    }
)
print('Email sent successfully')
