// Import agent images
import PEPPER_IMG from '../assets/PEPPER.png';
import DUTCH_IMG from '../assets/DUTCH.png';
import EVA_IMG from '../assets/EVA.png';
import ZOYA_IMG from '../assets/ZOYA.png';
import AARAV_IMG from '../assets/AARAV.png';

// Unified Voice and Agent Definitions
export const VOICES = [
    {
        name: "Pepper",
        role: "Social Architect",
        image: PEPPER_IMG,
        voice: "en-US-AvaNeural",
        greeting: "Hi I am Pepper, your neural companion.",
        accent: "US English (Neural)",
        description: "Specializes in emotional intelligence, complex browser tasks, and social coordination.",
        audio: "http://localhost:8000/static/references/pepper_agent.wav",
        authorized: "http://localhost:8000/static/references/pepper_authorized.wav",
        denied: "http://localhost:8000/static/references/pepper_denied.wav",
        id: "pepper"
    },
    {
        name: "Dutch",
        role: "Systems Specialist",
        image: DUTCH_IMG,
        voice: "en-US-AndrewNeural",
        greeting: "Dutch here. Systems are optimized and ready for deployment.",
        accent: "US English (Neural)",
        description: "Focused on technical execution, infrastructure, and rapid OS-level operations.",
        audio: "http://localhost:8000/static/references/dutch_agent.wav",
        authorized: "http://localhost:8000/static/references/dutch_authorized.wav",
        denied: "http://localhost:8000/static/references/dutch_denied.wav",
        id: "dutch"
    },
    {
        name: "Eva",
        role: "Strategic Analyst",
        image: EVA_IMG,
        voice: "en-US-EmmaNeural",
        greeting: "Eva here. I've organized your schedule for maximum efficiency.",
        accent: "US English (Neural)",
        description: "Expert in logic, pattern recognition, and long-term planning.",
        audio: "http://localhost:8000/static/references/eva_agent.wav",
        authorized: "http://localhost:8000/static/references/eva_authorized.wav",
        denied: "http://localhost:8000/static/references/eva_denied.wav",
        id: "eva"
    },
    {
        name: "Zoya",
        role: "Language Specialist",
        image: ZOYA_IMG,
        voice: "ur-IN-GulNeural",
        greeting: "اسلام علیکم! میں زویا ہوں۔ میں آپ کی اردو اسپیشلسٹ ہوں اور آپ کی بہتر مدد کے لیے تیار ہوں۔",
        accent: "Urdu (Neural)",
        description: "Specialized in multilingual support and regional cultural context.",
        audio: "http://localhost:8000/static/references/zoya_agent.wav",
        authorized: "http://localhost:8000/static/references/zoya_authorized.wav",
        denied: "http://localhost:8000/static/references/zoya_denied.wav",
        id: "zoya"
    },
    {
        name: "Aarav",
        role: "Hindi Specialist",
        image: AARAV_IMG,
        voice: "hi-IN-SwaraNeural",
        greeting: "नमस्ते! میں آرو ہوں، آپ کا ہندی اسسٹنٹ۔",
        accent: "Hindi (Neural)",
        description: "Focuses on providing assistance in Hindi with cultural nuance.",
        audio: "http://localhost:8000/static/references/aarav_agent.wav",
        authorized: "http://localhost:8000/static/references/aarav_authorized.wav",
        denied: "http://localhost:8000/static/references/aarav_denied.wav",
        id: "aarav"
    }
];

// Added for backward compatibility with App.jsx
export const voices = VOICES;

export const getVoiceByName = (name) => {
    return VOICES.find(v => v.name.toLowerCase() === name.toLowerCase()) || VOICES[0];
};

export const getVoiceById = (id) => {
    return VOICES.find(v => v.id === id) || VOICES[0];
};
