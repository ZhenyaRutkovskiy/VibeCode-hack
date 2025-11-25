const apiBaseURL = "http://127.0.0.1:8000";

document.addEventListener('DOMContentLoaded', () => {
const runBtn = document.getElementById('run-tests');
const resultsBox = document.getElementById('test-results');
const visibleTests = document.getElementById('visible-tests');
const progressBar = document.getElementById('progress');

runBtn.addEventListener('click', async () => {
const code = window.editor.getValue();
resultsBox.innerHTML = 'Запрос к серверу...';

try{
const res = await fetch(`${apiBaseURL}/api/run_code`, {
method: 'POST',
headers: {'Content-Type':'application/json'},
body: JSON.stringify({session_id: 'local-session', task_id: 'task-1', code: code, language: 'python'})
});
const data = await res.json();

resultsBox.innerHTML = '';
let passed = 0;
for(const r of data.results){
resultsBox.innerHTML += `<div>Тест ${r.test_id}: ${r.passed ? '✅' : '❌'} (stdout: ${escapeHtml(r.stdout || '')})</div>`;
if(r.passed) passed++;
}
const percent = Math.round((passed/data.results.length)*100);
progressBar.value = percent;

if(data.interviewer_comment) document.getElementById('interviewer-output').innerText = data.interviewer_comment;

}catch(e){
console.error(e);
resultsBox.innerHTML = 'Ошибка при запуске тестов.';
}
});
});

function escapeHtml(s){ return s ? s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;') : ''; }