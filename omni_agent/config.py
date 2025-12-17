import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Screen Constants
SCREEN_WIDTH = int(os.getenv("SCREEN_WIDTH", 1366))
SCREEN_HEIGHT = int(os.getenv("SCREEN_HEIGHT", 768))

# Validation
if not OPENAI_API_KEY:
    print("Warning: OPENAI_API_KEY not found in environment variables.")
