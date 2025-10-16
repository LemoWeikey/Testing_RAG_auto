// Chatbot JavaScript
(function() {
    const chatWidget = document.getElementById('chatWidget');
    const chatBody = document.getElementById('chatBody');
    const chatHeader = document.getElementById('chatHeader');
    const chatToggle = document.getElementById('chatToggle');
    const chatMessages = document.getElementById('chatMessages');
    const chatInput = document.getElementById('chatInput');
    const sendButton = document.getElementById('sendButton');

    // LocalStorage key for chat history
    const CHAT_HISTORY_KEY = 'techstore_chat_history';

    // Load chat history from localStorage on page load
    loadChatHistory();

    // Clear chat button
    const chatClear = document.getElementById('chatClear');
    chatClear.addEventListener('click', function(e) {
        e.stopPropagation();
        if (confirm('Clear all chat history?')) {
            clearChatHistory();
        }
    });

    // Toggle chat window
    chatToggle.addEventListener('click', function(e) {
        e.stopPropagation();
        toggleChat();
    });

    chatHeader.addEventListener('click', function(e) {
        // Don't toggle if clicking on clear button
        if (e.target.id === 'chatClear' || e.target.closest('#chatClear')) {
            return;
        }
        toggleChat();
    });

    function toggleChat() {
        if (chatBody.classList.contains('collapsed')) {
            chatBody.classList.remove('collapsed');
            chatToggle.textContent = '−';
        } else {
            chatBody.classList.add('collapsed');
            chatToggle.textContent = '+';
        }
    }

    // Send message on button click
    sendButton.addEventListener('click', sendMessage);

    // Send message on Enter key
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    async function sendMessage() {
        const message = chatInput.value.trim();

        if (!message) return;

        // Add user message to chat
        addUserMessage(message);

        // Clear input
        chatInput.value = '';

        // Disable input while processing
        sendButton.disabled = true;
        chatInput.disabled = true;

        // Show typing indicator
        const typingIndicator = showTypingIndicator();

        try {
            // Send to backend
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });

            // Remove typing indicator
            typingIndicator.remove();

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            const data = await response.json();

            // Add bot response
            addBotMessage(data.response);

        } catch (error) {
            console.error('Error:', error);
            typingIndicator.remove();
            addBotMessage('Sorry, I encountered an error. Please try again.');
        } finally {
            // Re-enable input
            sendButton.disabled = false;
            chatInput.disabled = false;
            chatInput.focus();
        }
    }

    function addUserMessage(text, saveToHistory = true) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'user-message';
        messageDiv.textContent = text;
        chatMessages.appendChild(messageDiv);
        scrollToBottom();

        if (saveToHistory) {
            saveChatMessage('user', text);
        }
    }

    function addBotMessage(text, saveToHistory = true) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'bot-message';

        const header = document.createElement('strong');
        header.textContent = 'TechStore Assistant';

        const content = document.createElement('div');
        // Convert markdown-style links to HTML
        const htmlText = convertMarkdownLinks(text);
        content.innerHTML = htmlText;

        messageDiv.appendChild(header);
        messageDiv.appendChild(content);
        chatMessages.appendChild(messageDiv);
        scrollToBottom();

        if (saveToHistory) {
            saveChatMessage('bot', text);
        }
    }

    function convertMarkdownLinks(text) {
        // Convert **bold** to <strong>
        text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

        // Convert [text](url) to <a href="url">text</a>
        text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" class="chat-link">$1</a>');

        // Convert newlines to <br>
        text = text.replace(/\n/g, '<br>');

        return text;
    }

    function saveChatMessage(type, text) {
        // Get existing history
        let history = JSON.parse(localStorage.getItem(CHAT_HISTORY_KEY) || '[]');

        // Add new message
        history.push({
            type: type,
            text: text,
            timestamp: new Date().toISOString()
        });

        // Keep only last 50 messages
        if (history.length > 50) {
            history = history.slice(-50);
        }

        // Save to localStorage
        localStorage.setItem(CHAT_HISTORY_KEY, JSON.stringify(history));
    }

    function loadChatHistory() {
        const history = JSON.parse(localStorage.getItem(CHAT_HISTORY_KEY) || '[]');

        // Clear the initial welcome message
        chatMessages.innerHTML = '';

        // If no history, show welcome message
        if (history.length === 0) {
            addBotMessage('Hi! 👋 How can I help you today?', false);
            return;
        }

        // Load all messages from history
        history.forEach(msg => {
            if (msg.type === 'user') {
                addUserMessage(msg.text, false);
            } else {
                addBotMessage(msg.text, false);
            }
        });
    }

    function clearChatHistory() {
        localStorage.removeItem(CHAT_HISTORY_KEY);
        chatMessages.innerHTML = '';
        addBotMessage('Hi! 👋 How can I help you today?', false);
    }

    function showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.innerHTML = '<span></span><span></span><span></span>';
        chatMessages.appendChild(typingDiv);
        scrollToBottom();
        return typingDiv;
    }

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Auto-focus on input when chat opens
    const observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if (mutation.attributeName === 'class') {
                if (!chatBody.classList.contains('collapsed')) {
                    chatInput.focus();
                }
            }
        });
    });

    observer.observe(chatBody, {
        attributes: true
    });
})();
