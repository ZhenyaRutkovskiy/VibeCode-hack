document.addEventListener('DOMContentLoaded', function() {
    const endInterviewBtn = document.getElementById('end-interview');
    const chatToggle = document.getElementById('chat-toggle');
    const chatContent = document.getElementById('chat-content');
    
    if (endInterviewBtn) {
        endInterviewBtn.addEventListener('click', function() {
            showEndInterviewModal();
        });
    }

    if (chatToggle && chatContent) {
        chatToggle.addEventListener('click', function() {
            chatContent.classList.toggle('collapsed');
            const icon = chatToggle.querySelector('i');
            if (chatContent.classList.contains('collapsed')) {
                icon.className = 'fas fa-chevron-up';
            } else {
                icon.className = 'fas fa-chevron-down';
            }
        });
    }

    function showEndInterviewModal() {
        const modal = document.createElement('div');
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
                            <span id="modal-progress">${document.getElementById('progress-text')?.textContent || '0%'}</span>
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
                            <span>${document.getElementById('language-selector')?.value || 'python'}</span>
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

        document.getElementById('confirm-end').addEventListener('click', function() {
            endInterview();
            document.body.removeChild(modal);
        });

        document.getElementById('cancel-end').addEventListener('click', function() {
            document.body.removeChild(modal);
        });

        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                document.body.removeChild(modal);
            }
        });
    }

    function calculateTestStats() {
        const testResults = document.getElementById('test-results');
        if (!testResults) return '0/0';
        
        const passed = testResults.querySelectorAll('.test-passed').length;
        const total = testResults.querySelectorAll('.test-result').length;
        
        const hasRealTests = total > 0 && !testResults.textContent.includes('Запустите тесты');
        
        return hasRealTests ? `${passed}/${total}` : 'не запущены';
    }

    function endInterview() {
        const originalText = endInterviewBtn.innerHTML;
        endInterviewBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Генерация отчета...';
        endInterviewBtn.disabled = true;

        const interviewData = {
            progress: document.getElementById('progress-text')?.textContent || '0%',
            testStats: calculateTestStats(),
            language: document.getElementById('language-selector')?.value || 'python',
            code: window.editor ? window.editor.getValue() : '',
            feedback: document.getElementById('interviewer-output')?.innerText || '',
            timestamp: new Date().toLocaleString('ru-RU'),
            testResults: document.getElementById('test-results')?.innerHTML || ''
        };

        sessionStorage.setItem('vibejam_interview_data', JSON.stringify(interviewData));

        setTimeout(() => {
            window.location.href = 'report.html';
        }, 1500);
    }

    setTimeout(() => {
        showNotification('Собеседование началось! Удачи! 🚀', 'success');
    }, 1000);
});

function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        background: ${type === 'success' ? 'var(--success)' : 'var(--danger)'};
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
        notification.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}