const apiBaseURL =
  window.API_BASE ||
  window.API_BASE_GLOBAL ||
  "http://127.0.0.1:5000";

document.addEventListener("DOMContentLoaded", () => {
  const runBtn = document.getElementById("run-tests");
  const resultsBox = document.getElementById("test-results");
  const progressBar = document.getElementById("progress");
  const progressText = document.getElementById("progress-text");

  runBtn.addEventListener("click", async () => {
    console.log('Run tests button clicked');
    const code = window.editor.getValue();
    const language = document.getElementById("language-selector").value;
    console.log('Code:', code);
    console.log('Language:', language);

    runBtn.innerHTML =
      '<i class="fas fa-spinner fa-spin"></i> Запуск тестов...';
    runBtn.disabled = true;

    resultsBox.innerHTML =
      '<div class="test-result loading"><i class="fas fa-spinner fa-spin"></i> Запуск тестов...</div>';

    try {
      // Собираем полную информацию о состоянии
      const currentState = gatherCurrentStateForRunner(code);
      
      // Получаем текущий ID задачи
      let currentTaskId = '0'; // значение по умолчанию
      try {
        if (typeof getCurrentTaskId === 'function') {
          currentTaskId = getCurrentTaskId();
        } else if (typeof window.getCurrentTaskId === 'function') {
          currentTaskId = window.getCurrentTaskId();
        } else {
          console.warn('getCurrentTaskId function not found, using default ID 0');
        }
      } catch (e) {
        console.error('Error getting current task ID:', e);
      }
      
      console.log('Current task ID:', currentTaskId);
      
      const payload = JSON.stringify({
        session_id: "local-session",
        task_id: currentTaskId,
        code: code,
        language: language,
        current_state: currentState
      });

      console.log('Sending payload:', payload);
      
      const fetchPromise =
        typeof window !== "undefined" &&
        typeof window.authFetchGlobal === "function"
          ? window.authFetchGlobal("/api/run_code", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: payload,
            })
          : fetch(`${apiBaseURL}/api/run_code`, {
              method: "POST",
              credentials: "include",
              headers: { "Content-Type": "application/json" },
              body: payload,
            });

      const res = await fetchPromise;

      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }

      const data = await res.json();
      console.log('Server response:', data);

      resultsBox.innerHTML = "";
      let passed = 0;
      let total = 0;

      // Проверяем наличие ошибки компиляции
      if (data.compilation_error) {
        resultsBox.innerHTML = `
          <div class="test-result test-failed">
            ❌ <strong>Ошибка компиляции:</strong>
            <br><small>${escapeHtml(data.compilation_error)}</small>
          </div>
        `;
        
        progressBar.value = 0;
        progressText.textContent = '0%';
        
        // Очищаем обратную связь от AI (не показываем ошибки компиляции там)
        document.getElementById("interviewer-output").innerHTML = `
          <div style="text-align: center; color: var(--text-light);">
            <i class="fas fa-robot fa-2x mb-1"></i><br>
            Здесь появится обратная связь по вашему решению...
          </div>
        `;
        
        // Добавляем AI ответ в чат (если есть)
        if (data.ai_reply) {
          const chatLog = document.getElementById("chat-log");
          if (chatLog) {
            const aiMessageElement = document.createElement("div");
            aiMessageElement.className = "msg bot";
            aiMessageElement.innerHTML = `<strong>Интервьюер:</strong> ${escapeHtml(data.ai_reply)}`;
            chatLog.appendChild(aiMessageElement);
            chatLog.scrollTop = chatLog.scrollHeight;
          }
        }
        
        return;
      }
      
      // Обрабатываем результаты тестов
      for (const r of data.results) {
        total++;
        const testClass = r.passed ? "test-passed" : "test-failed";
        const testIcon = r.passed ? "✅" : "❌";
        const testStatus = r.passed ? "Пройден" : "Не пройден";
        
        resultsBox.innerHTML += `
                    <div class="test-result ${testClass}">
                        ${testIcon} <strong>Тест ${r.test_id}:</strong> ${testStatus}
                        ${r.stdout ? `<br><small>Вывод: ${escapeHtml(r.stdout)}</small>` : ""}
                    </div>`;
        
        if (r.passed) passed++;
      }
      
      const percent = total > 0 ? Math.round((passed / total) * 100) : 0;
      
      progressBar.value = percent;
      progressText.textContent = `${percent}%`;
      
      progressBar.style.transition = "all 0.8s ease-in-out";

      if (data.interviewer_comment) {
        document.getElementById("interviewer-output").innerHTML = `
                    <div style="background: white; padding: 1.5rem; border-radius: var(--radius); border: 1px solid var(--border);">
                        <strong style="color: var(--primary);"><i class="fas fa-robot"></i> AI Интервьюер:</strong><br>
                        <div style="margin-top: 0.75rem; line-height: 1.6;">${escapeHtml(data.interviewer_comment)}</div>
                    </div>
                `;
      }

      // Добавляем AI ответ в чат
      if (data.ai_reply) {
        const chatLog = document.getElementById("chat-log");
        if (chatLog) {
          const aiMessageElement = document.createElement("div");
          aiMessageElement.className = "msg bot";
          aiMessageElement.innerHTML = `<strong>Интервьюер:</strong> ${escapeHtml(data.ai_reply)}`;
          chatLog.appendChild(aiMessageElement);
          chatLog.scrollTop = chatLog.scrollHeight;
        }
      }

      if (passed === total && total > 0) {
        resultsBox.innerHTML += `
                    <div class="test-result test-passed" style="text-align: center; font-weight: bold;">
                        🎉 Все тесты пройдены успешно!
                    </div>
                `;
      }
    } catch (e) {
      console.error('Test run error:', e);
      resultsBox.innerHTML = `
                <div class="test-result test-failed">
                    ❌ <strong>Ошибка:</strong> Не удалось запустить тесты.
                    <br><small>Проверьте подключение к серверу и синтаксис кода.</small>
                    <br><small>Детали: ${e.message}</small>
                </div>
            `;

      progressBar.value = 0;
      progressText.textContent = "0%";
    } finally {
      runBtn.innerHTML = '<i class="fas fa-play-circle"></i> Запустить тесты';
      runBtn.disabled = false;
    }
  });
});

function getCurrentTaskId() {
  // Получаем текущий ID задачи напрямую из глобальных переменных
  console.log('getCurrentTaskId called');
  console.log('window.currentTaskIndex:', window.currentTaskIndex);
  console.log('window.availableTasks:', window.availableTasks);
  
  if (window.currentTaskIndex !== undefined && window.availableTasks && window.availableTasks[window.currentTaskIndex]) {
    const taskId = window.availableTasks[window.currentTaskIndex].id;
    console.log('Returning task ID:', taskId);
    return taskId;
  }
  console.log('Returning fallback task ID: 0');
  return '0'; // fallback
}

function gatherCurrentStateForRunner(currentCode) {
    // Получаем текущий язык программирования
    const currentLanguage = document.getElementById('language-selector')?.value || 'python';
    
    // Получаем текущую задачу напрямую из глобальных переменных
    let currentTask = {
        id: '0',
        title: 'Сумма двух чисел',
        description: 'Даны два целых числа A и B. Выведите их сумму.',
        time_limit_seconds: 1,
        memory_limit_mb: 64
    };
    
    if (window.currentTaskIndex !== undefined && window.availableTasks && window.availableTasks[window.currentTaskIndex]) {
        currentTask = window.availableTasks[window.currentTaskIndex];
    }
    
    // Получаем результаты тестов (до запуска)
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

    // Получаем обратную связь
    const feedback = document.getElementById('interviewer-output')?.textContent || '';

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
        language: currentLanguage,
        source: currentCode
      },
      feedback: feedback
    };
}

function escapeHtml(s) {
  if (!s) return "";
  return s
    .toString()
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}