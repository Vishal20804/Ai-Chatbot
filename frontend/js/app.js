
// Get HTML elements
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const chatMessages = document.getElementById("chat-messages");
const newChatBtn = document.getElementById("new-chat-btn");

// Send user message
function sendMessage() {
    const message = userInput.value.trim();

    // Don't send empty messages
    if (!message) {
        return;
    }

    // Remove welcome message
    const welcomeMessage = document.querySelector(".welcome-message");

    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    // Create user message element
    const messageElement = document.createElement("div");

    messageElement.classList.add("message", "user-message");
    messageElement.textContent = message;

    // Add message to chat
    chatMessages.appendChild(messageElement);

    // Clear input
    userInput.value = "";

    // Scroll to latest message
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Send button click
sendBtn.addEventListener("click", sendMessage);


// Enter key to send message
userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});


// New Chat button
newChatBtn.addEventListener("click", function() {
    chatMessages.innerHTML = `
        <div class="welcome-message">
            <h1>How can I help you today?</h1>
            <p>Ask me anything. Let's start a conversation.</p>
        </div>
    `;
});

