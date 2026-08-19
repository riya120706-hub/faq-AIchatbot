/* Chatbot Frontend Interactive Script */

document.addEventListener('DOMContentLoaded', () => {
    const chatMessages = document.getElementById('chat-messages');
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    const typingIndicator = document.getElementById('typing-indicator');
    const clearInputBtn = document.getElementById('clear-input-btn');

    if (!chatForm || !chatInput || !chatMessages) {
        return; // Not on chat page
    }

    // Auto-scroll to bottom of chat
    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    scrollToBottom();

    // Clear input button click
    if (clearInputBtn) {
        clearInputBtn.addEventListener('click', () => {
            chatInput.value = '';
            chatInput.focus();
        });
    }

    // Handle Sample Question Chips
    document.querySelectorAll('.sample-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            const question = chip.getAttribute('data-question');
            if (question) {
                chatInput.value = question;
                sendMessage(question);
            }
        });
    });

    // Handle Form Submit
    chatForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const question = chatInput.value.trim();
        if (question) {
            sendMessage(question);
        }
    });

    // Send Message Function
    async function sendMessage(questionText) {
        // 1. Append User Message Bubble
        appendUserMessage(questionText);

        // 2. Clear & Reset Input
        chatInput.value = '';
        chatInput.disabled = true;
        sendBtn.disabled = true;

        // 3. Show Typing Indicator
        showTypingIndicator();
        scrollToBottom();

        try {
            // 4. Send POST request to Flask API
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ question: questionText })
            });

            const data = await response.json();

            // Simulate natural typing delay (400ms)
            setTimeout(() => {
                hideTypingIndicator();
                if (data.status === 'success') {
                    appendBotMessage(data.answer, data.confidence, data.matched_question, data.is_fallback);
                } else {
                    appendBotMessage("An error occurred while processing your request. Please try again.", 0.0, null, true);
                }
                chatInput.disabled = false;
                sendBtn.disabled = false;
                chatInput.focus();
                scrollToBottom();
            }, 400);

        } catch (error) {
            console.error("Chat Error:", error);
            setTimeout(() => {
                hideTypingIndicator();
                appendBotMessage("Connection lost or server error. Please check your network.", 0.0, null, true);
                chatInput.disabled = false;
                sendBtn.disabled = false;
                chatInput.focus();
                scrollToBottom();
            }, 400);
        }
    }

    // Helper: Append User Bubble
    function appendUserMessage(text) {
        const timeStr = getCurrentTime();
        const userRow = document.createElement('div');
        userRow.className = 'chat-message-row user-row mb-4 d-flex justify-content-end';
        
        userRow.innerHTML = `
            <div class="message-content text-end max-w-85">
                <div class="chat-bubble user-bubble p-3 rounded-4 shadow-sm text-white text-start">
                    <p class="mb-0">${escapeHtml(text)}</p>
                </div>
                <span class="message-time text-muted fs-xs me-2 mt-1 d-block">${timeStr}</span>
            </div>
        `;
        
        // Insert before typing indicator
        chatMessages.insertBefore(userRow, typingIndicator);
    }

    // Helper: Append Bot Bubble
    function appendBotMessage(answer, confidence, matchedQuestion, isFallback) {
        const timeStr = getCurrentTime();
        const botRow = document.createElement('div');
        botRow.className = 'chat-message-row bot-row mb-4';

        const confPercentage = (confidence * 100).toFixed(1);
        let badgeHtml = '';
        
        if (!isFallback && confidence > 0) {
            badgeHtml = `<span class="badge bg-success-soft text-success fs-xs border border-success border-opacity-25 me-2"><i class="fa-solid fa-check me-1"></i> ${confPercentage}% Confidence Match</span>`;
        } else if (isFallback && confidence > 0) {
            badgeHtml = `<span class="badge bg-warning-soft text-warning fs-xs border border-warning border-opacity-25 me-2"><i class="fa-solid fa-triangle-exclamation me-1"></i> Low Similarity (${confPercentage}%)</span>`;
        }

        let matchedQuestionHtml = '';
        if (matchedQuestion && !isFallback) {
            matchedQuestionHtml = `
                <div class="mt-2 pt-2 border-top border-light">
                    <small class="text-muted fs-xs d-block"><i class="fa-solid fa-bullseye me-1"></i> Matched FAQ: <em>"${escapeHtml(matchedQuestion)}"</em></small>
                </div>
            `;
        }

        botRow.innerHTML = `
            <div class="d-flex gap-3 max-w-85">
                <div class="avatar bg-primary text-white rounded-circle flex-shrink-0 d-flex align-items-center justify-content-center" style="width: 40px; height: 40px;">
                    <i class="fa-solid fa-robot"></i>
                </div>
                <div class="message-content">
                    <div class="chat-bubble bot-bubble bg-white shadow-sm p-3 rounded-4 border">
                        <div class="d-flex align-items-center justify-content-between mb-2">
                            <span class="fw-bold text-dark fs-xs">AI Assistant</span>
                            ${badgeHtml}
                        </div>
                        <p class="mb-0 text-dark">${escapeHtml(answer)}</p>
                        ${matchedQuestionHtml}
                    </div>
                    <span class="message-time text-muted fs-xs ms-2 mt-1 d-block">${timeStr}</span>
                </div>
            </div>
        `;

        chatMessages.insertBefore(botRow, typingIndicator);
    }

    // Helper: Show/Hide Typing Indicator
    function showTypingIndicator() {
        if (typingIndicator) {
            typingIndicator.classList.remove('d-none');
            // Move typing indicator to end of container
            chatMessages.appendChild(typingIndicator);
        }
    }

    function hideTypingIndicator() {
        if (typingIndicator) {
            typingIndicator.classList.add('d-none');
        }
    }

    // Helper: Get Current Time String
    function getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    // Helper: Escape HTML to prevent XSS
    function escapeHtml(str) {
        if (!str) return '';
        return str
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
});
