import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("No GOOGLE_API_KEY found in .env")
else:
    # Clean up the key just in case it has quotes
    api_key = api_key.strip('"').strip("'")
    genai.configure(api_key=api_key)
    try:
        print("Available models for your API Key:")
        found = False
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
                found = True
        if not found:
            print("Your API key has NO access to any generateContent models.")
    except Exception as e:
        print(f"Error listing models: {e}")
