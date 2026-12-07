
const API_BASE_URL = "https://ai-chatbot-z9yp.onrender.com";
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const chatMessages = document.getElementById("chat-messages");
const newChatBtn = document.getElementById("new-chat-btn");
const chatList = document.getElementById("chat-list");
let currentChatId = null;

function addMessage(message, className) {
    const messageElement = document.createElement("div");

    messageElement.classList.add("message", className);
    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageElement;
}
async function loadChats() {

    try {
        const response = await fetch(
            "API_BASE_URL/api/chats"
        );

        if (!response.ok) {
            throw new Error("Unable to load chats");
        }

        const data = await response.json();

        chatList.innerHTML = "";

        data.chats.forEach(chat => {

            // Main chat row
            const chatItem = document.createElement("div");
            chatItem.classList.add("chat-item");

            if (chat.id === currentChatId) {
                chatItem.classList.add("active");
            }

            // Chat title button
            const titleButton = document.createElement("button");
            titleButton.classList.add("chat-title");
            titleButton.textContent = chat.title;
            titleButton.type = "button";

            titleButton.addEventListener("click", function() {
                switchChat(chat.id);
            });

            // Three-dot button
            const menuButton = document.createElement("button");
            menuButton.classList.add("chat-menu-btn");
            menuButton.textContent = "⋮";
            menuButton.type = "button";
            menuButton.title = "Chat options";

            // Dropdown menu
            const dropdown = document.createElement("div");
            dropdown.classList.add("chat-dropdown");
            dropdown.hidden = true;

            // Rename option
            const renameButton = document.createElement("button");
            renameButton.textContent = "Rename";
            renameButton.type = "button";

            renameButton.addEventListener("click", function(event) {
                event.stopPropagation();
                dropdown.hidden = true;
                // renameChat(chat.id, chat.title);
                renameChat(
                    chat.id,
                    chat.title,
                    chatItem,
                    titleButton
                );
            });

            // Delete option
            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";
            deleteButton.type = "button";
            deleteButton.classList.add("delete-option");

            deleteButton.addEventListener("click", function(event) {
                event.stopPropagation();
                dropdown.hidden = true;
                deleteChat(chat.id);
            });

            dropdown.appendChild(renameButton);
            dropdown.appendChild(deleteButton);

            // Toggle dropdown
            menuButton.addEventListener("click", function(event) {
                event.stopPropagation();

                document.querySelectorAll(".chat-dropdown").forEach(menu => {
                    if (menu !== dropdown) {
                        menu.hidden = true;
                    }
                });

                dropdown.hidden = !dropdown.hidden;

                if (!dropdown.hidden) {
                    chatItem.style.zIndex = "1000";
                } else {
                    chatItem.style.zIndex = "auto";
                }
            });
            chatItem.appendChild(titleButton);
            chatItem.appendChild(menuButton);
            chatItem.appendChild(dropdown);

            chatList.appendChild(chatItem);
        });

    } catch (error) {
        console.error("Error loading chats:", error);
    }
}
async function deleteChat(chatId) {

    const confirmed = confirm(
        "Are you sure you want to delete this chat?"
    );

    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch(
            `API_BASE_URL/api/chats/${chatId}`,
            {
                method: "DELETE"
            }
        );

        if (!response.ok) {
            throw new Error("Unable to delete chat");
        }

        // If deleted chat was currently open
        if (currentChatId === chatId) {
            currentChatId = null;
            chatMessages.innerHTML = `
                <div class="welcome-message">
                    <h1>How can I help you today?</h1>
                    <p>Ask me anything. Let's start a conversation.</p>
                </div>
            `;

            await createNewChat();
        } else {
            await loadChats();
        }

    } catch (error) {
        console.error("Delete error:", error);
        alert("Unable to delete chat.");
    }
}

async function renameChat(chatId, oldTitle, chatItem, titleButton) {

    // Create inline rename input
    const input = document.createElement("input");
    input.type = "text";
    input.value = oldTitle;
    input.classList.add("chat-rename-input");

    // Save and Cancel buttons
    const saveButton = document.createElement("button");
    saveButton.textContent = "Save";
    saveButton.type = "button";
    saveButton.classList.add("rename-save-btn");

    const cancelButton = document.createElement("button");
    cancelButton.textContent = "Cancel";
    cancelButton.type = "button";
    cancelButton.classList.add("rename-cancel-btn");

    // Hide original title
    titleButton.hidden = true;

    // Hide three dots
    const menuButton = chatItem.querySelector(".chat-menu-btn");
    menuButton.hidden = true;

    // Create rename container
    const renameContainer = document.createElement("div");
    renameContainer.classList.add("rename-container");

    renameContainer.appendChild(input);
    renameContainer.appendChild(saveButton);
    renameContainer.appendChild(cancelButton);

    chatItem.appendChild(renameContainer);

    input.focus();
    input.select();

    // Cancel rename
    cancelButton.addEventListener("click", function() {
        renameContainer.remove();
        titleButton.hidden = false;
        menuButton.hidden = false;
    });

    // Save rename
    async function saveRename() {

        const newTitle = input.value.trim();

        if (!newTitle) {
            alert("Chat name cannot be empty.");
            input.focus();
            return;
        }

        if (newTitle.length > 100) {
            alert("Chat name cannot exceed 100 characters.");
            input.focus();
            return;
        }

        try {
            saveButton.disabled = true;

            const response = await fetch(
                `API_BASE_URL/api/chats/${chatId}`,
                {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        title: newTitle
                    })
                }
            );

            if (!response.ok) {
                throw new Error("Unable to rename chat");
            }

            await loadChats();

        } catch (error) {
            console.error("Rename error:", error);
            alert("Unable to rename chat.");
            saveButton.disabled = false;
        }
    }

    saveButton.addEventListener("click", saveRename);

    input.addEventListener("keydown", function(event) {
        if (event.key === "Enter") {
            saveRename();
        }

        if (event.key === "Escape") {
            cancelButton.click();
        }
    });
}

async function switchChat(chatId) {

    try {
        const response = await fetch(
            `API_BASE_URL/api/chats/${chatId}/messages`
        );

        if (!response.ok) {
            throw new Error("Unable to load chat history");
        }

        const data = await response.json();

        currentChatId = chatId;
        localStorage.setItem("currentChatId", chatId);
        chatMessages.innerHTML = "";

        data.messages.forEach(message => {

            const className = message.role === "user"
                ? "user-message"
                : "bot-message";

            addMessage(message.content, className);
        });

        await loadChats();

    } catch (error) {
        console.error("Error switching chat:", error);
        alert("Unable to open this chat.");
    }
}
async function createNewChat() {

    try {
        const response = await fetch(
            API_BASE_URL/api/chats",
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
        localStorage.setItem("currentChatId", currentChatId);
        await loadChats();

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

    if (!message) return;

    if (!currentChatId) {
        alert("Please create a new chat first.");
        return;
    }

    const welcomeMessage = document.querySelector(".welcome-message");

    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    // Display user's message
    addMessage(message, "user-message");

    userInput.value = "";

    sendBtn.disabled = true;
    sendBtn.textContent = "Generating...";

    // Create an empty AI message
    const botMessage = addMessage("", "bot-message");

    try {
        const response = await fetch(
            "API_BASE_URL/api/chat/stream",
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

        // Check HTTP errors
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || "Request failed");
        }

        if (!response.body) {
            throw new Error("Streaming is not supported by this response.");
        }

        // Read response stream
        const reader = response.body.getReader();

        const decoder = new TextDecoder();

        let fullResponse = "";

        while (true) {
            const { done, value } = await reader.read();

            if (done) break;

            // Convert bytes into text
            const chunk = decoder.decode(value, {
                stream: true
            });

            fullResponse += chunk;

            // Update AI message progressively
            botMessage.textContent = fullResponse;

            // Keep latest text visible
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        // Process any remaining decoder data
        fullResponse += decoder.decode();

        botMessage.textContent = fullResponse;

        await loadChats();

    } 
        
    catch (error) {
        console.error("Streaming error:", error);

        let errorMessage = "Something went wrong. Please try again.";

        if (error.message.includes("Failed to fetch")) {
            errorMessage = "Unable to connect to the server. Please check your internet connection or try again later.";
        } else if (error.message.includes("429")) {
            errorMessage = "Gemini request limit or quota reached. Please try again later.";
        } else if (error.message.includes("503")) {
            errorMessage = "AI service is temporarily unavailable. Please try again later.";
        } else if (error.message.includes("401") || error.message.includes("403")) {
            errorMessage = "AI service authentication error. Please contact the administrator.";
        }

        botMessage.textContent = errorMessage;
    }

    finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "Send";
        userInput.focus();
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

// createNewChat();

async function initializeApp() {

    // Load all chats in sidebar
    await loadChats();

    // Get previously opened chat ID
    const savedChatId = localStorage.getItem("currentChatId");

    // Restore previous chat
    if (savedChatId) {
        await switchChat(Number(savedChatId));
    }
}

initializeApp();