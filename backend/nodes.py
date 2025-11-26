from llm_client import call_llm, clean_response
from state_types import State, TaskResult

# -----------------------------
# Узлы
# -----------------------------
def node_greet(state: State) -> State:
    prompt = f"Пользователь сказал: {state['user_input']}. Ответь дружелюбно одним полным предложением, без размышлений."
    response = clean_response(call_llm(prompt, max_tokens=50))
    state.update({
        "conversation_stage": "greet",
        "ai_response": response,
        "conversation_count": state.get("conversation_count", 0) + 1
    })
    return state

def node_question(state: State) -> State:
    prompt = f"Пользователь спрашивает: {state['user_input']}. Ответь дружелюбно и коротко, без размышлений."
    response = clean_response(call_llm(prompt, max_tokens=100))
    state.update({
        "conversation_stage": "question",
        "ai_response": response,
        "conversation_count": state.get("conversation_count", 0) + 1
    })
    return state

def node_task_generate(state: State, level: str = "Junior") -> State:
    """Генерация задачи через LLM по уровню кандидата."""
    prompt = f"Сгенерируй задачу уровня {level} с видимыми и скрытыми тестами для кандидата."
    task_description = clean_response(call_llm(prompt, max_tokens=300))
    state.update({
        "conversation_stage": "task_generate",
        "ai_response": f"Новая задача: {task_description}",
        "current_task": task_description,
        "conversation_count": state.get("conversation_count",0)+1
    })
    return state

def node_task_feedback(state: State, candidate_code: str) -> State:
    """Анализ ошибки LLM и подсказка."""
    prompt = f"Код кандидата:\n{candidate_code}\nЗадача:\n{state['current_task']}\nПроанализируй ошибки и дай короткую подсказку."
    feedback = clean_response(call_llm(prompt, max_tokens=200))
    state.update({
        "conversation_stage": "task_feedback",
        "ai_response": feedback,
        "conversation_count": state.get("conversation_count",0)+1
    })
    return state

def node_dialog_question(state: State) -> State:
    """Уточняющий вопрос после задачи."""
    prompt = f"Проведи уточняющий вопрос по задаче: {state['current_task']} и дай короткий вопрос кандидату."
    response = clean_response(call_llm(prompt, max_tokens=100))
    state.update({
        "conversation_stage": "dialog_question",
        "ai_response": response,
        "conversation_count": state.get("conversation_count",0)+1
    })
    return state

def node_farewell(state: State) -> State:
    prompt = f"Пользователь сказал: {state['user_input']}. Попрощайся дружелюбно одним предложением."
    response = clean_response(call_llm(prompt, max_tokens=50))
    state.update({
        "conversation_stage": "farewell",
        "ai_response": response,
        "conversation_count": state.get("conversation_count",0)+1
    })
    return state
