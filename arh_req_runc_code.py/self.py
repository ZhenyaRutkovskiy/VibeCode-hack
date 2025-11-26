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














=======================
#!/usr/bin/env python3
import json
import subprocess
import sys
import os
from pathlib import Path
import traceback

APP_DIR = Path("/app")


def load_problem():
    p = APP_DIR / "problem.json"
    if not p.exists():
        print(json.dumps({"error": "problem.json not found"}))
        sys.exit(1)
    return json.loads(p.read_text())


def detect_language():
    """Определяет язык программирования по расширению файла"""
    code_file = APP_DIR / "code.py"
    cpp_file = APP_DIR / "code.cpp"
    c_file = APP_DIR / "code.c"

    if cpp_file.exists():
        return "cpp"
    elif c_file.exists():
        return "c"
    elif code_file.exists():
        return "python"
    else:
        return "unknown"


def compile_cpp():
    """Компилирует C++ код"""
    try:
        cmd = ["g++", "-std=c++17", "-O2", "-o", "/app/code", "/app/code.cpp"]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=10)
        if result.returncode != 0:
            return {"error": f"Compilation failed: {result.stderr}"}
        return {"success": True}
    except subprocess.TimeoutExpired:
        return {"error": "Compilation timeout"}
    except Exception as e:
        return {"error": f"Compilation error: {str(e)}"}


def run_process(cmd, input_data, timeout):
    try:
        res = subprocess.run(cmd, input=input_data, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             timeout=timeout)
        return {
            "exit_code": res.returncode,
            "stdout": res.stdout,
            "stderr": res.stderr
        }
    except subprocess.TimeoutExpired as ex:
        return {"timeout": True, "stdout": ex.stdout or "", "stderr": "timeout"}
    except Exception as e:
        return {"error": str(e), "traceback": traceback.format_exc()}


def run_python_case(input_data, time_limit):
    cmd = ["python3", str(APP_DIR / "code.py")]
    return run_process(cmd, input_data, timeout=time_limit)


def run_cpp_case(input_data, time_limit):
    cmd = ["/app/code"]
    return run_process(cmd, input_data, timeout=time_limit)


def main():
    problem = load_problem()
    language = detect_language()

    # Компилируем C++ код если нужно
    if language == "cpp":
        compile_result = compile_cpp()
        if "error" in compile_result:
            print(json.dumps({
                "problem_id": problem.get("id"),
                "compilation_error": compile_result["error"],
                "visible_results": [],
                "hidden_results": []
            }))
            sys.exit(0)

    visible = problem.get("visible_tests", [])
    hidden = problem.get("hidden_tests", [])
    time_limit = problem.get("time_limit_seconds", 2)

    results = {
        "problem_id": problem.get("id"),
        "title": problem.get("title", ""),
        "description": problem.get("description", ""),
        "language": language,
        "passed_visible": True,
        "visible_results": [],
        "passed_hidden": True,
        "hidden_results": [],
    }

    # Выбираем функцию запуска в зависимости от языка
    if language == "cpp":
        run_case_func = run_cpp_case
    else:
        run_case_func = run_python_case

    # Прогон видимых тестов
    for t in visible:
        inp = t["input"]
        expected = t["expected"]
        res = run_case_func(inp, time_limit)
        out = res.get("stdout", "")
        passed = (out == expected and res.get("exit_code", 0) == 0)
        results["visible_results"].append({
            "input": inp,
            "expected": expected,
            "output": out,
            "stderr": res.get("stderr", ""),
            "exit_code": res.get("exit_code"),
            "timeout": res.get("timeout", False),
            "passed": passed
        })
        if not passed:
            results["passed_visible"] = False

    # Прогон скрытых тестов
    for t in hidden:
        inp = t["input"]
        expected = t["expected"]
        res = run_case_func(inp, time_limit)
        out = res.get("stdout", "")
        passed = (out == expected and res.get("exit_code", 0) == 0)
        results["hidden_results"].append({
            "input": inp,
            "expected": expected,
            "output": out,
            "stderr": res.get("stderr", ""),
            "exit_code": res.get("exit_code"),
            "timeout": res.get("timeout", False),
            "passed": passed
        })
        if not passed:
            results["passed_hidden"] = False

    print(json.dumps(results))
    sys.exit(0)


if __name__ == "__main__":
    main()
