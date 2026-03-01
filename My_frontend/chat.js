/**
 * Chat screen — Auth check, profile, mic, chat with backend, new-chat reset.
 */

const API_URL = "http://localhost:8000";

// ===== Init =====
function initFirebase() {
    if (typeof firebase !== 'undefined' && !firebase.apps.length) {
        firebase.initializeApp(firebaseConfig);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    initFirebase();
    checkAuth();
    loadUserProfile();
    initMicButton();
    initLabBookingButton();
    initChat();
    initNewChatButton();
    initLogoutButton();
});

// ===== Auth =====
function checkAuth() {
    const userData = sessionStorage.getItem('user');
    if (!userData) {
        window.location.href = 'index.html';
    }
}

function getUser() {
    const raw = sessionStorage.getItem('user');
    return raw ? JSON.parse(raw) : null;
}

// ===== Profile =====
function loadUserProfile() {
    const user = getUser();
    if (!user) return;

    const emailEl = document.getElementById('userEmail');
    const initialsEl = document.getElementById('userInitials');
    const avatarEl = document.getElementById('userAvatar');

    if (emailEl) emailEl.textContent = user.email || 'f20xxxxxx@goa.bits-pilani.ac.in';

    if (user.photoURL && avatarEl) {
        avatarEl.innerHTML = `<img src="${user.photoURL}" alt="">`;
    } else if (initialsEl) {
        initialsEl.textContent = getInitials(user.displayName || user.email);
    }
}

function getInitials(nameOrEmail) {
    if (!nameOrEmail) return '?';
    const str = String(nameOrEmail).trim();
    if (str.includes('@')) return str.charAt(0).toUpperCase();
    const parts = str.split(/\s+/);
    if (parts.length >= 2) return (parts[0].charAt(0) + parts[1].charAt(0)).toUpperCase();
    return str.slice(0, 2).toUpperCase();
}

// ===== Chat Logic =====
function initChat() {
    const queryInput = document.getElementById('queryInput');
    const sendBtn = document.getElementById('sendBtn');

    if (sendBtn) sendBtn.addEventListener('click', sendMessage);
    if (queryInput) {
        queryInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
    }
}

function addMessage(text, isUser = false) {
    const messagesDiv = document.getElementById('messages');
    if (!messagesDiv) return;

    // Hide greeting & subtitle when chat starts
    const greeting = document.querySelector('.greeting');
    const subtitle = document.querySelector('.subtitle');
    if (greeting) greeting.style.display = 'none';
    if (subtitle) subtitle.style.display = 'none';

    const msgDiv = document.createElement('div');
    msgDiv.className = `chat-message ${isUser ? 'user-msg' : 'bot-msg'}`;
    msgDiv.innerHTML = `<div class="msg-bubble">${escapeHtml(text)}</div>`;
    messagesDiv.appendChild(msgDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function showTyping() {
    const messagesDiv = document.getElementById('messages');
    if (!messagesDiv) return;
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-message bot-msg';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
    <div class="msg-bubble typing-bubble">
      <span class="dot"></span><span class="dot"></span><span class="dot"></span>
    </div>`;
    messagesDiv.appendChild(typingDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function hideTyping() {
    const el = document.getElementById('typing-indicator');
    if (el) el.remove();
}

async function sendMessage() {
    const queryInput = document.getElementById('queryInput');
    if (!queryInput) return;
    const text = queryInput.value.trim();
    if (!text) return;

    const user = getUser();
    addMessage(text, true);
    queryInput.value = '';
    showTyping();

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: text,
                user_email: user?.email || '',
                user_name: user?.displayName || user?.email || ''
            })
        });
        const data = await response.json();
        hideTyping();
        addMessage(data.reply);
        // If the intent is booking, navigate to booking page
        if (data.intent === 'booking') {
            addMessage('💡 Tip: Use the "Lab Booking" button in the sidebar to open the booking form!');
        }
    } catch (err) {
        hideTyping();
        addMessage("⚠️ Can't reach the server. Make sure the backend is running on port 8000.");
        console.error('Chat error:', err);
    }
}

function escapeHtml(text) {
    return text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/\n/g, '<br>');
}

// ===== New Chat =====
function initNewChatButton() {
    const newChatBtn = document.getElementById('newChatBtn');
    if (!newChatBtn) return;
    newChatBtn.addEventListener('click', () => {
        const messagesDiv = document.getElementById('messages');
        if (messagesDiv) messagesDiv.innerHTML = '';
        // Restore greeting
        const greeting = document.querySelector('.greeting');
        const subtitle = document.querySelector('.subtitle');
        if (greeting) greeting.style.display = '';
        if (subtitle) subtitle.style.display = '';
    });
}

// ===== Lab Booking =====
function initLabBookingButton() {
    const labBookingBtn = document.getElementById('labBookingBtn');
    if (!labBookingBtn) return;
    labBookingBtn.addEventListener('click', () => {
        window.location.href = 'booking.html';
    });
}

// ===== Logout =====
function initLogoutButton() {
    const logoutBtn = document.getElementById('logoutBtn');
    if (!logoutBtn) return;
    logoutBtn.addEventListener('click', async () => {
        try {
            if (typeof firebase !== 'undefined' && firebase.auth) {
                await firebase.auth().signOut();
            }
        } catch (e) {
            console.warn('Firebase sign-out error:', e);
        }
        sessionStorage.removeItem('user');
        window.location.href = 'index.html';
    });
}

// ===== Mic =====
function initMicButton() {
    const micBtn = document.getElementById('micBtn');
    const queryInput = document.getElementById('queryInput');
    if (!micBtn || !queryInput) return;

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        micBtn.addEventListener('click', () => {
            alert('Speech recognition is not supported in this browser. Try Google Chrome or Edge.');
        });
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';
    let isListening = false;

    recognition.onstart = () => {
        isListening = true;
        micBtn.classList.add('listening');
        queryInput.placeholder = 'Listening...';
    };

    recognition.onend = () => {
        isListening = false;
        micBtn.classList.remove('listening');
        queryInput.placeholder = 'Ask your query here!';
    };

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        const current = queryInput.value.trim();
        queryInput.value = current ? current + ' ' + transcript : transcript;
    };

    recognition.onerror = (event) => {
        isListening = false;
        micBtn.classList.remove('listening');
        queryInput.placeholder = 'Ask your query here!';

        if (event.error === 'not-allowed') {
            alert('Microphone permission was denied. Please allow microphone access in your browser settings (click the lock icon in the URL bar).');
        } else if (event.error === 'no-speech') {
            // Just silently fail if no speech was detected
        } else {
            console.warn('Speech recognition error:', event.error);
        }
    };

    micBtn.addEventListener('click', () => {
        if (isListening) {
            recognition.stop();
        } else {
            try {
                recognition.start();
            } catch (e) {
                console.warn("Could not start recognition:", e);
            }
        }
    });
}


