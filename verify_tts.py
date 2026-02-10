
import asyncio
import sys
import os

# Ensure root is in path
sys.path.append(os.getcwd())

from backend.tts import get_pm_audio, get_dev_audio

async def test_tts():
    try:
        print("Testing PM TTS...")
        audio = await get_pm_audio("Hello world from Project Manager.")
        if audio and len(audio) > 0:
            print("PM TTS Success: generated audio size", len(audio))
        else:
            print("PM TTS Failed: empty audio")
            
        print("Testing Dev TTS...")
        audio = await get_dev_audio("This is boring.")
        if audio and len(audio) > 0:
            print("Dev TTS Success: generated audio size", len(audio))
        else:
            print("Dev TTS Failed: empty audio")
            
    except Exception as e:
        print(f"TTS verification FAILED: {e}")

if __name__ == "__main__":
    asyncio.run(test_tts())
