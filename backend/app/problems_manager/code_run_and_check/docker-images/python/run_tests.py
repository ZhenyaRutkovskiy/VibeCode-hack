#!/usr/bin/env python3
import json
import subprocess
import sys
import os
from pathlib import Path
import traceback

# В контейнер ожидается:
# /app/code.py      <- код кандидата
# /app/problem.json <- конфиг с тестами

APP_DIR = Path("/app")

def load_problem():
    p = APP_DIR / "problem.json"
    if not p.exists():
        print(json.dumps({"error": "problem.json not found"}))
        sys.exit(1)
    return json.loads(p.read_text())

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
    # Запуск интерпретатора для code.py
    cmd = ["python3", str(APP_DIR / "code.py")]
    return run_process(cmd, input_data, timeout=time_limit)

def main():
    problem = load_problem()
    visible = problem.get("visible_tests", [])
    hidden = problem.get("hidden_tests", [])
    time_limit = problem.get("time_limit_seconds", 2)

    results = {
        "problem_id": problem.get("id"),
        "passed_visible": True,
        "visible_results": [],
        "passed_hidden": True,
        "hidden_results": [],
    }

    # Прогон видимых тестов
    for t in visible:
        inp = t["input"]
        expected = t["expected"]
        res = run_python_case(inp, time_limit)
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
        res = run_python_case(inp, time_limit)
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
