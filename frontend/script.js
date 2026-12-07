const chatToggle = document.getElementById("chat-toggle");
const chatWindow = document.getElementById("chat-window");
const closeChat = document.getElementById("close-chat");

// Open chat window
chatToggle.addEventListener("click", () => {
    chatWindow.style.display = "block";
    chatToggle.style.display = "none";
});

// Close chat window
closeChat.addEventListener("click", () => {
    chatWindow.style.display = "none";
    chatToggle.style.display = "block";
});

const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatMessages = document.getElementById("chat-messages");
const sendButton = document.getElementById("send-button");

// Add a message to the chat window
function addMessage(message, className) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add(className);
    messageDiv.textContent = message;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTypingIndicator() {
    const typingDiv = document.createElement("div");

    typingDiv.id = "typing-indicator";
    typingDiv.classList.add("bot-message", "typing-indicator");

    typingDiv.innerHTML = `
        <span></span>
        <span></span>
        <span></span>
    `;

    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTypingIndicator() {
    const typingDiv = document.getElementById("typing-indicator");

    if (typingDiv) {
        typingDiv.remove();
    }
}

// Send customer question to backend
chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const question = userInput.value.trim();

    if (!question) return;

    // Display customer question
    addMessage(question, "user-message");

    userInput.value = "";
    sendButton.disabled = true;
    sendButton.textContent = "Sending...";
    showTypingIndicator();
    try {
        const response = await fetch("http://127.0.0.1:8000/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: question
            })
        });

        if (!response.ok) {
            throw new Error("Backend request failed");
        }

        const data = await response.json();
        removeTypingIndicator();
        // Display AI response
        addMessage(data.reply, "bot-message");

    } catch (error) {
        console.error("Chat error:", error);
        removeTypingIndicator();
        addMessage(
            "Sorry, something went wrong. Please try again.",
            "bot-message"
        );

    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send";
    }
});
