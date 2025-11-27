document.addEventListener("DOMContentLoaded", () => {
  // Инициализируем первую задачу
  const firstTask = getCurrentTask();
  displayTaskInfo(firstTask);
  updateVisibleTests(firstTask);
  updateEditorCode(firstTask);
  
  setupNextTaskButton();
  
  console.log('Initialized with task:', firstTask.title, 'ID:', firstTask.id);
});

// Массив доступных задач
const availableTasks = [
  {
    id: "0",
    title: "Сумма двух чисел",
    description: "Даны два целых числа A и B. Выведите их сумму.",
    time_limit_seconds: 1,
    memory_limit_mb: 64,
    visible_tests: [
      {input: "1 2", expected: "3"},
      {input: "-5 10", expected: "1"},
      {input: "0 0", expected: "0"},
      {input: "-3 -6", expected: "-9"}
    ],
    default_code: {
      python: "a, b = map(int, input().split())\nprint(a + b)",
      cpp: "#include <iostream>\nusing namespace std;\nint main() {\n    int a, b;\n    cin >> a >> b;\n    cout << a + b << endl;\n    return 0;\n}",
      java: "import java.util.*;\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        int a = sc.nextInt();\n        int b = sc.nextInt();\n        System.out.println(a + b);\n    }\n}"
    }
  },
  {
    id: "1", 
    title: "Удвоить число",
    description: "Реализуйте функцию solution(x), возвращающую x * 2.",
    time_limit_seconds: 1,
    memory_limit_mb: 64,
    visible_tests: [
      {input: "5", expected: "10"},
      {input: "0", expected: "0"},
      {input: "-3", expected: "-6"},
      {input: "100", expected: "200"}
    ],
    default_code: {
      python: "def solution(x):\n    return x * 2\n\n# Тест\nif __name__ == '__main__':\n    print(solution(5))",
      cpp: "int solution(int x) {\n    return x * 2;\n}\n\nint main() {\n    cout << solution(5) << endl;\n    return 0;\n}",
      java: "public class Main {\n    public static int solution(int x) {\n        return x * 2;\n    }\n    \n    public static void main(String[] args) {\n        System.out.println(solution(5));\n    }\n}"
    }
  },
  {
    id: "2",
    title: "Максимум из трех чисел",
    description: "Даны три целых числа A, B и C. Выведите максимальное из них.",
    time_limit_seconds: 1,
    memory_limit_mb: 64,
    visible_tests: [
      {input: "1 2 3", expected: "3"},
      {input: "10 5 8", expected: "10"},
      {input: "-1 -5 -3", expected: "-1"},
      {input: "0 0 0", expected: "0"}
    ],
    default_code: {
      python: "a, b, c = map(int, input().split())\nprint(max(a, b, c))",
      cpp: "#include <iostream>\n#include <algorithm>\nusing namespace std;\nint main() {\n    int a, b, c;\n    cin >> a >> b >> c;\n    cout << max({a, b, c}) << endl;\n    return 0;\n}",
      java: "import java.util.*;\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        int a = sc.nextInt();\n        int b = sc.nextInt();\n        int c = sc.nextInt();\n        System.out.println(Math.max(a, Math.max(b, c)));\n    }\n}"
    }
  }
];

let currentTaskIndex = 0;

function getCurrentTask() {
    return availableTasks[currentTaskIndex];
}

function getCurrentTaskId() {
    return availableTasks[currentTaskIndex].id;
}

// Делаем доступным глобально для других скриптов
window.availableTasks = availableTasks;
window.currentTaskIndex = currentTaskIndex;
window.getCurrentTask = getCurrentTask;
window.getCurrentTaskId = getCurrentTaskId;

function setupNextTaskButton() {
  const nextTaskBtn = document.getElementById('next-task-btn');
  if (nextTaskBtn) {
    nextTaskBtn.addEventListener('click', loadNextTask);
  }
}

function loadNextTask() {
  // Обновляем индекс и глобальную переменную
  window.currentTaskIndex = (window.currentTaskIndex + 1) % window.availableTasks.length;
  currentTaskIndex = window.currentTaskIndex; // Синхронизируем локальную переменную
  
  const task = getCurrentTask();
  
  // Обновляем отображение задачи
  displayTaskInfo(task);
  
  // Обновляем код в редакторе
  updateEditorCode(task);
  
  // Обновляем видимые тесты
  updateVisibleTests(task);
  
  // Очищаем результаты тестов
  clearTestResults();
  
  // Добавляем сообщение в чат
  addTaskChangeMessage(task);
  
  console.log('Switched to task:', task.title, 'ID:', task.id, 'Index:', currentTaskIndex);
}

function updateEditorCode(task) {
  const language = document.getElementById('language-selector')?.value || 'python';
  const defaultCode = task.default_code[language] || task.default_code.python;
  
  if (window.editor && window.editor.setValue) {
    window.editor.setValue(defaultCode);
  } else {
    // Если редактор еще не инициализирован, обновляем textarea
    const textarea = document.getElementById('code-editor');
    if (textarea) {
      textarea.value = defaultCode;
    }
  }
}

function clearTestResults() {
  const testResults = document.getElementById('test-results');
  if (testResults) {
    testResults.innerHTML = '<div class="test-result">Запустите тесты чтобы проверить решение</div>';
  }
  
  const progressBar = document.getElementById('progress');
  const progressText = document.getElementById('progress-text');
  if (progressBar) progressBar.value = 0;
  if (progressText) progressText.textContent = '0%';
  
  const interviewerOutput = document.getElementById('interviewer-output');
  if (interviewerOutput) {
    interviewerOutput.innerHTML = `
      <div style="text-align: center; color: var(--text-light);">
        <i class="fas fa-robot fa-2x mb-1"></i><br>
        Здесь появится обратная связь по вашему решению...
      </div>
    `;
  }
}

function updateVisibleTests(task) {
  const visibleTestsElement = document.getElementById('visible-tests');
  if (!visibleTestsElement || !task.visible_tests) return;
  
  let testsHtml = '';
  task.visible_tests.forEach((test, index) => {
    testsHtml += `Тест ${index + 1}: input: ${test.input} → expected: ${test.expected}\n`;
  });
  
  visibleTestsElement.textContent = testsHtml.trim();
  console.log('Updated visible tests for task:', task.title);
}

function addTaskChangeMessage(task) {
  const chatLog = document.getElementById('chat-log');
  if (!chatLog) return;
  
  const message = document.createElement('div');
  message.className = 'msg bot';
  message.innerHTML = `
    <strong>Интервьюер:</strong> 
    🔄 <strong>Новая задача:</strong> ${task.title}<br>
    <em>${task.description}</em><br>
    <small>Лимиты: ${task.time_limit_seconds} сек, ${task.memory_limit_mb} МБ</small>
  `;
  
  chatLog.appendChild(message);
  chatLog.scrollTop = chatLog.scrollHeight;
}

function loadAndDisplayTask() {
  // Используем текущую задачу из массива availableTasks
  const currentTask = getCurrentTask();
  displayTaskInfo(currentTask);
  updateVisibleTests(currentTask);
  updateEditorCode(currentTask);
}

function displayTaskInfo(task) {
  // Обновляем заголовок задачи
  const taskTitle = document.getElementById('task-title');
  if (taskTitle) {
    taskTitle.textContent = task.title || 'Без названия';
  }

  // Обновляем описание задачи
  const taskDescription = document.getElementById('task-description');
  if (taskDescription) {
    taskDescription.textContent = task.description || 'Нет описания';
  }

  // Обновляем лимиты
  const taskTimeLimit = document.getElementById('task-time-limit');
  if (taskTimeLimit) {
    taskTimeLimit.textContent = task.time_limit_seconds || 1;
  }

  const taskMemoryLimit = document.getElementById('task-memory-limit');
  if (taskMemoryLimit) {
    taskMemoryLimit.textContent = task.memory_limit_mb || 64;
  }

  console.log('Task info displayed:', task);
}

function displayFallbackTask() {
  const taskTitle = document.getElementById('task-title');
  if (taskTitle) {
    taskTitle.textContent = 'Сумма двух чисел';
  }

  const taskDescription = document.getElementById('task-description');
  if (taskDescription) {
    taskDescription.textContent = 'Даны два целых числа A и B. Выведите их сумму.';
  }

  const taskTimeLimit = document.getElementById('task-time-limit');
  if (taskTimeLimit) {
    taskTimeLimit.textContent = '1';
  }

  const taskMemoryLimit = document.getElementById('task-memory-limit');
  if (taskMemoryLimit) {
    taskMemoryLimit.textContent = '64';
  }
}