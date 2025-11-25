document.addEventListener('DOMContentLoaded', () => {
const sendBtn = document.getElementById('send-chat');
const chatInput = document.getElementById('chat-input');
const chatLog = document.getElementById('chat-log');

sendBtn.addEventListener('click', async () => {
const text = chatInput.value.trim();
if(!text) return;
chatLog.innerHTML += `<div class="msg user"><strong>Вы:</strong> ${escapeHtml(text)}</div>`;
chatInput.value = '';

try{
const res = await fetch('/api/chat', {
method: 'POST',
headers: {'Content-Type':'application/json'},
body: JSON.stringify({message: text, session_id: 'local-session'})
});
const data = await res.json();
chatLog.innerHTML += `<div class="msg bot"><strong>Интервьюер:</strong> ${escapeHtml(data.reply)}</div>`;
chatLog.scrollTop = chatLog.scrollHeight;
}catch(e){
console.error(e);
chatLog.innerHTML += `<div class="msg bot"><strong>Интервьюер:</strong> Ошибка соединения с сервером.</div>`;
}
});
});

function escapeHtml(s){ return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }