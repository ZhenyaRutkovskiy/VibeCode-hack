from langgraph.graph import StateGraph, START, END
from state_types import State
from nodes import node_greet, node_question, node_task_generate, node_task_feedback, node_dialog_question, node_farewell
from routes import route_after_greet, route_after_question

builder = StateGraph(State)

builder.add_node("greet", node_greet)
builder.add_node("question", node_question)
builder.add_node("task_generate", node_task_generate)
builder.add_node("task_feedback", node_task_feedback)
builder.add_node("dialog_question", node_dialog_question)
builder.add_node("farewell", node_farewell)

builder.add_edge(START, "greet")
builder.add_conditional_edges("greet", route_after_greet, {"question": "question", "farewell": "farewell"})
builder.add_conditional_edges("question", route_after_question, {"task_generate": "task_generate", "farewell": "farewell"})
builder.add_edge("farewell", END)

graph = builder.compile()
