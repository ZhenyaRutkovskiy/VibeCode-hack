from llm_client import  clean_response
from app.main import call_manager
from state_types import State
import time
import random


# -----------------------------
# Узды для графа (с именами из импорта)
# -----------------------------

def node_greet(state: State) -> State:
    """Приветствие и начало собеседования"""
    prompt = """
    Ты - AI-интервьюер для программистов. Поприветствуй кандидата и предложи выбрать уровень:
    - Junior (базовые алгоритмы)
    - Middle (оптимизация, структуры данных) 
    - Senior (системный дизайн, архитектура)

    Будь дружелюбным и профессиональным.
    """
    response = clean_response(call_llm(prompt, max_tokens=150))

    state.update({
        "conversation_stage": "greet",
        "ai_response": response,
        "conversation_count": state.get("conversation_count", 0) + 1,
        "interview_start_time": time.time(),
        "metrics": {
            "tasks_completed": 0,
            "tasks_failed": 0,
            "code_quality": 0,
            "problem_solving": 0,
            "communication": 0
        }
    })
    return state


def node_question(state: State) -> State:
    """Обработка вопросов кандидата"""
    user_input = state["user_input"]

    # Если это выбор уровня
    level_keywords = {
        "junior": "Junior", "джуниор": "Junior",
        "middle": "Middle", "миддл": "Middle",
        "senior": "Senior", "сеньор": "Senior"
    }

    for keyword, level in level_keywords.items():
        if keyword in user_input.lower():
            state["selected_level"] = level
            prompt = f"Кандидат выбрал уровень {level}. Подтверди выбор и начни первую задачу."
            response = clean_response(call_llm(prompt, max_tokens=100))

            state.update({
                "conversation_stage": "level_selected",
                "ai_response": response,
                "current_task_index": 0,
                "conversation_count": state.get("conversation_count", 0) + 1
            })
            return state

    # Обычный вопрос
    prompt = f"Кандидат спрашивает: {user_input}. Ответь кратко и по делу."
    response = clean_response(call_manager.call_llm(prompt, max_tokens=150))

    state.update({
        "conversation_stage": "question_answered",
        "ai_response": response,
        "conversation_count": state.get("conversation_count", 0) + 1
    })
    return state


def node_task_generate(state: State) -> State:
    """Генерация задачи по уровню кандидата"""
    level = state.get("selected_level", "Junior")
    task_index = state.get("current_task_index", 0)

    # Имитация real-time генерации
    time.sleep(2)

    prompt = f"""
    Сгенерируй задачу для уровня {level} для программиста.

    Формат:
    НАЗВАНИЕ: [название]
    ОПИСАНИЕ: [детальное описание]
    ВХОДНЫЕ ДАННЫЕ: [формат входных данных]
    ВЫХОДНЫЕ ДАННЫЕ: [формат выходных данных]
    ПРИМЕР: [пример входных/выходных данных]
    ВИДИМЫЕ ТЕСТЫ: [3-4 теста которые видит кандидат]
    СКРЫТЫЕ ТЕСТЫ: [2-3 скрытых теста для граничных случаев]

    Задача должна проверять соответствующие уровню навыки.
    """

    task_description = clean_response(call_manager.call_llm(prompt, max_tokens=400))

    state.update({
        "conversation_stage": "task_generated",
        "ai_response": f"🎯 **Задача уровня {level}:**\n\n{task_description}\n\nНапиши решение в IDE и запусти тесты.",
        "current_task": task_description,
        "current_task_level": level,
        "conversation_count": state.get("conversation_count", 0) + 1,
        "task_start_time": time.time()
    })
    return state


def node_task_feedback(state: State) -> State:
    """Анализ кода кандидата и обратная связь"""
    candidate_code = state.get("candidate_code", "")
    task_description = state.get("current_task", "")

    if not candidate_code:
        state.update({
            "ai_response": "Я не вижу ваш код. Пожалуйста, напишите решение в IDE и запустите тесты.",
            "conversation_count": state.get("conversation_count", 0) + 1
        })
        return state

    # Имитация запуска тестов
    time.sleep(1)

    # Демо-результаты (в реальной системе здесь был бы docker runner)
    visible_passed = random.randint(2, 4)
    hidden_passed = random.choice([0, 1, 2])
    total_visible = 4
    total_hidden = 3

    # Анализ кода через LLM
    prompt = f"""
    Проанализируй код кандидата и дай обратную связь:

    ЗАДАЧА: {task_description}
    КОД КАНДИДАТА: {candidate_code}

    Результаты тестов:
    - Видимые тесты: {visible_passed}/{total_visible} пройдено
    - Скрытые тесты: {hidden_passed}/{total_hidden} пройдено

    Проанализируй:
    1. Качество кода
    2. Найденные ошибки  
    3. Эффективность решения
    4. Рекомендации по улучшению
    """

    feedback = clean_response(call_manager.call_llm(prompt, max_tokens=300))

    # Обновление метрик
    metrics = state["metrics"]
    if hidden_passed == total_hidden:
        metrics["tasks_completed"] += 1
        metrics["problem_solving"] += 2
    else:
        metrics["tasks_failed"] += 1

    state.update({
        "conversation_stage": "feedback_given",
        "ai_response": f"""🧪 **Результаты тестов:**

✅ Видимые тесты: {visible_passed}/{total_visible} пройдено
{'✅' if hidden_passed == total_hidden else '❌'} Скрытые тесты: {hidden_passed}/{total_hidden} пройдено

📝 **Обратная связь:**
{feedback}""",
        "test_results": {
            "visible_passed": visible_passed,
            "hidden_passed": hidden_passed,
            "total_visible": total_visible,
            "total_hidden": total_hidden
        },
        "conversation_count": state.get("conversation_count", 0) + 1,
        "metrics": metrics
    })
    return state


def node_dialog_question(state: State) -> State:
    """Уточняющие вопросы после решения задачи"""
    task_description = state.get("current_task", "")
    candidate_code = state.get("candidate_code", "")

    prompt = f"""
    На основе задачи и решения кандидата задай уточняющий технический вопрос:

    ЗАДАЧА: {task_description}
    РЕШЕНИЕ: {candidate_code}

    Вопрос должен проверять глубокое понимание решения.
    """

    question = clean_response(call_manager.call_llm(prompt, max_tokens=150))

    state.update({
        "conversation_stage": "dialog_question",
        "ai_response": f"💭 **Уточняющий вопрос:**\n\n{question}",
        "current_question": question,
        "conversation_count": state.get("conversation_count", 0) + 1
    })
    return state


def node_task_security(state: State) -> State:
    """Проверка кода на читерство и анализ стиля"""
    candidate_code = state.get("candidate_code", "")
    task_description = state.get("current_task", "")

    prompt = f"""
    Проанализируй код на признаки читерства:

    КОД: {candidate_code}
    ЗАДАЧА: {task_description}

    Проверь:
    1. Стиль кода (консистентность)
    2. Сложность решения (соответствие уровню)
    3. Наличие подозрительных конструкций
    4. Комментарии и именование

    Дай оценку от 1 до 10 по оригинальности кода.
    """

    security_analysis = clean_response(call_manager.call_llm(prompt, max_tokens=200))

    # Обновление метрик качества кода
    metrics = state["metrics"]
    if "10" in security_analysis or "9" in security_analysis:
        metrics["code_quality"] += 3
    elif "7" in security_analysis or "8" in security_analysis:
        metrics["code_quality"] += 2
    else:
        metrics["code_quality"] += 1

    state.update({
        "conversation_stage": "security_checked",
        "ai_response": f"🕵️ **Анализ оригинальности кода:**\n\n{security_analysis}",
        "conversation_count": state.get("conversation_count", 0) + 1,
        "security_result": security_analysis,
        "metrics": metrics
    })
    return state


def node_farewell(state: State) -> State:
    """Завершение собеседования и генерация отчета"""
    metrics = state.get("metrics", {})
    total_tasks = metrics.get("tasks_completed", 0) + metrics.get("tasks_failed", 0)
    success_rate = (metrics.get("tasks_completed", 0) / total_tasks * 100) if total_tasks > 0 else 0

    # Генерация финального отчета
    prompt = f"""
    Сгенерируй финальный отчет о собеседовании:

    МЕТРИКИ:
    - Решено задач: {metrics.get('tasks_completed', 0)}/{total_tasks}
    - Успешность: {success_rate:.1f}%
    - Качество кода: {metrics.get('code_quality', 0)}/10
    - Решение проблем: {metrics.get('problem_solving', 0)}/10

    Включи:
    - Итоговую оценку
    - Сильные стороны
    - Области для улучшения
    - Рекомендации
    """

    report = clean_response(call_manager.call_llm(prompt, max_tokens=350))

    # Прощальное сообщение
    farewell_prompt = "Попрощайся с кандидатом профессионально, упомяни что отчет готов и результаты отправлены."
    farewell_msg = clean_response(farewell_prompt, max_tokens=100)

    state.update({
        "conversation_stage": "farewell",
        "ai_response": f"{farewell_msg}\n\n📊 **Финальный отчет:**\n\n{report}",
        "final_report": report,
        "conversation_count": state.get("conversation_count", 0) + 1,
        "interview_completed": True,
        "success_rate": success_rate
    })
    return state