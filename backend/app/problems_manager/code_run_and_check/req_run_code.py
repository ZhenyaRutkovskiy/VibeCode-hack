from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..get_task_manager.load_task import get_path

import os
import shutil
import uuid
import subprocess
import json
import pathlib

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
        task_id = 0  # req.task_id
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
                total_tests = len(all_tests)
                total_passed = sum(1 for test in all_tests if test.get("passed", False))

                if total_passed == total_tests:
                    interviewer_comment = "Все тесты пройдены"
                else:
                    interviewer_comment = f"Пройдено {total_passed}/{total_tests}"

                # Формируем умный ответ на основе состояния
                if req.current_state:
                    task_info = req.current_state.get("task_info", {})
                    test_results = req.current_state.get("test_results", {})
                    
                    ai_reply = f"Проанализировал ваше решение задачи '{task_info.get('title', 'Без названия')}'. "
                    ai_reply += f"Прогресс: {test_results.get('progress', '0%')}. "
                    ai_reply += f"Код: {code[:50]}... Совет: проверьте логику и граничные случаи."
                else:
                    ai_reply = f"Эхо: {code[:50]}... Совет: опишите свой подход кратко и проверьте граничные случаи."
                
                result = {
                    "results": all_tests,
                    "total_passed": total_passed,
                    "total_tests": total_tests,
                    "interviewer_comment": interviewer_comment,
                    "language": language,
                    "ai_reply": ai_reply,
                    "meta_info": "pipiska"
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
