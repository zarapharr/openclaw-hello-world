import os
from dotenv import load_dotenv
from agentmail import AgentMail

load_dotenv()
api_key = os.getenv('AGENTMAIL_API_KEY')
if not api_key:
    raise RuntimeError('API key not set')
client = AgentMail(api_key=api_key)

print('Creating inbox...')
inbox = client.inboxes.create()
print('Inbox created successfully!')
print(inbox)

# Send Email
client.inboxes.messages.send(
    inbox.get('inboxId') if isinstance(inbox, dict) else getattr(inbox, 'inbox_id', None),
    {
        'to': 'wirelesseric1@gmail.com',
        'subject': 'Hello from AgentMail!',
        'text': 'This is my first email sent with the AgentMail API.'
    }
)
print('Email sent')
