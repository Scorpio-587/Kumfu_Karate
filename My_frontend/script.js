/**
 * Login screen - Google sign-in with domain check
 */

const ALLOWED_DOMAIN = "@goa.bits-pilani.ac.in";

document.addEventListener('DOMContentLoaded', () => {
    initFirebase();
    initGoogleSignIn();
});

function initFirebase() {
    if (typeof firebase === 'undefined') {
        showError('Firebase not loaded. Check your config.');
        return;
    }
    if (!firebaseConfig || firebaseConfig.apiKey === 'YOUR_API_KEY') {
        showError('Please add your Firebase config in config.js');
        return;
    }
    if (!firebase.apps.length) {
        firebase.initializeApp(firebaseConfig);
    }
}

function initGoogleSignIn() {
    const googleButton = document.querySelector('.google-sign-in');
    if (!googleButton) return;

    googleButton.addEventListener('click', handleGoogleSignIn);
}

async function handleGoogleSignIn() {
    const button = document.querySelector('.google-sign-in');
    if (!button) return;

    setButtonLoading(button, true);

    try {
        const provider = new firebase.auth.GoogleAuthProvider();
        const result = await firebase.auth().signInWithPopup(provider);
        const user = result.user;
        const email = user?.email || '';

        if (!email.endsWith(ALLOWED_DOMAIN)) {
            await firebase.auth().signOut();
            showError('Access Denied! Only @goa.bits-pilani.ac.in emails are allowed.');
            return;
        }

        // Store user info for the next screen
        sessionStorage.setItem('user', JSON.stringify({
            email: user.email,
            displayName: user.displayName,
            photoURL: user.photoURL
        }));

        // Go to chat screen
        window.location.href = 'chat.html';

    } catch (err) {
        if (err.code === 'auth/popup-closed-by-user') {
            // User closed the popup - no need to show error
        } else {
            showError(err.message || 'Sign-in failed. Please try again.');
        }
    } finally {
        setButtonLoading(button, false);
    }
}

function setButtonLoading(button, loading) {
    const text = button.querySelector('.google-text');
    if (loading) {
        button.disabled = true;
        text.textContent = 'Signing in...';
    } else {
        button.disabled = false;
        text.textContent = 'Continue with Google';
    }
}

function showError(message) {
    const existing = document.querySelector('.error-message');
    if (existing) existing.remove();

    const error = document.createElement('p');
    error.className = 'error-message';
    error.textContent = message;
    document.querySelector('.sign-in-section').appendChild(error);

    setTimeout(() => error.remove(), 5000);
}
