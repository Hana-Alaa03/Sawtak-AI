
import os
import hashlib
from dotenv import load_dotenv

# Preserve the default loading behavior used by gemini_summarizer
load_dotenv()

import src.summarization.gemini_summarizer as gs

def fingerprint(key):
    if not key:
        return "MISSING"
    return hashlib.sha256(key.encode()).hexdigest()[:12]

env_key = os.getenv("GEMINI_API_KEY")
module_key = gs.GEMINI_API_KEY

print("Environment key fingerprint:", fingerprint(env_key))
print("Summarizer key fingerprint:", fingerprint(module_key))
print("Keys match:", env_key == module_key)
