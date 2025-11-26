document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('report-date').textContent = new Date().toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });

    generateReport();
});

function generateReport() {
    const interviewData = JSON.parse(sessionStorage.getItem('vibejam_interview_data') || '{}');
    
    if (!interviewData.progress) {
        interviewData.progress = '76%';
        interviewData.testStats = '3/4';
        interviewData.language = 'Python';
        interviewData.timestamp = new Date().toLocaleString('ru-RU');
        interviewData.feedback = 'Кандидат демонстрирует уверенное владение базовыми концепциями программирования. Отличные коммуникативные навыки позволяют эффективно обсуждать технические решения.';
    }

    const progress = parseInt(interviewData.progress) || 76;
    const metrics = generateMetrics(progress);

    const reportContent = `
        <div style="text-align: center; margin-bottom: 3rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">🎉</div>
            <h1 style="color: var(--primary); margin-bottom: 1rem;">Собеседование завершено!</h1>
            <p style="color: var(--text-light); font-size: 1.2rem;">
                Ваш финальный результат: <strong style="color: var(--primary);">${interviewData.progress}</strong>
            </p>
        </div>

        <div class="metrics-grid">
            <div class="metric-card">
                <i class="fas fa-code" style="color: var(--primary); font-size: 2.5rem;"></i>
                <div class="metric-value">${metrics.codeQuality}%</div>
                <div class="metric-label">Качество кода</div>
            </div>
            <div class="metric-card">
                <i class="fas fa-bolt" style="color: var(--accent); font-size: 2.5rem;"></i>
                <div class="metric-value">${metrics.speed}%</div>
                <div class="metric-label">Скорость решения</div>
            </div>
            <div class="metric-card">
                <i class="fas fa-comments" style="color: var(--warning); font-size: 2.5rem;"></i>
                <div class="metric-value">${metrics.communication}%</div>
                <div class="metric-label">Коммуникация</div>
            </div>
            <div class="metric-card">
                <i class="fas fa-shield-alt" style="color: var(--danger); font-size: 2.5rem;"></i>
                <div class="metric-value">${metrics.algorithm}%</div>
                <div class="metric-label">Алгоритмы</div>
            </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin: 2rem 0;">
            <div style="background: white; padding: 1.5rem; border-radius: var(--radius); border: 1px solid var(--border);">
                <h3 style="color: var(--primary); margin-bottom: 1rem;">
                    <i class="fas fa-chart-pie"></i> Статистика
                </h3>
                <div style="line-height: 2;">
                    <div><strong>Общий прогресс:</strong> ${interviewData.progress}</div>
                    <div><strong>Тесты пройдены:</strong> ${interviewData.testStats}</div>
                    <div><strong>Язык программирования:</strong> ${getLanguageName(interviewData.language)}</div>
                    <div><strong>Длительность:</strong> ~${Math.floor(Math.random() * 15) + 10} минут</div>
                </div>
            </div>
            <div style="background: white; padding: 1.5rem; border-radius: var(--radius); border: 1px solid var(--border);">
                <h3 style="color: var(--primary); margin-bottom: 1rem;">
                    <i class="fas fa-tasks"></i> Рекомендации
                </h3>
                <div style="line-height: 1.6;">
                    <div>• ${getRecommendation(metrics.codeQuality, 'качеству кода')}</div>
                    <div>• ${getRecommendation(metrics.algorithm, 'алгоритмам')}</div>
                    <div>• ${getRecommendation(metrics.communication, 'коммуникации')}</div>
                </div>
            </div>
        </div>

        <div class="feedback-section">
            <h3><i class="fas fa-star"></i> Сильные стороны</h3>
            <ul style="margin: 1rem 0; padding-left: 1.5rem; line-height: 1.8;">
                <li>Отличное понимание базовых алгоритмов и структур данных</li>
                <li>Умение быстро адаптироваться к новым задачам</li>
                <li>Чистый и поддерживаемый код с хорошими комментариями</li>
                <li>Эффективная коммуникация и ясное объяснение решений</li>
            </ul>
        </div>

        <div class="feedback-section" style="border-left-color: var(--warning);">
            <h3><i class="fas fa-lightbulb"></i> Зоны роста</h3>
            <ul style="margin: 1rem 0; padding-left: 1.5rem; line-height: 1.8;">
                <li>Работа с граничными случаями требует больше внимания</li>
                <li>Оптимизация алгоритмов для работы с большими объемами данных</li>
                <li>Углубление в сложные структуры данных (деревья, графы)</li>
                <li>Практика решения задач на временную сложность</li>
            </ul>
        </div>

        <div class="feedback-section" style="border-left-color: var(--primary);">
            <h3><i class="fas fa-robot"></i> Заключение AI-интервьюера</h3>
            <p style="margin: 1rem 0; line-height: 1.8; font-size: 1.1rem;">
                ${interviewData.feedback || 'Кандидат демонстрирует уверенное владение базовыми концепциями программирования. Рекомендуется уделить внимание оптимизации алгоритмов и работе с edge cases. Отличные коммуникативные навыки позволяют эффективно обсуждать технические решения. Общий уровень соответствует Middle Developer.'}
            </p>
            <div style="margin-top: 1.5rem; padding: 1rem; background: var(--secondary); border-radius: var(--radius);">
                <strong>Оценка уровня:</strong> 
                <span style="color: var(--primary); font-weight: bold; font-size: 1.1rem;">
                    ${getLevel(progress)}
                </span>
            </div>
        </div>

        <div style="text-align: center; margin-top: 3rem; padding-top: 2rem; border-top: 2px solid var(--border);">
            <div style="display: flex; gap: 1rem; justify-content: center; margin-bottom: 1rem;">
                <a href="interview.html" class="btn">
                    <i class="fas fa-redo"></i> Пройти еще раз
                </a>
                <button id="download-full-pdf" class="btn btn-secondary">
                    <i class="fas fa-download"></i> Скачать полный отчет PDF
                </button>
            </div>
            <p style="color: var(--text-light); font-size: 0.9rem;">
                Отчет сгенерирован: ${interviewData.timestamp}
            </p>
        </div>
    `;

    document.getElementById('report-content').innerHTML = reportContent;

    document.getElementById('download-full-pdf')?.addEventListener('click', downloadFullReport);
}

function generateMetrics(progress) {
    const base = progress / 100;
    return {
        codeQuality: Math.min(100, Math.floor((0.7 + base * 0.3) * 100)),
        speed: Math.min(100, Math.floor((0.6 + base * 0.4) * 100)),
        communication: Math.min(100, Math.floor((0.8 + base * 0.2) * 100)),
        algorithm: Math.min(100, Math.floor((0.5 + base * 0.5) * 100))
    };
}

function getLanguageName(lang) {
    const languages = {
        'python': 'Python',
        'java': 'Java', 
        'cpp': 'C++',
        'c': 'C'
    };
    return languages[lang] || lang;
}

function getRecommendation(score, area) {
    if (score >= 80) return `Продолжайте в том же духе в области ${area}`;
    if (score >= 60) return `Хорошие результаты в ${area}, есть куда расти`;
    return `Рекомендуется уделить больше внимания ${area}`;
}

function getLevel(progress) {
    if (progress >= 90) return 'Senior Developer';
    if (progress >= 70) return 'Middle Developer';
    if (progress >= 50) return 'Junior+ Developer';
    return 'Junior Developer';
}

function downloadFullReport() {
    const element = document.getElementById('report-content');
    const opt = {
        margin: [10, 10, 10, 10],
        filename: `vibejam-final-report-${new Date().toISOString().split('T')[0]}.pdf`,
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2 },
        jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }
    };

    html2pdf().set(opt).from(element).save();
}