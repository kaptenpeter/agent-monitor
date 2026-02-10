
const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${wsProtocol}//${window.location.host}/ws`;
let socket;
const chatContainer = document.getElementById('chat-container');
const startBtn = document.getElementById('start-btn');
const stopBtn = document.getElementById('stop-btn');
const resetBtn = document.getElementById('reset-btn');
const websiteLink = document.getElementById('website-link');
const statusBadge = document.getElementById('connection-status');
const audioQueue = [];
let isPlaying = false;

function connect() {
    socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        statusBadge.textContent = 'ONLINE';
        statusBadge.className = 'status online';
        startBtn.disabled = false;
        resetBtn.disabled = false;
        console.log('Connected to WebSocket');
    };

    socket.onclose = () => {
        statusBadge.textContent = 'OFFLINE';
        statusBadge.className = 'status offline';
        startBtn.disabled = true;
        resetBtn.disabled = true;
        setTimeout(connect, 2000); // Reconnect
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);

        if (data.type === 'site_ready') {
            websiteLink.style.display = 'block';
            return;
        }

        if (data.type === 'file_list') {
            updateFileList(data.files);
            return;
        }

        if (data.type === 'conversation_complete') {
            displayMessage('System', 'All tasks completed. Project is finished!');
            startBtn.disabled = false;
            stopBtn.disabled = true;
            return;
        }

        if (data.sender && data.text) {
            // Add to queue
            enqueueMessage(data);
        }
    };
}

// Queue system
let messageQueue = [];
let isProcessing = false;

function enqueueMessage(data) {
    messageQueue.push(data);
    processQueue();
}

async function processQueue() {
    if (isProcessing || messageQueue.length === 0) return;

    isProcessing = true;
    const data = messageQueue.shift();

    displayMessage(data.sender, data.text);

    if (data.audio) {
        await playAudio(data.audio);
    } else {
        // If no audio, give a small delay for reading
        await new Promise(resolve => setTimeout(resolve, 2000));
    }

    // Signal backend that audio is done
    if (socket && socket.readyState === WebSocket.OPEN) {
        socket.send('audio_done');
    }

    isProcessing = false;
    processQueue();
}

async function playAudio(base64Audio) {
    try {
        const audio = new Audio("data:audio/mp3;base64," + base64Audio);
        await new Promise((resolve) => {
            audio.onended = resolve;
            audio.onerror = resolve;
            audio.play().catch(e => {
                console.error("Audio play error", e);
                resolve();
            });
        });
    } catch (e) {
        console.error(e);
    }
}

function updateFileList(files) {
    const list = document.getElementById('file-list');
    list.innerHTML = '';
    files.forEach(file => {
        const li = document.createElement('li');
        li.textContent = file;
        li.addEventListener('click', () => {
            // Check if it's an html file to open in preview
            if (file.endsWith('.html')) {
                window.open(`/dev/${file}`, '_blank');
            }
        });
        list.appendChild(li);
    });
}

// processQueue and audioQueue are no longer used for audio playback
// but keeping them for now as the instruction didn't explicitly remove them.
// If audio is now played directly via playAudio, these might become obsolete.


function displayMessage(sender, text) {
    const div = document.createElement('div');
    const roleClass = sender.toLowerCase().replace(' ', '-');
    div.className = `message ${roleClass}`;

    // Determine avatar
    let avatarSrc = '';
    if (roleClass.includes('project-manager')) {
        avatarSrc = 'assets/pm_avatar.png';
    } else if (roleClass.includes('developer')) {
        avatarSrc = 'assets/dev_avatar.png';
    }

    div.innerHTML = `
        <img src="${avatarSrc}" class="avatar" alt="${sender}">
        <div class="message-content">
            <span class="sender">${sender}</span>
            <div class="text">${text}</div>
        </div>
    `;

    chatContainer.appendChild(div);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Helper to remove system message
function removeSystemMessage() {
    const sysMsg = document.querySelector('.system-message');
    if (sysMsg) {
        sysMsg.remove();
    }
}

startBtn.addEventListener('click', (e) => {
    e.preventDefault();
    if (socket && socket.readyState === WebSocket.OPEN) {
        removeSystemMessage(); // Clear system message
        socket.send('start');
        startBtn.disabled = true;
        stopBtn.disabled = false; // Enable stop button
        websiteLink.style.display = 'none';
        console.log("Start command sent");
    } else {
        console.error("Socket not ready");
    }
});

stopBtn.addEventListener('click', (e) => {
    e.preventDefault();
    if (socket && socket.readyState === WebSocket.OPEN) {
        socket.send('stop');
        startBtn.disabled = false; // Enable start button
        stopBtn.disabled = true; // Disable stop button
        console.log("Stop command sent");
    }
});

resetBtn.addEventListener('click', (e) => {
    e.preventDefault();
    if (socket && socket.readyState === WebSocket.OPEN) {
        // Use setTimeout to ensure UI is stable before confirm
        setTimeout(() => {
            if (confirm("Are you sure you want to reset the project? This will clear all code and history.")) {
                socket.send('reset');
                // Clear UI
                chatContainer.innerHTML = '';
                websiteLink.style.display = 'none';
                startBtn.disabled = false;
                stopBtn.disabled = true; // Disable stop button
                console.log("Reset command sent");
            }
        }, 100);
    }
});

// Initial connection
connect();
