
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const chatMessages = document.getElementById("chat-messages");
const newChatBtn = document.getElementById("new-chat-btn");
let currentChatId = null;

function addMessage(message, className) {
    const messageElement = document.createElement("div");

    messageElement.classList.add("message", className);
    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageElement;
}
async function createNewChat() {

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/api/chats",
            {
                method: "POST"
            }
        );

        if (!response.ok) {
            throw new Error("Unable to create new chat");
        }

        const data = await response.json();

        // Store the new chat ID
        currentChatId = data.chat.id;

        // Reset chat screen
        chatMessages.innerHTML = `
            <div class="welcome-message">
                <h1>How can I help you today?</h1>
                <p>Ask me anything. Let's start a conversation.</p>
            </div>
        `;

        console.log("New chat created:", currentChatId);

    } catch (error) {
        console.error("Error creating chat:", error);
        alert("Unable to create a new chat. Please try again.");
    }
}
async function sendMessage() {
    const message = userInput.value.trim();

    if (!message) {
        return;
    }
    if (!currentChatId) {
        alert("Please create a new chat first.");
        return;
    }

    const welcomeMessage = document.querySelector(".welcome-message");

    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    addMessage(message, "user-message");

    userInput.value = "";

    sendBtn.disabled = true;
    sendBtn.textContent = "Sending...";

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/api/chat",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    chat_id: currentChatId,
                    message: message
                })
            }
        );

        if (!response.ok) {
            const errorData = await response.json();

            console.error("Backend validation error:", errorData);

            throw new Error(JSON.stringify(errorData));
        }
        const data = await response.json();

        addMessage(data.reply, "bot-message");

    } catch (error) {
        console.error("Error:", error);

        addMessage(
            "Sorry, something went wrong. Please try again.",
            "bot-message"
        );

    } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "Send";
    }
}

sendBtn.addEventListener("click", sendMessage);

userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

// newChatBtn.addEventListener("click", function() {
//     chatMessages.innerHTML = `
//         <div class="welcome-message">
//             <h1>How can I help you today?</h1>
//             <p>Ask me anything. Let's start a conversation.</p>
//         </div>
//     `;
// });

newChatBtn.addEventListener("click", createNewChat);