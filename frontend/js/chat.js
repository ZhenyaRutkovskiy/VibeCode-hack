document.addEventListener('DOMContentLoaded', () => {
    const sendBtn = document.getElementById('send-chat');
    const chatInput = document.getElementById('chat-input');
    const chatLog = document.getElementById('chat-log');

    // Determine backend base URL (frontend-only change).
    const API_BASE = window.API_BASE || window.API_BASE_GLOBAL || (location.protocol + '//' + location.hostname + ':8000');
    // Persistent client-side session id for the AI interviewer chat
    let aiSessionId = localStorage.getItem('ai_session_id');
    if (!aiSessionId) {
        aiSessionId = 'sess-' + Date.now() + '-' + Math.random().toString(36).slice(2,8);
        localStorage.setItem('ai_session_id', aiSessionId);
    }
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
        console.debug('Sending chat message', { session: aiSessionId, text });

        (typeof window !== 'undefined' && typeof window.authFetchGlobal === 'function' ?
            window.authFetchGlobal('/api/chat', {
                method: 'POST',
                headers: {'Content-Type':'application/json'},
                body: JSON.stringify({message: text, session_id: aiSessionId})
            }) :
            fetch(API_BASE + '/api/chat', {
                method: 'POST',
                credentials: 'include',
                headers: {'Content-Type':'application/json'},
                body: JSON.stringify({message: text, session_id: aiSessionId})
            })
        ).then(async res => {
            // if response is not ok, throw to catch
            if (!res.ok) {
                const txt = await res.text().catch(() => res.statusText || '');
                throw new Error('HTTP ' + res.status + ' ' + txt);
            }
            return res.json();
        })
        .then(data => {
            chatLog.removeChild(loadingElement);

            // Suppress trivial echo: if reply equals the user's message, consider it non-answer
            const replyRaw = (data && data.reply) ? String(data.reply).trim() : '';
            let replyText = replyRaw;
            if (replyRaw === text) {
                replyText = 'Интервьюер не дал осмысленного ответа.';
                console.debug('Suppressed echo reply from AI', { text: replyRaw });
            }

            const botMessageElement = document.createElement('div');
            botMessageElement.className = 'msg bot';
            botMessageElement.innerHTML = `<strong>Интервьюер:</strong> ${escapeHtml(replyText)}`;
            chatLog.appendChild(botMessageElement);
            chatLog.scrollTop = chatLog.scrollHeight;
        })
        .catch(e => {
            chatLog.removeChild(loadingElement);
            console.error('Chat request failed', e);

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