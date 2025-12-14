import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('GEMINI_API_KEY')
if not API_KEY:
    print("No API Key found")
    exit(1)

print(f"Key found: {API_KEY[:4]}...{API_KEY[-4:]}")

url = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"
response = requests.get(url)

if response.status_code == 200:
    models = response.json().get('models', [])
    print("Available Models:")
    for m in models:
        if 'generateContent' in m.get('supportedGenerationMethods', []):
            print(f"- {m['name']}")
else:
    print(f"Error ({response.status_code}): {response.text}")
