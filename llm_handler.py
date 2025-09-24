import os
import requests
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

def get_golden_sentences(text):
    if not DEEPSEEK_API_KEY:
        print("Warning: DEEPSEEK_API_KEY not found. Skipping AI highlighting.")
        return text

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
    }

    data = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant that extracts key sentences from a given text.",
            },
            {"role": "user", "content": f"Extract the key sentences from the following text: {text}"},
        ],
    }

    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data)
        response.raise_for_status()  # Raise an exception for bad status codes
        
        # Assuming the API returns the key sentences in the response
        # You might need to adjust the parsing based on the actual API response
        key_sentences = response.json()['choices'][0]['message']['content']
        
        # Highlight the key sentences in the original text
        for sentence in key_sentences.split('\n'):
            text = text.replace(sentence, f'<span class="highlight">{sentence}</span>')
        return text

    except requests.exceptions.RequestException as e:
        print(f"Error calling DeepSeek API: {e}")
        return text
