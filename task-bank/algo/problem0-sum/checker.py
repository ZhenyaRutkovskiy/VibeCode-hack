def check_output(input_data, expected_output, actual_output, problem_config=None):
    """
    Минимальная рабочая версия кастомного чекера
    Просто сравнивает строки как default чекер
    """
    return actual_output.strip() == expected_output.strip()
