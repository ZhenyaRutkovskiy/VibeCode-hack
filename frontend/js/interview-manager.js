document.addEventListener("DOMContentLoaded", function () {
  const endInterviewBtn = document.getElementById("end-interview");
  const chatToggle = document.getElementById("chat-toggle");
  const chatContent = document.getElementById("chat-content");
  const themeToggle = document.getElementById("theme-toggle");

  // Проверяем, не провалено ли уже интервью
  if (localStorage.getItem("vibejam_interview_failed") === "true") {
    window.isDisqualified = true;
    showDisqualifiedPage();
    return;
  }

// Отслеживание выхода курсора за пределы страницы
  let isMouseOut = false;
  let mouseOutTimer = null;
  window.isDisqualified = false;
  let mouseOutStartTime = null;
  let pageVisibleStartTime = Date.now();
  
  // Получаем настройки интервью или используем значения по умолчанию
  let interviewSettings = {
    difficulty: 'medium',
    duration: 30 * 60 * 1000, // 30 минут по умолчанию
    startTime: Date.now()
  };
  
  // Пытаемся загрузить сохраненные настройки
  try {
    const saved = sessionStorage.getItem('vibejam_interview_settings');
    if (saved) {
      interviewSettings = JSON.parse(saved);
    }
  } catch (e) {
    console.log('Настройки не найдены, используем значения по умолчанию');
  }
  
  window.interviewTimer = null;
  let interviewStartTime = interviewSettings.startTime;

  document.addEventListener("mouseout", function (e) {
    // Проверяем что курсор покинул документ полностью и интервью не провалено
    if (e.relatedTarget === null && !window.isDisqualified) {
      if (!isMouseOut) {
        isMouseOut = true;
        mouseOutStartTime = Date.now();
        showNotification("⚠️ ВЕРНИТЕ КУРСОР НА СТРАНИЦУ! 2 секунды до дисквалификации!", "danger");
        mouseOutTimer = setTimeout(() => {
          disqualifyInterviewer();
        }, 2000);
      }
    }
  });

  document.addEventListener("mouseover", function () {
    if (isMouseOut && !window.isDisqualified) {
      isMouseOut = false;
      if (mouseOutTimer) {
        clearTimeout(mouseOutTimer);
        mouseOutTimer = null;
        
        // Проверяем сколько времени курсор был вне страницы
        const timeOutside = Date.now() - mouseOutStartTime;
        if (timeOutside >= 2000) {
          // Если прошло 2 секунды или больше, все равно дисквалифицируем
          disqualifyInterviewer();
        } else {
          showNotification("✅ Фух, успели! Продолжайте собеседование", "success");
        }
      }
      mouseOutStartTime = null;
    }
  });

  // Защита от Alt+Tab и переключения окон
  document.addEventListener("visibilitychange", function () {
    if (document.hidden && !window.isDisqualified) {
      // Страница скрыта (Alt+Tab, переключение вкладки и т.д.)
      showNotification("🚨 ОБНАРУЖЕНО ПЕРЕКЛЮЧЕНИЕ ОКНА! ДИСКВАЛИФИКАЦИЯ!", "danger");
      setTimeout(() => {
        window.disqualifyInterviewer();
      }, 1000);
    }
  });

  // Дополнительная защита - отслеживание фокуса окна
  window.addEventListener("blur", function () {
    if (!window.isDisqualified) {
      showNotification("🚨 ОКНО ПОТЕРЯЛО ФОКУС! ДИСКВАЛИФИКАЦИЯ!", "danger");
      setTimeout(() => {
        window.disqualifyInterviewer();
      }, 1000);
    }
  });

  // Защита от Ctrl+Alt+Delete и других системных комбинаций
  document.addEventListener("keydown", function (e) {
    if (!window.isDisqualified) {
      // Alt + Tab
      if (e.altKey && e.key === 'Tab') {
        e.preventDefault();
        window.disqualifyInterviewer();
        return;
      }
      
      // Alt + F4
      if (e.altKey && e.key === 'F4') {
        e.preventDefault();
        window.disqualifyInterviewer();
        return;
      }
      
      // Ctrl + Alt + Delete
      if (e.ctrlKey && e.altKey && e.key === 'Delete') {
        e.preventDefault();
        window.disqualifyInterviewer();
        return;
      }
      
      // F11 (полноэкранный режим)
      if (e.key === 'F11') {
        e.preventDefault();
        showNotification("⚠️ Полноэкранный режим запрещен!", "danger");
        return;
      }
      
      // Esc (попытка выхода)
      if (e.key === 'Escape') {
        e.preventDefault();
        showNotification("⚠️ Попытка выхода заблокирована!", "danger");
        return;
      }
      
      // Блокировка Backspace и других кнопок навигации
      if (e.key === 'Backspace') {
        // Разрешаем Backspace только в полях ввода
        const activeElement = document.activeElement;
        if (activeElement.tagName !== 'INPUT' && activeElement.tagName !== 'TEXTAREA') {
          e.preventDefault();
          showNotification("⚠️ Навигация заблокирована!", "danger");
          return;
        }
      }
    }
  });

  // Блокировка контекстного меню
  document.addEventListener("contextmenu", function(e) {
    e.preventDefault();
    showNotification("⚠️ Контекстное меню заблокировано!", "danger");
    return false;
  });

  // Блокировка выделения текста (чтобы не копировать)
  document.addEventListener("selectstart", function(e) {
    // Разрешаем выделение только в редакторе кода и полях ввода
    const activeElement = document.activeElement;
    if (activeElement.tagName !== 'INPUT' && activeElement.tagName !== 'TEXTAREA' && !activeElement.classList.contains('CodeMirror')) {
      e.preventDefault();
      return false;
    }
  });

  document.addEventListener("mouseover", function () {
    if (isMouseOut && !isDisqualified) {
      isMouseOut = false;
      if (mouseOutTimer) {
        clearTimeout(mouseOutTimer);
        mouseOutTimer = null;
        
        // Проверяем сколько времени курсор был вне страницы
        const timeOutside = Date.now() - mouseOutStartTime;
        if (timeOutside >= 2000) {
          // Если прошло 2 секунды или больше, все равно дисквалифицируем
          disqualifyInterviewer();
        } else {
          showNotification("✅ Фух, успели! Продолжайте собеседование", "success");
        }
      }
      mouseOutStartTime = null;
    }
  });

  if (endInterviewBtn) {
    endInterviewBtn.addEventListener("click", function () {
      showEndInterviewModal();
    });
  }

  if (chatToggle && chatContent) {
    chatToggle.addEventListener("click", function () {
      chatContent.classList.toggle("collapsed");
      const icon = chatToggle.querySelector("i");
      if (chatContent.classList.contains("collapsed")) {
        icon.className = "fas fa-chevron-up";
      } else {
        icon.className = "fas fa-chevron-down";
      }
    });
  }

  // Theme toggle functionality is now handled in api.js automatically

  function showEndInterviewModal() {
    const modal = document.createElement("div");
    modal.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.6);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 10000;
            backdrop-filter: blur(5px);
        `;

    modal.innerHTML = `
            <div style="
                background: white;
                padding: 2.5rem;
                border-radius: var(--radius);
                box-shadow: var(--shadow);
                max-width: 500px;
                width: 90%;
                text-align: center;
                border: 2px solid var(--border);
            ">
                <div style="font-size: 3rem; margin-bottom: 1rem;">
                    🎯
                </div>
                <h2 style="color: var(--primary); margin-bottom: 1rem;">
                    Завершить собеседование?
                </h2>
                <p style="color: var(--text-light); line-height: 1.6; margin-bottom: 2rem;">
                    Вы уверены, что хотите завершить собеседование?<br>
                    Будет сгенерирован финальный отчет с анализом ваших результатов.
                </p>

                <div style="
                    background: var(--secondary);
                    padding: 1.5rem;
                    border-radius: var(--radius);
                    margin-bottom: 2rem;
                    text-align: left;
                ">
                    <h4 style="color: var(--primary); margin-bottom: 0.75rem;">
                        <i class="fas fa-chart-bar"></i> Статистика сессии:
                    </h4>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; font-size: 0.9rem;">
                        <div>
                            <strong>Прогресс:</strong>
                            <span id="modal-progress">${document.getElementById("progress-text")?.textContent || "0%"}</span>
                        </div>
                        <div>
                            <strong>Тесты:</strong>
                            <span id="modal-tests">${calculateTestStats()}</span>
                        </div>
                        <div>
                            <strong>Время:</strong>
                            <span>~${Math.floor(Math.random() * 15) + 10} мин</span>
                        </div>
                        <div>
                            <strong>Язык:</strong>
                            <span>${document.getElementById("language-selector")?.value || "python"}</span>
                        </div>
                    </div>
                </div>

                <div style="display: flex; gap: 1rem; justify-content: center;">
                    <button id="confirm-end" class="btn" style="background: linear-gradient(135deg, #FF6B9D, #FF8E53);">
                        <i class="fas fa-flag-checkered"></i> Да, завершить
                    </button>
                    <button id="cancel-end" class="btn btn-secondary">
                        <i class="fas fa-arrow-left"></i> Вернуться
                    </button>
                </div>
            </div>
        `;

    document.body.appendChild(modal);

    document
      .getElementById("confirm-end")
      .addEventListener("click", function () {
        endInterview();
        document.body.removeChild(modal);
      });

    document
      .getElementById("cancel-end")
      .addEventListener("click", function () {
        document.body.removeChild(modal);
      });

    modal.addEventListener("click", function (e) {
      if (e.target === modal) {
        document.body.removeChild(modal);
      }
    });
  }

  function calculateTestStats() {
    const testResults = document.getElementById("test-results");
    if (!testResults) return "0/0";

    const passed = testResults.querySelectorAll(".test-passed").length;
    const total = testResults.querySelectorAll(".test-result").length;

    const hasRealTests =
      total > 0 && !testResults.textContent.includes("Запустите тесты");

    return hasRealTests ? `${passed}/${total}` : "не запущены";
  }

  function endInterview() {
    // Останавливаем таймер
    if (window.interviewTimer) {
      clearTimeout(window.interviewTimer);
    }
    
    const originalText = endInterviewBtn.innerHTML;
    endInterviewBtn.innerHTML =
      '<i class="fas fa-spinner fa-spin"></i> Генерация отчета...';
    endInterviewBtn.disabled = true;

    const interviewData = {
      progress: document.getElementById("progress-text")?.textContent || "0%",
      testStats: calculateTestStats(),
      language: document.getElementById("language-selector")?.value || "python",
      code: window.editor ? window.editor.getValue() : "",
      feedback: document.getElementById("interviewer-output")?.innerText || "",
      timestamp: new Date().toLocaleString("ru-RU"),
      testResults: document.getElementById("test-results")?.innerHTML || "",
      completedManually: true,
      timeSpent: Math.floor((Date.now() - interviewStartTime) / 1000 / 60) // минуты
    };

    sessionStorage.setItem(
      "vibejam_interview_data",
      JSON.stringify(interviewData),
    );

    setTimeout(() => {
      window.location.href = "report.html";
    }, 1500);
  }

  // Запускаем таймер интервью
  function startInterviewTimer() {
    const remainingTime = interviewSettings.duration - (Date.now() - interviewStartTime);
    
    if (remainingTime <= 0) {
      // Время уже истекло
      completeInterviewByTimeout();
      return;
    }
    
    window.interviewTimer = setTimeout(() => {
      if (!window.isDisqualified) {
        showNotification("⏰ Время интервью истекло! Переход к отчету...", "danger");
        setTimeout(() => {
          completeInterviewByTimeout();
        }, 2000);
      }
    }, remainingTime);
  }
  
  function completeInterviewByTimeout() {
    // Сохраняем данные интервью как при нормальном завершении
    const interviewData = {
      progress: document.getElementById("progress-text")?.textContent || "0%",
      testStats: calculateTestStats(),
      language: document.getElementById("language-selector")?.value || "python",
      code: window.editor ? window.editor.getValue() : "",
      feedback: document.getElementById("interviewer-output")?.innerText || "",
      timestamp: new Date().toLocaleString("ru-RU"),
      testResults: document.getElementById("test-results")?.innerHTML || "",
      completedByTimeout: true,
      timeSpent: Math.floor((Date.now() - interviewStartTime) / 1000 / 60) // минуты
    };

    sessionStorage.setItem(
      "vibejam_interview_data",
      JSON.stringify(interviewData),
    );

    window.location.href = "report.html";
  }
  
  // Функция обновления отображения таймера
  function updateTimerDisplay() {
    if (window.isDisqualified) return;
    
    const elapsed = Date.now() - interviewStartTime;
    const remaining = Math.max(0, interviewSettings.duration - elapsed);
    const minutes = Math.floor(remaining / 60000);
    const seconds = Math.floor((remaining % 60000) / 1000);
    
    // Обновляем индикатор времени в шапке
    const statusIndicator = document.querySelector(".status-indicator");
    if (statusIndicator) {
      const timeColor = remaining < 300000 ? "var(--danger)" : remaining < 600000 ? "var(--warning)" : "var(--success)";
      const difficultyText = interviewSettings.difficulty === 'easy' ? 'Junior' : 
                            interviewSettings.difficulty === 'hard' ? 'Senior' : 'Middle';
      statusIndicator.innerHTML = `<i class="fas fa-clock"></i> ${difficultyText} - ${minutes}:${seconds.toString().padStart(2, '0')}`;
      statusIndicator.style.background = timeColor;
    }
  }
  
  // Запускаем таймер и обновление дисплея
  startInterviewTimer();
  setInterval(updateTimerDisplay, 1000);

  setTimeout(() => {
    if (!window.isDisqualified) {
      const difficultyText = interviewSettings.difficulty === 'easy' ? 'Junior' : 
                            interviewSettings.difficulty === 'hard' ? 'Senior' : 'Middle';
      const durationMinutes = Math.floor(interviewSettings.duration / 60000);
      showNotification(`Собеседование началось! Удачи! 🚀`, "success");
      showNotification(`⏰ Уровень: ${difficultyText}, Время: ${durationMinutes} минут`, "info");
    }
  }, 1000);
});

window.disqualifyInterviewer = function() {
  // Проверяем, не было ли уже дисквалификации
  if (window.isDisqualified) return;
  
  // Устанавливаем флаг дисквалификации
  window.isDisqualified = true;
  
  // Останавливаем таймер
  if (window.interviewTimer) {
    clearTimeout(window.interviewTimer);
  }
  
  // Сохраняем состояние провала
  localStorage.setItem("vibejam_interview_failed", "true");
  
  // Показываем окно позора
  showDisqualifiedPage();
}

window.showDisqualifiedPage = function() {
  // Блокируем всю страницу КРОМЕ модального окна
  document.body.style.pointerEvents = "none";
  document.body.style.overflow = "hidden";

  // Создаем модальное окно позора
  const modal = document.createElement("div");
  modal.style.cssText = `
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 99999;
    backdrop-filter: blur(5px);
  `;

  modal.innerHTML = `
    <div style="
      background: white;
      padding: 3rem;
      border-radius: 20px;
      box-shadow: 0 20px 60px rgba(0,0,0,0.3);
      max-width: 600px;
      width: 90%;
      text-align: center;
      border: 2px solid var(--primary);
      pointer-events: auto;
    ">
      <div style="font-size: 4rem; margin-bottom: 1rem;">
        😔
      </div>
      <h1 style="color: var(--primary); margin-bottom: 1rem; font-size: 2rem;">
        Собеседование прервано
      </h1>
      <p style="color: #333; line-height: 1.6; margin-bottom: 2rem; font-size: 1.1rem;">
        Курсор покинул пределы страницы<br>
        <strong>Собеседование не может быть продолжено</strong><br>
        <span style="color: var(--primary); font-weight: bold;">Пожалуйста, начните заново</span>
      </p>

      <div style="
        background: var(--secondary);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        border: 1px solid var(--border);
      ">
        <h3 style="color: var(--primary); margin-bottom: 1rem;">
          📋 Что произошло:
        </h3>
        <p style="color: #666; font-weight: bold; font-size: 1rem;">
          Обнаружен выход курсора за пределы страницы
        </p>
        <p style="color: #888; margin-top: 0.5rem; font-size: 0.9rem;">
          Для обеспечения честности интервью требуется постоянное внимание к задаче
        </p>
      </div>

      <div style="margin-bottom: 2rem;">
        <div style="
          display: inline-block;
          background: var(--primary);
          color: white;
          padding: 0.8rem 1.5rem;
          border-radius: 25px;
          font-weight: 600;
          font-size: 1.1rem;
        ">
          🔄 Попробуйте еще раз
        </div>
      </div>

      <button id="shame-home-btn" style="
        background: var(--primary);
        color: white;
        border: none;
        padding: 1rem 2rem;
        border-radius: 10px;
        font-size: 1rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        pointer-events: auto !important;
      " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
        🏠 Вернуться на главную
      </button>
    </div>
  `;

  document.body.appendChild(modal);

// Добавляем обработчик для кнопки
  const homeBtn = document.getElementById("shame-home-btn");
  if (homeBtn) {
    homeBtn.addEventListener("click", function() {
      // НЕ сбрасываем состояние провала - оно должно остаться!
      // Только очищаем прогресс сессии
      sessionStorage.removeItem("vibejam_interview_data");
      localStorage.removeItem("vibejam_interview_progress");
      
      // Проверяем что состояние провала сохранено
      console.log("Переход на главную с провалом, состояние:", localStorage.getItem("vibejam_interview_failed"));
      
      window.location.href = "index.html";
    });
  }

  // Проигрываем звук позора (если возможно)
  try {
    const audio = new Audio(
      "data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIG2m98OScTgwOUarm7blmFgU7k9n1unEiBC13yO/eizEIHWq+8+OWT",
    );
    audio.volume = 0.5;
    audio.play().catch(() => {});
  } catch (e) {}
}

function showNotification(message, type) {
  const notification = document.createElement("div");
  notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        background: ${type === "success" ? "var(--success)" : "var(--danger)"};
        color: white;
        border-radius: 12px;
        box-shadow: var(--shadow);
        z-index: 10000;
        animation: slideIn 0.3s ease;
        font-weight: 600;
        max-width: 300px;
    `;
  notification.textContent = message;

  document.body.appendChild(notification);

  setTimeout(() => {
    notification.style.animation = "slideIn 0.3s ease reverse";
    setTimeout(() => {
      if (notification.parentNode) {
        notification.parentNode.removeChild(notification);
      }
    }, 300);
  }, 3000);
}
