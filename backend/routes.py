def route_after_greet(state):
    user_msg = state["user_input"].lower()
    if any(word in user_msg for word in ["пока", "bye", "выход"]):
        return "farewell"
    return "question"

def route_after_question(state):
    user_msg = state["user_input"].lower()
    if any(word in user_msg for word in ["пока", "bye", "выход", "спасибо"]):
        return "farewell"
    return "task_generate"  # после вопроса идёт генерация задачи
