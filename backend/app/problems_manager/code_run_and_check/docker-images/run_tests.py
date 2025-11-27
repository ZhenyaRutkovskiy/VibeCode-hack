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
    """Компилирует C++ код - оставляем прямо здесь"""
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


def check_output_default(input_data, expected_output, actual_output, problem_config=None):
    """Простой чекер - сравнивает строки"""
    return actual_output.strip() == expected_output.strip()


def check_output_tolerance(input_data, expected_output, actual_output, problem_config=None):
    """Чекер с числовой погрешностью"""
    try:
        actual = float(actual_output.strip())
        expected = float(expected_output.strip())
        tolerance = problem_config.get('tolerance', 1e-6) if problem_config else 1e-6
        return abs(actual - expected) <= tolerance
    except (ValueError, TypeError):
        return False


def load_custom_checker():
    """Загружает кастомный чекер если есть"""
    checker_path = APP_DIR / "checker.py"
    print(f"DEBUG: Проверяю путь к чекеру: {checker_path}", file=sys.stderr)
    print(f"DEBUG: Файл существует: {checker_path.exists()}", file=sys.stderr)

    if checker_path.exists():
        try:
            # Читаем и выводим содержимое файла для отладки
            content = checker_path.read_text()
            print(f"DEBUG: Содержимое checker.py:", file=sys.stderr)
            print(f"DEBUG: {content}", file=sys.stderr)
            print(f"DEBUG: Длина содержимого: {len(content)}", file=sys.stderr)

            # Проверяем есть ли функция check_output в тексте
            if "def check_output" in content:
                print(f"DEBUG: Функция check_output найдена в тексте", file=sys.stderr)
            else:
                print(f"DEBUG: Функция check_output НЕ найдена в тексте", file=sys.stderr)

            import importlib.util
            spec = importlib.util.spec_from_file_location("custom_checker", checker_path)
            custom_module = importlib.util.module_from_spec(spec)

            # Важно: устанавливаем атрибуты для правильного импорта
            custom_module.__package__ = ""

            spec.loader.exec_module(custom_module)

            print(f"DEBUG: Модуль загружен успешно", file=sys.stderr)
            print(f"DEBUG: Атрибуты модуля: {[attr for attr in dir(custom_module) if not attr.startswith('__')]}",
                  file=sys.stderr)

            if hasattr(custom_module, 'check_output'):
                print(f"DEBUG: Функция check_output найдена в модуле", file=sys.stderr)
                return custom_module.check_output
            else:
                print(f"DEBUG: Функция check_output НЕ найдена в модуле", file=sys.stderr)
                return None

        except Exception as e:
            print(f"DEBUG: Ошибка загрузки кастомного чекера: {str(e)}", file=sys.stderr)
            import traceback
            print(f"DEBUG: Traceback: {traceback.format_exc()}", file=sys.stderr)
            return None
    else:
        print(f"DEBUG: Файл checker.py не найден", file=sys.stderr)
    return None


def get_checker_function(checker_type, problem_config):
    """Возвращает функцию-чекер по типу"""
    if checker_type == "default":
        return check_output_default
    elif checker_type == "tolerance":
        return check_output_tolerance
    elif checker_type == "custom":
        custom_checker = load_custom_checker()
        if custom_checker is not None:
            return custom_checker
        else:
            print(f"DEBUG: Кастомный чекер не загружен, использую default", file=sys.stderr)
            return check_output_default
    else:
        return check_output_default

def main():
    problem = load_problem()
    language = detect_language()
    checker_type = problem.get("checker_type")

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

    # Создаем чекер ОДИН РАЗ здесь
    checker_func = get_checker_function(checker_type, problem)

    results = {
        "problem_id": problem.get("id"),
        "title": problem.get("title", ""),
        "description": problem.get("description", ""),
        "language": language,
        "checker_type": checker_type,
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
    for test_case in visible:
        inp = test_case["input"]
        expected = test_case["expected"]

        # Запускаем код пользователя
        res = run_case_func(inp, time_limit)
        out = res.get("stdout", "")

        # Используем созданный чекер
        passed = checker_func(inp, expected, out, problem)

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
    for test_case in hidden:
        inp = test_case["input"]
        expected = test_case["expected"]

        res = run_case_func(inp, time_limit)
        out = res.get("stdout", "")

        passed = checker_func(inp, expected, out, problem)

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
