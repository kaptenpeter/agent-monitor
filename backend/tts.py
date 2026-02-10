
import edge_tts
import tempfile
import base64
import os

# Voice mappings
VOICE_PM = "en-US-AriaNeural"  # Polite
VOICE_DEV = "en-US-GuyNeural"  # Harsh/Bored

async def generate_audio(text: str, voice: str) -> str:
    """
    Generates audio from text using Edge TTS and returns base64 encoded string.
    """
    communicate = edge_tts.Communicate(text, voice)
    
    # We can write to a temporary file or bytes. 
    # writing to file is safer for edge-tts api sometimes.
    
    fd, path = tempfile.mkstemp(suffix=".mp3")
    os.close(fd)
    
    try:
        await communicate.save(path)
        
        with open(path, "rb") as f:
            audio_bytes = f.read()
            
        return base64.b64encode(audio_bytes).decode("utf-8")
    finally:
        if os.path.exists(path):
            os.remove(path)

async def get_pm_audio(text: str) -> str:
    return await generate_audio(text, VOICE_PM)

async def get_dev_audio(text: str) -> str:
    return await generate_audio(text, VOICE_DEV)
