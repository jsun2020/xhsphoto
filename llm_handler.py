import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# It's good practice to load the API key from environment variables
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com/v1")

def get_name_and_keyword(text):
    """
    Calls the DeepSeek LLM to extract the author's name and a core keyword from the text.
    """
    if not os.getenv("DEEPSEEK_API_KEY"):
        print("Warning: DEEPSEEK_API_KEY not found. Skipping AI name and keyword extraction.")
        return None, None

    prompt = f'''Read the article and extract:

name: the author’s name (from byline or self-introduction; return null if not found).
core_keyword: the single most central concept/term of the article (1–3 words, choose the term most emphasized/repeated and essential to the thesis).
Output only this JSON (no extra text):
{{
"name": "...",
"core_keyword": "..."
}}
Rules:
Use the article’s original language for both fields (e.g., keep Chinese names/terms in Chinese).
If multiple candidates exist, pick the one with highest centrality (title/topic focus > frequency > early placement).
Do not infer beyond the text; no explanations or lists.

Article:
{text}
'''

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "You are an expert in content analysis. Your task is to extract the author's name and the core keyword from the given article."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        name = result.get("name")
        core_keyword = result.get("core_keyword")
        
        print("--- AI Name and Keyword Extraction ---")
        print(f"Name: {name}")
        print(f"Core Keyword: {core_keyword}")
        print("------------------------------------")
        
        return name, core_keyword

    except Exception as e:
        print(f"Error calling DeepSeek API for name and keyword extraction: {e}")
        return None, None

def get_styled_text_data(text):
    """
    Calls the DeepSeek LLM with function calling to extract golden sentences and bold phrases.
    """
    if not os.getenv("DEEPSEEK_API_KEY"):
        print("Warning: DEEPSEEK_API_KEY not found. Skipping AI styling.")
        return [], []

    tools = [
        {
            "type": "function",
            "function": {
                "name": "extract_styles",
                "description": "Extracts golden sentences and bold phrases from a text.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "golden_sentences": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Key sentences that convey the main message or conclusion."
                        },
                        "bold_phrases": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Keywords or key terms that are being introduced or defined."
                        },
                        "viewpoint_statements": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Sentences that express a clear viewpoint or opinion of the author."
                        }
                    },
                    "required": ["golden_sentences", "bold_phrases", "viewpoint_statements"]
                }
            }
        }
    ]

    messages = [
        {
            "role": "system",
            "content": "You are an expert in content analysis. Your task is to analyze the given article and extract key sentences and phrases. You must identify three types of text: 1. Golden Sentences: These are the most important sentences that convey the main message, conclusion, or key takeaway of a paragraph. They are the core insights the reader should remember. 2. Bold Phrases: These are the keywords or key terms that are being introduced or defined, usually at the beginning of a list or a section. 3. Viewpoint Statements: These are sentences that express a clear viewpoint or opinion of the author. They should start on a new line. Please return the identified sentences and phrases by calling the extract_styles function with the appropriate arguments."
        },
        {
            "role": "user",
            "content": text
        }
    ]

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )
        
        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        if tool_calls:
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                if function_name == 'extract_styles':
                    function_args = json.loads(tool_call.function.arguments)
                    golden_sentences = function_args.get("golden_sentences", [])
                    bold_phrases = function_args.get("bold_phrases", [])
                    viewpoint_statements = function_args.get("viewpoint_statements", [])
                    print("--- AI Styling Data ---")
                    print(f"Golden Sentences: {golden_sentences}")
                    print(f"Bold Phrases: {bold_phrases}")
                    print(f"Viewpoint Statements: {viewpoint_statements}")
                    print("-----------------------")
                    return golden_sentences, bold_phrases, viewpoint_statements

    except Exception as e:
        print(f"Error calling DeepSeek API: {e}")
    
    return [], [], []