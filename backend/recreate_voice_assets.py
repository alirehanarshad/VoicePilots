import asyncio
import edge_tts
import os

VOICE_MAP = {
    "Pepper": {
        "voice": "en-US-AvaNeural",
        "phrases": {
            "agent": "Hi I am Pepper, your neural companion.",
            "authorized": "Authorized.",
            "denied": "Denied."
        }
    },
    "Dutch": {
        "voice": "en-US-AndrewNeural",
        "phrases": {
            "agent": "Dutch here. Systems are optimized and ready for deployment.",
            "authorized": "Authorized.",
            "denied": "Denied."
        }
    },
    "Eva": {
        "voice": "en-US-EmmaNeural",
        "phrases": {
            "agent": "Eva here. I've organized your schedule for maximum efficiency.",
            "authorized": "Authorized.",
            "denied": "Denied."
        }
    },
    "Zoya": {
        "voice": "ur-IN-GulNeural",
        "phrases": {
            "agent": "السلام علیکم! میں زویا ہوں۔ میں آپ کی اردو اسپیشلسٹ ہوں اور آپ کی بہتر مدد کے لیے تیار ہوں۔",
            "authorized": "تصدیق شدہ۔",
            "denied": "مسترد کر دیا گیا۔"
        }
    },
    "Aarav": {
        "voice": "hi-IN-SwaraNeural",
        "phrases": {
            "agent": "नमस्ते! मैं आरव हूँ, आपका हिंदी असिस्टेंट।",
            "authorized": "अधिकृत।",
            "denied": "अस्वीकृत।"
        }
    }
}

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "static", "references")

async def recreate_voices():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    for agent, data in VOICE_MAP.items():
        voice = data["voice"]
        for suffix, text in data["phrases"].items():
            print(f"Generating {suffix} voice for {agent} ({voice})...")
            output_path = os.path.join(OUTPUT_DIR, f"{agent.lower()}_{suffix}.wav")
            
            # Use edge-tts to generate with default rate (1.0x) for all agents
            rate = "+0%"
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(output_path)
            print(f"  Saved to {output_path}")

if __name__ == "__main__":
    asyncio.run(recreate_voices())
