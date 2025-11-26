const apiBaseURL = window.API_BASE || window.API_BASE_GLOBAL || "http://127.0.0.1:8000";

document.addEventListener('DOMContentLoaded', () => {
    const runBtn = document.getElementById('run-tests');
    const resultsBox = document.getElementById('test-results');
    const progressBar = document.getElementById('progress');
    const progressText = document.getElementById('progress-text');

    runBtn.addEventListener('click', async () => {
        const code = window.editor.getValue();
        const language = document.getElementById('language-selector').value;
        
        runBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Запуск тестов...';
        runBtn.disabled = true;
        
        resultsBox.innerHTML = '<div class="test-result loading"><i class="fas fa-spinner fa-spin"></i> Запуск тестов...</div>';

        try {
            const payload = JSON.stringify({
                    session_id: 'local-session', 
                    task_id: 'task-1', 
                    code: code, 
                    language: language
                });

            const fetchPromise = (typeof window !== 'undefined' && typeof window.authFetchGlobal === 'function') ?
                window.authFetchGlobal('/api/run_code', {
                    method: 'POST',
                    headers: {'Content-Type':'application/json'},
                    body: payload
                }) :
                fetch(`${apiBaseURL}/api/run_code`, {
                    method: 'POST',
                    credentials: 'include',
                    headers: {'Content-Type':'application/json'},
                    body: payload
                });

            const res = await fetchPromise;
            
            if (!res.ok) {
                throw new Error(`HTTP error! status: ${res.status}`);
            }
            
            const data = await res.json();

            resultsBox.innerHTML = '';
            let passed = 0;
            let total = 0;
            
            for(const r of data.results){
                total++;
                const testClass = r.passed ? 'test-passed' : 'test-failed';
                const testIcon = r.passed ? '✅' : '❌';
                const testStatus = r.passed ? 'Пройден' : 'Не пройден';
                
                resultsBox.innerHTML += `
                    <div class="test-result ${testClass}">
                        ${testIcon} <strong>Тест ${r.test_id}:</strong> ${testStatus}
                        ${r.stdout ? `<br><small>Вывод: ${escapeHtml(r.stdout)}</small>` : ''}
                    </div>`;
                
                if(r.passed) passed++;
            }
            
            const percent = total > 0 ? Math.round((passed / total) * 100) : 0;
            
            progressBar.value = percent;
            progressText.textContent = `${percent}%`;
            
            progressBar.style.transition = 'all 0.8s ease-in-out';

            if(data.interviewer_comment) {
                document.getElementById('interviewer-output').innerHTML = `
                    <div style="background: white; padding: 1.5rem; border-radius: var(--radius); border: 1px solid var(--border);">
                        <strong style="color: var(--primary);"><i class="fas fa-robot"></i> AI Интервьюер:</strong><br>
                        <div style="margin-top: 0.75rem; line-height: 1.6;">${escapeHtml(data.interviewer_comment)}</div>
                    </div>
                `;
            }

            if (passed === total && total > 0) {
                resultsBox.innerHTML += `
                    <div class="test-result test-passed" style="text-align: center; font-weight: bold;">
                        🎉 Все тесты пройдены успешно!
                    </div>
                `;
            }

        } catch(e) {
            resultsBox.innerHTML = `
                <div class="test-result test-failed">
                    ❌ <strong>Ошибка:</strong> Не удалось запустить тесты. 
                    <br><small>Проверьте подключение к серверу и синтаксис кода.</small>
                </div>
            `;
            
            progressBar.value = 0;
            progressText.textContent = '0%';
        } finally {
            runBtn.innerHTML = '<i class="fas fa-play-circle"></i> Запустить тесты';
            runBtn.disabled = false;
        }
    });
});

function escapeHtml(s){ 
    if (!s) return '';
    return s.toString()
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}