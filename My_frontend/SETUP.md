# CSIS SmartAssist – Setup Guide

## 1. Firebase setup (one-time)

1. Go to **https://console.firebase.google.com**
2. Click **Create a project** (or use an existing one)
3. In the left sidebar, go to **Build → Authentication**
4. Click **Get started** → enable **Google** as a sign-in provider
5. Add your support email and save
6. Go to **Project Settings** (gear icon) → **Your apps**
7. Click **Add app** → choose **Web** (</> icon)
8. Register your app (name: CSIS SmartAssist)
9. Copy the `firebaseConfig` object

## 2. Add your config

Open **config.js** and replace the placeholder values with your Firebase config:

```javascript
const firebaseConfig = {
  apiKey: "paste-your-apiKey-here",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abc123"
};
```

## 3. Run the app

You need to serve the files (browsers block Firebase on `file://`):

```bash
cd KumfuKarate
python3 -m http.server 8080
```

Then open **http://localhost:8080** in your browser.

## 4. Test

- Click **Continue with Google**
- Sign in with your **@goa.bits-pilani.ac.in** email
- You should be redirected to the chat screen
- Try with a non-BITS email – you should see an error
