from typing import TypedDict, List, Dict

class TaskResult(TypedDict):
    code: str
    visible_tests: Dict[str, bool]
    hidden_tests: Dict[str, bool]

class State(TypedDict):
    user_input: str
    conversation_stage: str
    ai_response: str
    conversation_count: int
    current_task: str
    task_results: List[TaskResult]
    metrics: Dict[str, int]
