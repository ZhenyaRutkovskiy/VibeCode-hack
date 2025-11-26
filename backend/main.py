from state_types import State
from nodes import node_greet, node_question, node_task_generate, node_task_feedback, node_dialog_question, node_farewell
from graph_builder import graph

def interactive_chat():
    state: State = {
        "user_input": "",
        "conversation_stage": "",
        "ai_response": "",
        "conversation_count": 0,
        "current_task": "",
        "task_results": [],
        "metrics": {}
    }

    print("=== AI-интервьюер запущен ===")
    while True:
        user_input = input("Вы: ").strip()
        state["user_input"] = user_input

        if user_input.lower() in ["выход", "exit", "quit", "пока", "до свидания"]:
            state = node_farewell(state)
            print("AI:", state["ai_response"])
            break

        if state["conversation_stage"] == "":
            state = node_greet(state)
        elif state["conversation_stage"] == "greet":
            from routes import route_after_greet
            next_node = route_after_greet(state)
            state = node_question(state) if next_node == "question" else node_farewell(state)
        elif state["conversation_stage"] == "question":
            from routes import route_after_question
            next_node = route_after_question(state)
            state = node_task_generate(state) if next_node == "task_generate" else node_farewell(state)
        elif state["conversation_stage"] == "task_generate":
            # эмулируем код кандидата (для теста)
            candidate_code = input("Введите код кандидата: ")
            state = node_task_feedback(state, candidate_code)
        elif state["conversation_stage"] == "task_feedback":
            state = node_dialog_question(state)
        else:
            state = node_question(state)

        print("AI:", state["ai_response"])

if __name__ == "__main__":
    interactive_chat()
