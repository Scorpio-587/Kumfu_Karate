/**
 * Chat screen - Auth check + load user profile + mic dictate
 */

document.addEventListener('DOMContentLoaded', () => {
  checkAuth();
  loadUserProfile();
  initMicButton();
  initLabBookingButton();
  initFileUpload();
});

function checkAuth() {
  const userData = sessionStorage.getItem('user');
  if (!userData) {
    window.location.href = 'index.html';
    return;
  }
}

function loadUserProfile() {
  const userData = sessionStorage.getItem('user');
  if (!userData) return;

  const user = JSON.parse(userData);
  const emailEl = document.getElementById('userEmail');
  const initialsEl = document.getElementById('userInitials');
  const avatarEl = document.getElementById('userAvatar');

  if (emailEl) {
    emailEl.textContent = user.email || 'f20xxxxxx@goa.bits-pilani.ac.in';
  }

  if (user.photoURL) {
    avatarEl.innerHTML = `<img src="${user.photoURL}" alt="">`;
  } else if (initialsEl) {
    const initials = getInitials(user.displayName || user.email);
    initialsEl.textContent = initials;
  }
}

function getInitials(nameOrEmail) {
  if (!nameOrEmail) return '?';
  const str = String(nameOrEmail).trim();
  if (str.includes('@')) {
    return str.charAt(0).toUpperCase();
  }
  const parts = str.split(/\s+/);
  if (parts.length >= 2) {
    return (parts[0].charAt(0) + parts[1].charAt(0)).toUpperCase();
  }
  return str.slice(0, 2).toUpperCase();
}

function initMicButton() {
  const micBtn = document.getElementById('micBtn');
  const queryInput = document.getElementById('queryInput');
  if (!micBtn || !queryInput) return;

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    micBtn.disabled = true;
    micBtn.title = 'Speech recognition not supported in this browser';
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
  };

  recognition.onend = () => {
    isListening = false;
    micBtn.classList.remove('listening');
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    const current = queryInput.value.trim();
    queryInput.value = current ? current + ' ' + transcript : transcript;
  };

  recognition.onerror = (event) => {
    isListening = false;
    if (event.error === 'not-allowed') {
      console.warn('Microphone permission denied');
    }
    micBtn.classList.remove('listening');
  };

  micBtn.addEventListener('click', () => {
    if (isListening) {
      recognition.stop();
      return;
    }
    recognition.start();
  });
}

function initLabBookingButton() {
  const labBookingBtn = document.getElementById('labBookingBtn');
  if (!labBookingBtn) return;

  labBookingBtn.addEventListener('click', () => {
    window.location.href = 'booking.html';
  });
}

function initFileUpload() {
  const paperclipBtn = document.getElementById('paperclipBtn');
  const fileInput = document.getElementById('fileInput');
  if (!paperclipBtn || !fileInput) return;

  paperclipBtn.addEventListener('click', () => {
    fileInput.click();
  });

  fileInput.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (file) {
      alert(`File selected: ${file.name}\nSize: ${(file.size / 1024).toFixed(2)} KB\nType: ${file.type}`);
      // Here you can add actual file upload logic
    }
  });
}
