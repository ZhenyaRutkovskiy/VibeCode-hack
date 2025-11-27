import json

def load_json_from_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            return data
    except FileNotFoundError:
        print(f"Файл {file_path} не найден")
        return None
    except json.JSONDecodeError as e:
        print(f"Ошибка декодирования JSON: {e}")
        return None
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        return None


def get_path(id: int):
    # req to BD...
    task_paths = {
        0: 'task-bank/algo/problem0-sum/',
        1: 'task-bank/algo/problem1-double/',
        2: 'task-bank/algo/problem2-max/'
    }
    path = task_paths.get(id, 'task-bank/algo/problem0-sum/')
    return path


def load_task(id: int):
    path = get_path(id)
    return load_json_from_file(path)
