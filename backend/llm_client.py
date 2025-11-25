import warnings
from openai import OpenAI
from config import API_KEY, BASE_URL, MODEL_NAME

warnings.filterwarnings("ignore")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def call_llm(prompt: str, max_tokens: int = 1000) -> str:
    """Прямой вызов LLM через API."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=max_tokens
    )
    return response.choices[0].message.content.strip()

def clean_response(text: str) -> str:
    """Удаление <think> тегов и лишних пробелов."""
    return text.replace("<think>", "").replace("</think>", "").strip()
