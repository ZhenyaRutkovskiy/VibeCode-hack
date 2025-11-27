import warnings
API_KEY = "sk-Ks_TIXZ2i7iAJzpIERNb6g"
BASE_URL = "https://llm.t1v.scibox.tech/v1"
MODEL_NAME = "qwen3-32b-awq"

from openai import OpenAI

warnings.filterwarnings("ignore")

# client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

class LLMCallManager:
    def __init__(self):
        self.client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
        self.cnt = 0

    def call_llm(self, prompt: str, max_tokens: int = 1000) -> str:
        """Прямой вызов LLM через API."""
        print('Номер вызова ЛЛМ:', self.cnt)
        self.cnt += 1
        response = self.client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()

def clean_response(text: str) -> str:
    """Удаление <think> тегов и лишних пробелов."""
    return text.replace("<think>", "").replace("</think>", "").strip()
