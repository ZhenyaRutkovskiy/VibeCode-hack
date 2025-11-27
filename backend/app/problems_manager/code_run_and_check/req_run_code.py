import os
import sys

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..get_task_manager.load_task import get_path

current_dir = os.path.dirname(__file__)
backend_path = os.path.abspath(os.path.join(current_dir, "..", "..", ".."))
sys.path.insert(0, backend_path)
import json
import os
import pathlib
import shutil
import subprocess
import uuid

from llm_client import call_llm, clean_response

APP_ROOT = pathlib.Path(__file__).resolve().parent.parent

# Конфигурация Docker
DOCKER_IMAGES = {"python": "sandbox-python:latest", "cpp": "sandbox-cpp:latest"}

DOCKER_CPU = "0.5"
DOCKER_MEMORY = "256m"
DOCKER_PIDS_LIMIT = "64"

router = APIRouter(prefix="/api", tags=["run"])


class RunCodeRequest(BaseModel):
    session_id: str
    task_id: str
    code: str
    language: str
    current_state: dict = None


@router.post("/run_code")
async def run_code(req: RunCodeRequest):
    """
    Минимальная рабочая версия запуска кода в Docker
    """
    print(req)

    try:
        code = req.code
        task_id = int(req.task_id)
        language = req.language.lower()  # Получаем язык

        print(f"Running {language} code for task {task_id}")  # DEBUG

        if not code:
            raise HTTPException(status_code=400, detail="No code provided")

        # Выбираем Docker образ в зависимости от языка
        docker_image = DOCKER_IMAGES.get(language)
        if not docker_image:
            raise HTTPException(
                status_code=400, detail=f"Unsupported language: {language}"
            )

        tmp_dir = pathlib.Path(os.getcwd()) / "sandbox_temp" / str(uuid.uuid4())
        tmp_dir.mkdir(parents=True, exist_ok=True)

        try:
            # ----- сохраняем код с правильным расширением -----
            if language == "python":
                code_path = tmp_dir / "code.py"
            elif language == "cpp":
                code_path = tmp_dir / "code.cpp"
            else:
                code_path = tmp_dir / "code.py"  # fallback

            code_path.write_text(code)

            # ----- копируем problem.json -----
            task_file = APP_ROOT.parent.parent.parent / (
                get_path(task_id) + "problem.json"
            )
            task_checker_file = APP_ROOT.parent.parent.parent / (
                get_path(task_id) + "checker.py"
            )

            if not task_file.exists():
                raise HTTPException(status_code=404, detail="task not found")

            shutil.copy(task_file, tmp_dir / "problem.json")
            shutil.copy(task_checker_file, tmp_dir / "checker.py")

            # ----- собираем docker-команду -----
            cmd = [
                "docker",
                "run",
                "--rm",
                "--cpus",
                DOCKER_CPU,
                "--memory",
                DOCKER_MEMORY,
                "--pids-limit",
                DOCKER_PIDS_LIMIT,
                "--network",
                "none",
                "--security-opt",
                "no-new-privileges",
                "-v",
                f"{str(tmp_dir)}:/app:rw",
                docker_image,  # Используем выбранный образ
            ]

            print(f"Running command: {' '.join(cmd)}")  # DEBUG

            try:
                proc = subprocess.run(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=30,
                )
                print(f"Docker stdout: {proc.stdout}")  # DEBUG
                print(f"Docker stderr: {proc.stderr}")  # DEBUG
                print(f"Docker returncode: {proc.returncode}")  # DEBUG

            except subprocess.TimeoutExpired:
                raise HTTPException(status_code=504, detail="execution_timeout")

            # Парсим результат
            try:
                result = json.loads(proc.stdout)
                print("res: ", result, "\n\n")

                # Обрабатываем ошибку компиляции для C++
                if "compilation_error" in result:
                    return {
                        "results": [],
                        "total_passed": 0,
                        "total_tests": 0,
                        "interviewer_comment": f"Ошибка компиляции: {result['compilation_error']}",
                        "compilation_error": result["compilation_error"],
                    }

                all_tests = result.get("visible_results", []) + result.get(
                    "hidden_results", []
                )
                # Добавляем test_id и stdout для фронтенда
                for i, test in enumerate(all_tests):
                    test["test_id"] = i + 1
                    test["stdout"] = test.get("output", "")
                total_tests = len(all_tests)
                total_passed = sum(1 for test in all_tests if test.get("passed", False))

                if total_passed == total_tests:
                    interviewer_comment = "Все тесты пройдены"
                else:
                    interviewer_comment = f"Пройдено {total_passed}/{total_tests}"

                # Формируем умный ответ на основе состояния
                # Формируем умный ответ на основе состояния
                # Формируем умный ответ на основе состояния
                try:
                    # ПРОВЕРЯЕМ ЕСТЬ ЛИ СООБЩЕНИЕ ИЗ ЧАТА
                    chat_message = None
                    if req.current_state and req.current_state.get("chat_message"):
                        chat_message = req.current_state.get("chat_message")

                    if chat_message:
                        # ЕСЛИ ЕСТЬ СООБЩЕНИЕ ИЗ ЧАТА - отвечаем на вопрос
                        prompt_parts = []

                        prompt_parts.append(f"ВОПРОС ПОЛЬЗОВАТЕЛЯ: {chat_message}")

                        # Контекст для ответа
                        if req.current_state:
                            task_info = req.current_state.get("task_info", {})
                            prompt_parts.append(f"ЗАДАЧА: {task_info.get('title', '')}")

                        prompt_parts.append(
                            f"КОД ПОЛЬЗОВАТЕЛЯ:\n```{language}\n{code}\n```"
                        )
                        prompt_parts.append(
                            f"РЕЗУЛЬТАТЫ ТЕСТОВ: {total_passed}/{total_tests} пройдено"
                        )

                        # ЧЕТКИЕ ИНСТРУКЦИИ ДЛЯ ОТВЕТА НА ВОПРОС
                        prompt_parts.append("""
                ЧЕТКИЕ ИНСТРУКЦИИ ДЛЯ ОТВЕТА НА ВОПРОС:

                1. ОТВЕЧАЙ НА КОНКРЕТНЫЙ ВОПРОС ПОЛЬЗОВАТЕЛЯ
                2. ИСПОЛЬЗУЙ КОНТЕКСТ: код + тесты + задачу
                3. БУДЬ КОНКРЕТНЫМ - дай точный ответ на вопрос
                4. ЕСЛИ ПРОСЯТ ПОДСКАЗКУ - дай подсказку, но не решение
                5. ОТВЕТ: 2-3 предложения МАКСИМУМ
                6. НЕ РАССУЖДАЙ - говори по делу

                ПРИМЕРЫ:
                - Вопрос: "Почему не работает?" → "В строке 2: input() читает строку, нужно split()"
                - Вопрос: "Дайте подсказку" → "Попробуйте проверить обработку ввода на пустые значения"
                - Вопрос: "В чем ошибка?" → "Ошибка в строке 3: сложение строк вместо чисел"

                ЗАПРЕЩЕНО:
                - Отвечать не на вопрос
                - Давать полные решения
                - Писать больше 3 предложений
                - Рассуждать без необходимости
                """)

                    else:
                        # ЕСЛИ НЕТ СООБЩЕНИЯ - стандартный анализ тестов
                        prompt_parts = []

                        # ТОЛЬКО ФАКТЫ
                        if req.current_state:
                            task_info = req.current_state.get("task_info", {})
                            prompt_parts.append(f"ЗАДАЧА: {task_info.get('title', '')}")
                            prompt_parts.append(
                                f"ОПИСАНИЕ: {task_info.get('description', '')}"
                            )

                        prompt_parts.append(f"КОД:\n```{language}\n{code}\n```")
                        prompt_parts.append(
                            f"РЕЗУЛЬТАТЫ: {total_passed}/{total_tests} тестов"
                        )

                        # Детали непройденных тестов
                        if total_passed < total_tests and all_tests:
                            failed_tests = [
                                t for t in all_tests if not t.get("passed", False)
                            ]
                            if failed_tests:
                                prompt_parts.append("ДАННЫЕ НЕПРОЙДЕННЫХ ТЕСТОВ:")
                                for test in failed_tests[:2]:
                                    prompt_parts.append(
                                        f"Ввод: '{test.get('input', '')}' | Ожидалось: '{test.get('expected', '')}' | Получено: '{test.get('stdout', '')}'"
                                    )

                        # СУПЕР-ЧЕТКИЕ ИНСТРУКЦИИ ДЛЯ АНАЛИЗА ТЕСТОВ
                        prompt_parts.append("""
                ЧЕТКИЕ ИНСТРУКЦИИ - НИКАКИХ РАЗМЫШЛЕНИЙ:

                1. АНАЛИЗИРУЙ ТОЛЬКО: код + тесты + условие задачи
                2. НЕ РАССУЖДАЙ "почему может быть ошибка" - говори КОНКРЕТНО
                3. ЕСЛИ ВИДИШЬ ОШИБКУ - укажи ТОЧНУЮ СТРОКУ и КОНКРЕТНОЕ ИСПРАВЛЕНИЕ
                4. ЕСЛИ НЕТ ОЧЕВИДНОЙ ОШИБКИ - дай 1-2 ВОЗМОЖНЫЕ ПРИЧИНЫ МАКСИМУМ
                5. ОТВЕТ: 2-3 предложения МАКСИМУМ
                6. ФОРМАТ: "Проблема: [конкретно]. Решение: [конкретно]"

                ПРИМЕРЫ ПРАВИЛЬНЫХ ОТВЕТОВ:
                - "В строке 2: input() читает всю строку. Исправьте на input().split() для двух чисел"
                - "В строке 3: print(a+b) выводит сумму, но тесты ожидают число. Уберите print если нужно вернуть значение"
                - "Тесты показывают пустой вывод. Проверьте что код действительно выполняется и выводит результат"

                ЗАПРЕЩЕНО:
                - Начинать с "Давайте посмотрим на проблему"
                - Рассуждать "возможно", "вероятно", "может быть"
                - Писать больше 3 предложений
                - Анализировать что-то кроме кода и тестов
                """)

                    prompt = "\n\n".join(prompt_parts)
                    ai_reply = clean_response(call_llm(prompt, max_tokens=150))

                    # ДОПОЛНИТЕЛЬНАЯ ПРОВЕРКА - убираем размышления регуляркой
                    import re

                    # Удаляем фразы-размышления
                    patterns = [
                        r"Давайте посмотрим на проблему[^.]*\.",
                        r"Возможно[^.]*\.",
                        r"Вероятно[^.]*\.",
                        r"Может быть[^.]*\.",
                        r"Другой вариант[^.]*\.",
                        r"Тогда почему[^.]*\.",
                    ]

                    for pattern in patterns:
                        ai_reply = re.sub(pattern, "", ai_reply)

                    # Оставляем только первые 2 предложения
                    sentences = re.split(r"[.!?]+", ai_reply)
                    ai_reply = (
                        ". ".join([s.strip() for s in sentences[:2] if s.strip()]) + "."
                    )

                except Exception as e:
                    print(f"AI analysis error: {e}")
                    ai_reply = f"Пройдено {total_passed}/{total_tests} тестов. Проверьте ввод и вывод данных."
                result = {
                    "results": all_tests,
                    "total_passed": total_passed,
                    "total_tests": total_tests,
                    "interviewer_comment": interviewer_comment,
                    "language": language,
                    "ai_reply": ai_reply,
                    "meta_info": "pipiska",
                }

            except Exception as e:
                print(f"JSON parse error: {e}")  # DEBUG
                result = {
                    "results": [],
                    "total_passed": 0,
                    "total_tests": 0,
                    "interviewer_comment": f"Ошибка обработки результатов: {str(e)}",
                    "language": language,
                }

            return result

        finally:
            # Очистка
            try:
                shutil.rmtree(tmp_dir)
            except Exception as e:
                print(f"Cleanup error: {e}")  # DEBUG

    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")  # DEBUG
        raise HTTPException(status_code=500, detail=str(e))
