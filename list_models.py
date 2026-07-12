import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

def list_available_models():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Please set your GEMINI_API_KEY environment variable.")
        return

    client = genai.Client(api_key=api_key)
    
    print("Available Models:")
    try:
        # We fetch the models and print ones that support generateContent
        models = client.models.list()
        for m in models:
            if "generateContent" in m.supported_actions:
                print(f" - {m.name}")
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    list_available_models()
