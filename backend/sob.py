import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from openai import OpenAI

# -----------------------------
# Настройка OpenAI
# -----------------------------
API_KEY = "sk-Ks_TIXZ2i7iAJzpIERNb6g"
BASE_URL = "https://llm.t1v.scibox.tech/v1"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# -----------------------------
# Тип состояния
# -----------------------------
class State(TypedDict):
    user_input: str
    conversation_stage: str
    ai_response: str
    conversation_count: int

# -----------------------------
# Вызов LLM
# -----------------------------
def call_llm(prompt: str, max_tokens: int = 1000) -> str:
    response = client.chat.completions.create(
        model="qwen3-32b-awq",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=max_tokens
    )
    return response.choices[0].message.content.strip()

# -----------------------------
# Очистка ответа от <think>
# -----------------------------
def clean_response(text: str) -> str:
    return text.replace("<think>", "").replace("</think>", "").strip()

# -----------------------------
# Узлы графа
# -----------------------------
def node_greet(state: State) -> State:
    prompt = (
        f"Пользователь сказал: {state['user_input']}. "
        "Ответь дружелюбно одним полным предложением, **без размышлений**, только ответ."
    )
    response = clean_response(call_llm(prompt, max_tokens=50))
    return {**state, "conversation_stage": "greet", "ai_response": response, "conversation_count": state.get("conversation_count",0)+1}

def node_question(state: State) -> State:
    prompt = (
        f"Пользователь спрашивает: {state['user_input']}. "
        "Ответь сразу одним дружелюбным полным предложением, **без размышлений**, без пояснений, только ответ."
    )
    response = clean_response(call_llm(prompt, max_tokens=100))
    return {**state, "conversation_stage": "question", "ai_response": response, "conversation_count": state.get("conversation_count",0)+1}

def node_farewell(state: State) -> State:
    prompt = (
        f"Пользователь сказал: {state['user_input']}. "
        "Попрощайся дружелюбно одним полным предложением, **без размышлений**, только ответ."
    )
    response = clean_response(call_llm(prompt, max_tokens=50))
    return {**state, "conversation_stage": "farewell", "ai_response": response, "conversation_count": state.get("conversation_count",0)+1}

# -----------------------------
# Логика переходов
# -----------------------------
def route_after_greet(state: State) -> str:
    user_msg = state["user_input"].lower()
    if any(word in user_msg for word in ["пока", "bye", "выход"]):
        return "farewell"
    return "question"

def route_after_question(state: State) -> str:
    user_msg = state["user_input"].lower()
    if any(word in user_msg for word in ["пока", "bye", "выход", "спасибо"]):
        return "farewell"
    return "question"

# -----------------------------
# Сборка графа
# -----------------------------
builder = StateGraph(State)
builder.add_node("greet", node_greet)
builder.add_node("question", node_question)
builder.add_node("farewell", node_farewell)

builder.add_edge(START, "greet")
builder.add_conditional_edges("greet", route_after_greet, {"question": "question", "farewell": "farewell"})
builder.add_conditional_edges("question", route_after_question, {"question": "question", "farewell": "farewell"})
builder.add_edge("farewell", END)

graph = builder.compile()

# -----------------------------
# Интерактивный чат
# -----------------------------
def interactive_chat():
    state: State = {
        "user_input": "",
        "conversation_stage": "",
        "ai_response": "",
        "conversation_count": 0
    }

    print("=== Диалог с AI запущен ===")
    while True:
        user_input = input("Вы: ").strip()
        state["user_input"] = user_input

        # Выход по ключевым словам
        if user_input.lower() in ["выход", "exit", "quit", "пока", "до свидания"]:
            state = node_farewell(state)
            print("AI:", state["ai_response"])
            break

        # Определяем следующий узел через граф
        if state["conversation_stage"] == "":
            state = node_greet(state)
        elif state["conversation_stage"] == "greet":
            next_node = route_after_greet(state)
            state = node_question(state) if next_node == "question" else node_farewell(state)
        else:  # question
            next_node = route_after_question(state)
            state = node_question(state) if next_node == "question" else node_farewell(state)

        print("AI:", state["ai_response"])

# -----------------------------
# Запуск
# -----------------------------
if __name__ == "__main__":
    interactive_chat()
