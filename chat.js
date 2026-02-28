/**
 * Chat screen - Auth check (redirect to login if not signed in)
 */

document.addEventListener('DOMContentLoaded', () => {
  checkAuth();
});

function checkAuth() {
  const userData = sessionStorage.getItem('user');
  if (!userData) {
    window.location.href = 'index.html';
    return;
  }
  // User is logged in - ready for screen 2 design
}
