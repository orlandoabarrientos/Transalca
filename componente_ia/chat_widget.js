(function () {
    'use strict';

    const ASSISTANT_API_URL = window.TRANSALCA_ASSISTANT_API_URL || resolveAssistantApiUrl();
    const BOT_NAME = 'Asistente Transalca';
    const MAX_MESSAGE_LENGTH = Number(window.TRANSALCA_ASSISTANT_MAX_MESSAGE_LENGTH || 1000);
    const REQUEST_TIMEOUT_MS = Number(window.TRANSALCA_ASSISTANT_TIMEOUT_MS || 12000);
    const SHOW_SUGGESTIONS = window.TRANSALCA_ASSISTANT_SHOW_SUGGESTIONS !== false
        && String(window.TRANSALCA_ASSISTANT_SHOW_SUGGESTIONS ?? 'true').toLowerCase() !== 'false';
    const STORAGE_SESSION_KEY = 'transalca_chat_session_id';
    const STORAGE_MESSAGES_KEY = 'transalca_chat_messages';
    const WELCOME_MSG = 'Hola. Soy el asistente de Transalca C.A. Puedo ayudarte con productos, servicios, mantenimiento, compras y pedidos.';
    const SUGGESTIONS = [
        'Que cauchos son buenos para todo terreno?',
        'Consultar productos',
        'Cambio de aceite',
        'Precios y promociones',
        'Estado de mi pedido'
    ];

    let sessionId = null;
    let isOpen = false;
    let isSending = false;
    let messages = [];
    let requestSeq = 0;

    function resolveAssistantApiUrl() {
        const devPorts = ['3000', '4173', '5173', '5500', '5501'];
        const isDetachedFrontend = window.location.protocol === 'file:' || devPorts.includes(window.location.port);
        if (isDetachedFrontend) {
            return 'http://127.0.0.1:5000/api/asistente/mensaje';
        }
        return '/api/asistente/mensaje';
    }

    function loadStoredState() {
        try {
            sessionId = window.localStorage.getItem(STORAGE_SESSION_KEY) || null;
            const storedMessages = JSON.parse(window.localStorage.getItem(STORAGE_MESSAGES_KEY) || '[]');
            messages = Array.isArray(storedMessages)
                ? storedMessages.slice(-30).map((msg) => ({
                    type: msg.type === 'user' ? 'user' : 'bot',
                    text: String(msg.text || '').slice(0, 1000),
                    sources: Array.isArray(msg.sources) ? msg.sources.slice(0, 4) : [],
                    time: msg.time ? new Date(msg.time) : new Date()
                }))
                : [];
        } catch (error) {
            sessionId = null;
            messages = [];
        }
    }

    function saveStoredState() {
        try {
            if (sessionId) window.localStorage.setItem(STORAGE_SESSION_KEY, sessionId);
            window.localStorage.setItem(STORAGE_MESSAGES_KEY, JSON.stringify(messages.slice(-30)));
        } catch (error) { }
    }

    function generateSessionId() {
        const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
        let id = '';
        if (window.crypto && window.crypto.getRandomValues) {
            const arr = new Uint32Array(20);
            window.crypto.getRandomValues(arr);
            for (let i = 0; i < 20; i += 1) {
                id += chars.charAt(arr[i] % chars.length);
            }
            return id;
        }
        for (let i = 0; i < 20; i += 1) {
            id += chars.charAt(Math.floor(Math.random() * chars.length));
        }
        return id;
    }

    function node(tag, className, textValue) {
        const value = document.createElement(tag);
        if (className) value.className = className;
        if (textValue !== undefined) value.textContent = textValue;
        return value;
    }

    function renderToggleButton(button, opened) {
        button.replaceChildren();
        const icon = node('i', opened ? 'bi bi-x-lg' : 'bi bi-chat-dots-fill');
        button.appendChild(icon);
        if (!opened) button.appendChild(node('span', 'badge-dot'));
    }

    function buildPanel() {
        const panel = node('div', 'chat-panel');
        panel.id = 'chatPanel';
        panel.onclick = function (event) { event.stopPropagation(); };

        const header = node('div', 'chat-header');
        const info = node('div', 'chat-header-info');
        info.append(node('div', 'chat-header-title', BOT_NAME), node('div', 'chat-header-sub', 'Asesor de cauchos y servicios'));
        const actions = node('div', 'chat-header-actions');
        const clear = node('button', '', 'Cerrar sesión');
        clear.type = 'button';
        clear.addEventListener('click', clearSession);
        const close = node('button', 'chat-close-btn', '×');
        close.type = 'button';
        close.setAttribute('aria-label', 'Cerrar chat');
        close.addEventListener('click', closeChat);
        actions.append(clear, close);
        header.append(info, actions);

        const chips = node('div', 'chat-chips');
        chips.id = 'chatChips';
        const messageList = node('div', 'chat-messages');
        messageList.id = 'chatMessages';
        const inputArea = node('div', 'chat-input-area');
        const input = node('input', 'chat-input');
        input.id = 'chatInput';
        input.type = 'text';
        input.placeholder = 'Escribe tu pregunta…';
        input.autocomplete = 'off';
        input.maxLength = MAX_MESSAGE_LENGTH;
        const send = node('button', 'chat-send-btn');
        send.id = 'chatSendBtn';
        send.type = 'button';
        send.setAttribute('aria-label', 'Enviar mensaje');
        send.appendChild(node('i', 'bi bi-send-fill'));
        send.addEventListener('click', () => sendMessage(input.value));
        inputArea.append(input, send);
        panel.append(header, chips, messageList, inputArea);
        return panel;
    }

    function injectWidget() {
        if (document.getElementById('chatToggleBtn')) return;
        loadStoredState();

        const btn = document.createElement('button');
        btn.id = 'chatToggleBtn';
        btn.className = 'chat-toggle-btn';
        btn.type = 'button';
        btn.setAttribute('aria-label', 'Abrir asistente Transalca');
        renderToggleButton(btn, false);
        btn.onclick = function (e) { e.stopPropagation(); toggleChat(); };
        document.body.appendChild(btn);

        const panel = buildPanel();
        document.body.appendChild(panel);

        const input = document.getElementById('chatInput');
        input.addEventListener('keydown', function (e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                window.TransalcaChat.send();
            }
        });

        input.addEventListener('input', function () {
            if (input.value.length > MAX_MESSAGE_LENGTH) {
                input.value = input.value.slice(0, MAX_MESSAGE_LENGTH);
            }
        });

        document.addEventListener('click', function (e) {
            if (!isOpen) return;
            const currentPanel = document.getElementById('chatPanel');
            const currentBtn = document.getElementById('chatToggleBtn');
            if (currentPanel && currentBtn && !currentPanel.contains(e.target) && !currentBtn.contains(e.target)) {
                closeChat();
            }
        });

        renderChips();
        renderAllMessages();
    }

    function renderAllMessages() {
        const container = document.getElementById('chatMessages');
        if (!container) return;
        container.replaceChildren();
        messages.forEach((msg) => renderMessage(msg));
        scrollToBottom();
    }

    function renderChips() {
        const container = document.getElementById('chatChips');
        if (!container) return;
        container.replaceChildren();
        if (!SHOW_SUGGESTIONS) {
            container.style.display = 'none';
            return;
        }
        container.style.display = '';
        SUGGESTIONS.forEach((text) => {
            const chip = document.createElement('span');
            chip.className = 'chat-chip';
            chip.textContent = text;
            chip.onclick = () => sendMessage(text);
            container.appendChild(chip);
        });
    }

    function toggleChat() {
        if (isOpen) {
            closeChat();
        } else {
            openChat();
        }
    }

    function openChat() {
        if (!sessionId) {
            sessionId = generateSessionId();
            saveStoredState();
        }
        if (!messages.length) {
            messages = [];
            addBotMessage(WELCOME_MSG);
        }
        isOpen = true;
        document.getElementById('chatPanel')?.classList.add('open');
        const btn = document.getElementById('chatToggleBtn');
        if (btn) {
            btn.classList.add('active');
            btn.setAttribute('aria-label', 'Cerrar asistente Transalca');
            renderToggleButton(btn, true);
        }
        setTimeout(() => {
            document.getElementById('chatInput')?.focus();
        }, 300);
    }

    function closeChat() {
        isOpen = false;
        document.getElementById('chatPanel')?.classList.remove('open');
        const btn = document.getElementById('chatToggleBtn');
        if (btn) {
            btn.classList.remove('active');
            btn.setAttribute('aria-label', 'Abrir asistente Transalca');
            renderToggleButton(btn, false);
        }
    }

    function sendMessage(text) {
        if (isSending) return;
        if (!text || !text.trim()) return;

        const msg = text.trim();
        if (msg.length > MAX_MESSAGE_LENGTH) {
            addBotMessage('La pregunta no puede superar 255 caracteres.');
            return;
        }

        addUserMessage(msg);
        const input = document.getElementById('chatInput');
        if (input) input.value = '';
        setSending(true);
        showTyping();
        sendToAssistant(msg);
    }

    function setSending(value) {
        isSending = value;
        const btn = document.getElementById('chatSendBtn');
        const input = document.getElementById('chatInput');
        if (btn) btn.disabled = value;
        if (input) input.disabled = value;
    }

    function addUserMessage(text) {
        const msg = { type: 'user', text, time: new Date() };
        messages.push(msg);
        renderMessage(msg);
        saveStoredState();
        scrollToBottom();
    }

    function addBotMessage(text, sources) {
        const msg = { type: 'bot', text, sources: Array.isArray(sources) ? sources.slice(0, 4) : [], time: new Date() };
        messages.push(msg);
        renderMessage(msg);
        saveStoredState();
        scrollToBottom();
    }

    function appendInline(target, value) {
        String(value).split(/(\*\*[^*]+\*\*)/).forEach((part) => {
            if (!part) return;
            if (part.length > 4 && part.startsWith('**') && part.endsWith('**')) {
                target.appendChild(node('strong', '', part.slice(2, -2)));
            } else {
                target.appendChild(document.createTextNode(part));
            }
        });
    }

    function renderRichText(value) {
        const wrapper = node('div', 'chat-rich');
        let list = null;
        let item = null;
        let pendingGap = false;
        String(value || '').split('\n').forEach((line) => {
            if (!line.trim()) {
                list = null;
                item = null;
                pendingGap = wrapper.childNodes.length > 0;
                return;
            }
            if (/^[•\-] /.test(line)) {
                if (!list) {
                    list = node('ul', 'chat-list');
                    if (pendingGap) list.classList.add('chat-gap');
                    wrapper.appendChild(list);
                }
                item = node('li');
                appendInline(item, line.slice(2));
                list.appendChild(item);
                pendingGap = false;
                return;
            }
            if (item && /^\s{2,}/.test(line)) {
                const detail = node('div', 'chat-list-detail');
                appendInline(detail, line.trim());
                item.appendChild(detail);
                return;
            }
            list = null;
            item = null;
            const paragraph = node('div', 'chat-line');
            if (pendingGap) paragraph.classList.add('chat-gap');
            appendInline(paragraph, line);
            wrapper.appendChild(paragraph);
            pendingGap = false;
        });
        return wrapper;
    }

    function renderMessage(msg) {
        const container = document.getElementById('chatMessages');
        if (!container) return;
        const div = document.createElement('div');
        div.className = `chat-msg ${msg.type}`;

        const text = msg.type === 'bot' ? renderRichText(msg.text) : document.createElement('div');
        if (msg.type !== 'bot') text.textContent = msg.text;

        const time = document.createElement('div');
        time.className = 'chat-msg-time';
        time.textContent = msg.time.toLocaleTimeString('es-VE', { hour: '2-digit', minute: '2-digit' });

        div.appendChild(text);
        if (msg.type === 'bot' && Array.isArray(msg.sources) && msg.sources.length) {
            div.appendChild(renderSources(msg.sources));
        }
        div.appendChild(time);
        container.appendChild(div);
    }

    function renderSources(sources) {
        const wrapper = document.createElement('div');
        wrapper.className = 'chat-sources';
        const title = document.createElement('div');
        title.className = 'chat-sources-title';
        title.textContent = 'Fuentes';
        wrapper.appendChild(title);
        sources.slice(0, 4).forEach((source) => {
            const url = String(source.url || '');
            const label = String(source.title || source.domain || 'Referencia').slice(0, 90);
            const domain = String(source.domain || '').slice(0, 80);
            const item = document.createElement('a');
            item.className = 'chat-source-link';
            item.textContent = domain ? `${label} (${domain})` : label;
            try {
                const parsed = new URL(url);
                if (parsed.protocol === 'http:' || parsed.protocol === 'https:') {
                    item.href = parsed.href;
                    item.target = '_blank';
                    item.rel = 'noopener noreferrer';
                }
            } catch (error) {
                item.removeAttribute('href');
            }
            wrapper.appendChild(item);
        });
        return wrapper;
    }

    function scrollToBottom() {
        const container = document.getElementById('chatMessages');
        if (container) {
            setTimeout(() => { container.scrollTop = container.scrollHeight; }, 100);
        }
    }

    function showTyping() {
        const container = document.getElementById('chatMessages');
        if (!container || document.getElementById('chatTyping')) return;
        const typing = document.createElement('div');
        typing.className = 'chat-typing';
        typing.id = 'chatTyping';
        typing.append(node('span'), node('span'), node('span'));
        container.appendChild(typing);
        scrollToBottom();
    }

    function hideTyping() {
        const el = document.getElementById('chatTyping');
        if (el) el.remove();
    }

    async function sendToAssistant(message) {
        const currentRequest = requestSeq + 1;
        requestSeq = currentRequest;
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

        try {
            const response = await fetch(ASSISTANT_API_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'same-origin',
                signal: controller.signal,
                body: JSON.stringify({
                    session_id: sessionId,
                    mensaje: message,
                    history: messages.slice(-7).map((msg) => ({ type: msg.type, text: msg.text })),
                    source: 'transalca_chat'
                })
            });

            if (currentRequest !== requestSeq) return;

            const contentType = response.headers.get('content-type') || '';
            const rawBody = await response.text();
            let data = null;
            if (contentType.includes('application/json')) {
                try {
                    data = rawBody ? JSON.parse(rawBody) : {};
                } catch (error) {
                    data = null;
                }
            }

            if (response.ok) {
                if (!data) {
                    addBotMessage('El asistente respondio, pero el servidor no devolvio JSON valido.');
                    return;
                }
                if (data.session_id) {
                    sessionId = String(data.session_id);
                    saveStoredState();
                }
                addBotMessage(data.respuesta || data.message || 'Recibido.', data.sources || []);
            } else {
                if (!data) {
                    addBotMessage(`El servidor respondio HTTP ${response.status}, pero no devolvio JSON valido.`);
                    return;
                }
                const requestId = data.request_id ? ` Codigo: ${data.request_id}.` : '';
                if (response.status === 400) {
                    addBotMessage((data.message || 'La solicitud no es valida.') + requestId);
                } else if (response.status === 404) {
                    addBotMessage('El endpoint del asistente no esta disponible.' + requestId);
                } else if (response.status >= 500) {
                    addBotMessage('El asistente tuvo un error interno.' + requestId);
                } else {
                    addBotMessage((data.message || `No se pudo procesar la pregunta. HTTP ${response.status}.`) + requestId);
                }
            }
        } catch (error) {
            if (error && error.name === 'AbortError') {
                addBotMessage('La consulta tardo demasiado y fue cancelada. Intenta con una pregunta mas puntual o prueba de nuevo.');
            } else if (!navigator.onLine) {
                addBotMessage('No hay conexion de red en este momento.');
            } else {
                addBotMessage('No pude conectar con el endpoint del asistente. Verifica la red o intenta de nuevo.');
            }
        } finally {
            clearTimeout(timeout);
            hideTyping();
            setSending(false);
        }
    }

    function clearSession() {
        sessionId = generateSessionId();
        messages = [];
        saveStoredState();
        const container = document.getElementById('chatMessages');
        if (container) container.replaceChildren();
        addBotMessage(WELCOME_MSG);
    }

    window.TransalcaChat = {
        send: function () {
            const input = document.getElementById('chatInput');
            sendMessage(input?.value);
        },
        close: closeChat,
        open: openChat,
        clearSession
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', injectWidget);
    } else {
        injectWidget();
    }
})();
