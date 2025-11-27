document.addEventListener("DOMContentLoaded", () => {
  const sendBtn = document.getElementById("send-chat");
  const chatInput = document.getElementById("chat-input");
  const chatLog = document.getElementById("chat-log");

  // Determine backend base URL (frontend-only change).
  const API_BASE =
    window.API_BASE ||
    window.API_BASE_GLOBAL ||
    location.protocol + "//" + location.hostname + ":5000";
  // Persistent client-side session id for the AI interviewer chat
  let aiSessionId = localStorage.getItem("ai_session_id");
  if (!aiSessionId) {
    aiSessionId =
      "sess-" + Date.now() + "-" + Math.random().toString(36).slice(2, 8);
    localStorage.setItem("ai_session_id", aiSessionId);
  }
  sendBtn.addEventListener("click", sendMessage);

  chatInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Загружаем и отправляем информацию о задаче при инициализации
  loadAndSendTaskInfo();

  function sendMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    const userMessageElement = document.createElement("div");
    userMessageElement.className = "msg user";
    userMessageElement.innerHTML = `<strong>Вы:</strong> ${escapeHtml(text)}`;
    chatLog.appendChild(userMessageElement);

    chatInput.value = "";
    chatLog.scrollTop = chatLog.scrollHeight;

    const loadingElement = document.createElement("div");
    loadingElement.className = "msg bot";
    loadingElement.innerHTML =
      "<strong>Интервьюер:</strong> <em>Печатает...</em>";
    chatLog.appendChild(loadingElement);
    chatLog.scrollTop = chatLog.scrollHeight;
    console.debug("Sending chat message", { session: aiSessionId, text });

    // Собираем полную информацию о состоянии
    const currentState = gatherCurrentState();

    (typeof window !== "undefined" &&
    typeof window.authFetchGlobal === "function"
      ? window.authFetchGlobal("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ 
            message: text, 
            session_id: aiSessionId,
            current_state: currentState
          }),
        })
      : fetch(API_BASE + "/api/chat", {
          method: "POST",
          credentials: "include",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ 
            message: text, 
            session_id: aiSessionId,
            current_state: currentState
          }),
        })
    )
      .then(async (res) => {
        // if response is not ok, throw to catch
        if (!res.ok) {
          const txt = await res.text().catch(() => res.statusText || "");
          throw new Error("HTTP " + res.status + " " + txt);
        }
        return res.json();
      })
      .then((data) => {
        chatLog.removeChild(loadingElement);

        // Suppress trivial echo: if reply equals the user's message, consider it non-answer
        const replyRaw = data && data.reply ? String(data.reply).trim() : "";
        let replyText = replyRaw;
        if (replyRaw === text) {
          replyText = "Интервьюер не дал осмысленного ответа.";
          console.debug("Suppressed echo reply from AI", { text: replyRaw });
        }

        const botMessageElement = document.createElement("div");
        botMessageElement.className = "msg bot";
        botMessageElement.innerHTML = `<strong>Интервьюер:</strong> ${escapeHtml(replyText)}`;
        chatLog.appendChild(botMessageElement);
        chatLog.scrollTop = chatLog.scrollHeight;
      })
      .catch((e) => {
        chatLog.removeChild(loadingElement);
        console.error("Chat request failed", e);

        const errorElement = document.createElement("div");
        errorElement.className = "msg bot";
        errorElement.innerHTML =
          "<strong>Интервьюер:</strong> Ошибка соединения с сервером.";
        chatLog.appendChild(errorElement);
        chatLog.scrollTop = chatLog.scrollHeight;
      });
  }

  function gatherCurrentState() {
    // Получаем результаты тестов
    const testResults = [];
    const testElements = document.querySelectorAll('#test-results .test-result');
    testElements.forEach(el => {
      const isPassed = el.classList.contains('test-passed');
      const text = el.textContent;
      testResults.push({
        passed: isPassed,
        text: text
      });
    });

    // Получаем прогресс
    const progressText = document.getElementById('progress-text')?.textContent || '0%';
    const progressValue = document.getElementById('progress')?.value || 0;

    // Получаем исходный код
    const code = window.editor ? window.editor.getValue() : '';
    const language = document.getElementById('language-selector')?.value || 'python';

    // Получаем обратную связь
    const feedback = document.getElementById('interviewer-output')?.textContent || '';

    // Получаем текущую задачу из глобальных переменных
    const currentTask = window.getCurrentTask ? window.getCurrentTask() : {
        id: '0',
        title: 'Сумма двух чисел',
        description: 'Даны два целых числа A и B. Выведите их сумму.',
        time_limit_seconds: 1,
        memory_limit_mb: 64
    };

    return {
      task_info: {
        id: currentTask.id,
        title: currentTask.title,
        description: currentTask.description,
        time_limit_seconds: currentTask.time_limit_seconds,
        memory_limit_mb: currentTask.memory_limit_mb,
        languages: ['python', 'cpp', 'javascript', 'go']
      },
      test_results: {
        progress: progressText,
        progress_value: progressValue,
        tests: testResults
      },
      code: {
        language: language,
        source: code
      },
      feedback: feedback
    };
  }
});

function loadAndSendTaskInfo() {
  console.log('Loading task info...');
  
  // Получаем элемент чата
  const chatLogElement = document.getElementById('chat-log');
  if (!chatLogElement) {
    console.error('chat-log element not found');
    return;
  }
  
  // Получаем информацию о задаче
  const taskUrl = `${API_BASE}/api/task/0`;
  console.log('Task URL:', taskUrl);
  
  fetch(taskUrl, {
    method: "GET",
    credentials: "include",
    headers: { "Content-Type": "application/json" }
  })
  .then(async (res) => {
    console.log('Response status:', res.status);
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    return res.json();
  })
  .then((task) => {
    console.log('Task data:', task);
    
    // Формируем сообщение с информацией о задаче
    const taskInfo = `
📋 <strong>Задача:</strong> ${escapeHtml(task.title || 'Без названия')}

📝 <strong>Описание:</strong> ${escapeHtml(task.description || 'Нет описания')}

⏱️ <strong>Лимит времени:</strong> ${task.time_limit_seconds || 1} сек
💾 <strong>Лимит памяти:</strong> ${task.memory_limit_mb || 64} МБ
🔧 <strong>Языки:</strong> ${task.languages ? task.languages.join(', ') : 'python'}

Готовы начать решение?
    `.trim();

    console.log('Task info message:', taskInfo);

    // Добавляем сообщение в чат
    const taskMessageElement = document.createElement('div');
    taskMessageElement.className = 'msg bot';
    taskMessageElement.innerHTML = `<strong>Интервьюер:</strong> ${taskInfo}`;
    chatLogElement.appendChild(taskMessageElement);
    chatLogElement.scrollTop = chatLogElement.scrollHeight;
    console.log('Task message added to chat');
  })
  .catch((e) => {
    console.error('Failed to load task info:', e);
    // Если не удалось загрузить задачу, добавляем базовое сообщение
    const fallbackMessage = document.createElement('div');
    fallbackMessage.className = 'msg bot';
    fallbackMessage.innerHTML = '<strong>Интервьюер:</strong> Добро пожаловать! Сегодня вам предстоит решить задачу на программирование. Готовы начать?';
    chatLogElement.appendChild(fallbackMessage);
    chatLogElement.scrollTop = chatLogElement.scrollHeight;
  });
}

function escapeHtml(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
