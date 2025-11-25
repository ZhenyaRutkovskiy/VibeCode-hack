from fastapi import APIRouter, HTTPException
from backend.app.schemas import RunCodeRequest

import os
import shutil
import uuid
import subprocess
import json
import pathlib

APP_ROOT = pathlib.Path(__file__).resolve().parent.parent
TASKS_DIR = APP_ROOT / "get_task_manager"

# Конфигурация Docker
DOCKER_IMAGE = "sandbox-python:latest"
DOCKER_CPU = "0.5"        # --cpus
DOCKER_MEMORY = "256m"    # --memory
DOCKER_PIDS_LIMIT = "64"


router = APIRouter(prefix="/api", tags=["run"])

@router.post("/run_code")
async def run_code(req: RunCodeRequest):
    """
    Минимальная рабочая версия запуска кода в Docker
    """
    try:
        code = req.code
        task_id = 'problem1'#req.task_id

        print(code)

        if not code:
            raise HTTPException(status_code=400, detail="No code provided")

        print(f"Running code for task {task_id}")  # DEBUG

        tmp_dir = pathlib.Path(os.getcwd()) / "sandbox_temp" / str(uuid.uuid4())
        tmp_dir.mkdir(parents=True, exist_ok=True)

        try:
            # ----- сохраняем код -----
            code_path = tmp_dir / "code.py"
            code_path.write_text(code)

            # ----- копируем problem.json -----
            task_file = TASKS_DIR / f"{task_id}.json"
            if not task_file.exists():
                raise HTTPException(status_code=404, detail="task not found")

            shutil.copy(task_file, tmp_dir / "problem.json")

            # ----- собираем docker-команду -----
            cmd = [
                "docker", "run", "--rm",
                "--cpus", DOCKER_CPU,
                "--memory", DOCKER_MEMORY,
                "--pids-limit", DOCKER_PIDS_LIMIT,
                "--network", "none",
                "--security-opt", "no-new-privileges",
                "-v", f"{str(tmp_dir)}:/app:rw",
                DOCKER_IMAGE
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
                    timeout=30
                )
                print(f"Docker stdout: {proc.stdout}")  # DEBUG
                print(f"Docker stderr: {proc.stderr}")  # DEBUG
                print(f"Docker returncode: {proc.returncode}")  # DEBUG

            except subprocess.TimeoutExpired:
                raise HTTPException(status_code=504, detail="execution_timeout")

            # Парсим результат
            try:
                result = json.loads(proc.stdout)
                print('res: ', result, '\n\n')

                all_tests = result["visible_results"] + result["hidden_results"]
                total_tests = len(all_tests)
                total_passed = sum(1 for test in all_tests if test["passed"])

                if total_passed == total_tests:
                    interviewer_comment = "Все тесты пройдены"
                else:
                    interviewer_comment = f"Пройдено {total_passed}/{total_tests}"

                result = {
                    "results": all_tests,
                    "total_passed": total_passed,
                    "total_tests": total_tests,
                    "interviewer_comment": interviewer_comment,
                }

            except Exception as e:
                print(f"JSON parse error: {e}")  # DEBUG
                # result = {
                #     "error": "parse_error",
                #     "stdout": proc.stdout,
                #     "stderr": proc.stderr,
                #     "returncode": proc.returncode
                # }

                result = {
                    "results": all_tests,
                    "total_passed": total_passed,
                    "total_tests": total_tests,
                    "interviewer_comment": interviewer_comment,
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
