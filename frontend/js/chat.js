document.addEventListener('DOMContentLoaded', () => {
    const sendBtn = document.getElementById('send-chat');
    const chatInput = document.getElementById('chat-input');
    const chatLog = document.getElementById('chat-log');

    sendBtn.addEventListener('click', sendMessage);

    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    function sendMessage() {
        const text = chatInput.value.trim();
        if(!text) return;

        const userMessageElement = document.createElement('div');
        userMessageElement.className = 'msg user';
        userMessageElement.innerHTML = `<strong>Вы:</strong> ${escapeHtml(text)}`;
        chatLog.appendChild(userMessageElement);
        
        chatInput.value = '';
        chatLog.scrollTop = chatLog.scrollHeight;

        const loadingElement = document.createElement('div');
        loadingElement.className = 'msg bot';
        loadingElement.innerHTML = '<strong>Интервьюер:</strong> <em>Печатает...</em>';
        chatLog.appendChild(loadingElement);
        chatLog.scrollTop = chatLog.scrollHeight;

        fetch('/api/chat', {
            method: 'POST',
            headers: {'Content-Type':'application/json'},
            body: JSON.stringify({message: text, session_id: 'local-session'})
        })
        .then(res => res.json())
        .then(data => {
            chatLog.removeChild(loadingElement);
            
            const botMessageElement = document.createElement('div');
            botMessageElement.className = 'msg bot';
            botMessageElement.innerHTML = `<strong>Интервьюер:</strong> ${escapeHtml(data.reply)}`;
            chatLog.appendChild(botMessageElement);
            chatLog.scrollTop = chatLog.scrollHeight;
        })
        .catch(e => {
            chatLog.removeChild(loadingElement);
            
            const errorElement = document.createElement('div');
            errorElement.className = 'msg bot';
            errorElement.innerHTML = '<strong>Интервьюер:</strong> Ошибка соединения с сервером.';
            chatLog.appendChild(errorElement);
            chatLog.scrollTop = chatLog.scrollHeight;
        });
    }
});

function escapeHtml(s){ 
    return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); 
}