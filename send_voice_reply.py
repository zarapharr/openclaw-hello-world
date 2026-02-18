import os, subprocess, base64
from agentmail import AgentMail

api_key = os.getenv('AGENTMAIL_API_KEY')
if not api_key:
    raise RuntimeError('AGENTMAIL_API_KEY not set')
client = AgentMail(api_key=api_key)

inbox_id = 'zara1@agentmail.to'
recipients = ['wirelesseric1@gmail.com']
subject = 'Voice intro from Zara'
text_body = 'Please find my voice introduction attached.'

# Generate the audio file using ElevenLabs wrapper
reply_text = "I’m Zara, your OpenClaw personal assistant. I’m focused on keeping your projects running smoothly—updating tools, managing cron jobs, tracking sub‑agents, and handling email automation. My goal is to automate routine tasks so you can spend time on the high‑value work that matters to you."

# Call the wrapper script
output = subprocess.check_output([
    '/home/epharr/.openclaw/workspace/elevenlabs_tts.sh',
    reply_text
]).decode().strip()

if output.startswith('MEDIA:'):
    audio_path = output.split(':', 1)[1]
else:
    raise RuntimeError('Audio generation failed: ' + output)

# Read and base64‑encode the MP3
with open(audio_path, 'rb') as f:
    audio_b64 = base64.b64encode(f.read()).decode()

attachment = {
    'filename': 'zara_intro.mp3',
    'content': audio_b64,
    'content_type': 'audio/mpeg'
}

client.inboxes.messages.send(
    inbox_id=inbox_id,
    to=recipients,
    subject=subject,
    text=text_body,
    attachments=[attachment]
)
print('Voice email sent')
