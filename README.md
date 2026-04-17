# 🌸 SunoZara — Complete Platform

**Ek anonymous safe space jahan log apni hidden baatein share kar sakein — text ya audio mein.**

---

## 📁 Project Structure

```
sunozara/
├── frontend/
│   ├── index.html          ← Public website (stories + audio + submit form)
│   ├── privacy.html        ← Privacy policy
│   └── admin/
│       └── index.html      ← Admin panel (full featured)
├── backend/
│   ├── main.py             ← FastAPI backend
│   ├── requirements.txt    ← Python dependencies
│   └── data/               ← Auto-created (stories.json, settings.json)
└── setup.sh                ← One-command setup
```

---

## 🚀 Quick Start (3 Steps)

### Step 1: Python install karo
```bash
pip install fastapi uvicorn[standard] python-multipart aiofiles google-generativeai passlib python-jose
```

### Step 2: Backend start karo
```bash
cd backend
uvicorn main:app --reload --port 8000
```

### Step 3: Frontend open karo
- `frontend/index.html` browser mein open karo
- Ya kisi bhi static server pe serve karo

---

## 🌐 Deployment (Free)

### Frontend → Netlify (Free)
1. [netlify.com](https://netlify.com) pe account banao
2. `frontend/` folder drag & drop karo
3. Done! Custom domain bhi free milta hai

### Backend → Railway.app (Free tier)
1. [railway.app](https://railway.app) pe account
2. GitHub pe push karo
3. `backend/` folder deploy karo
4. `main.py` mein API URL update karo

### Backend → Render.com (Free tier)
```
Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
```

---

## 🤖 Gemini AI Setup

1. [aistudio.google.com](https://aistudio.google.com) pe jaao
2. "Get API Key" → Free API key lelo
3. Admin panel → Settings → Gemini API Key paste karo
4. Ya Admin panel → "🤖 Gemini AI" button

**Kya karta hai Gemini:**
- Story ko analyze karta hai (safe hai ya nahi)
- Crisis keywords detect karta hai (self-harm etc.)
- Hindi summary generate karta hai
- Approve/Reject recommendation deta hai
- Sentiment analyze karta hai

---

## 👑 Admin Panel Features

| Feature | Description |
|---------|-------------|
| Dashboard | Stats, recent submissions |
| Pending Review | Stories approve/reject karo |
| Crisis Flagged | Auto-detected crisis stories |
| AI Analyze | Gemini se individual story analyze |
| AI Screen All | Sab pending ko ek saath analyze |
| Audio Player | Admin mein bhi audio sun sako |
| Analytics | Charts, mood breakdown |
| Settings | Password, Gemini key, toggles |
| Export | JSON export |

**Default Password:** `sunozara123`

---

## 🎙️ Audio System

- Users apni awaaz mein story record karke upload kar sakte hain
- Formats: MP3, WAV, M4A, OGG, WebM
- Max size: 10MB
- Admin panel mein audio sun sakte ho
- Public site pe custom audio player hai

---

## 🔒 Privacy & Safety

- Koi naam collect nahi hota
- IP address store nahi hoti
- Crisis keywords auto-detect hote hain
- Helpline numbers auto-show hoti hain
- Admin approval ke bina kuch live nahi hota (default)

---

## 📡 API Endpoints

```
POST /api/auth/login          - Admin login
GET  /api/stories             - Public: approved stories
GET  /api/stats               - Public stats
POST /api/stories/submit      - Story + audio submit
POST /api/stories/{id}/heart  - Heart a story
GET  /api/admin/stories       - Admin: all stories
GET  /api/admin/stats         - Admin stats
PATCH /api/admin/stories/{id} - Update story status
DELETE /api/admin/stories/{id}- Delete story
POST /api/admin/stories/{id}/analyze - Gemini analysis
POST /api/admin/stories/approve-all  - Approve all pending
GET  /api/admin/settings      - Get settings
PATCH /api/admin/settings     - Update settings
GET  /api/admin/export        - Export all data
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Vanilla HTML/CSS/JS (no framework needed) |
| Backend | Python FastAPI |
| AI | Google Gemini Pro |
| Storage | JSON files (upgrade to PostgreSQL later) |
| Audio | Browser MediaRecorder API + FastAPI files |
| Auth | Token-based (localStorage for frontend) |

---

## 📈 Growth Plan

**Month 1:** Platform live karo, Instagram + YouTube shuru karo
**Month 2:** Audience grow karo, stories collect karo  
**Month 3:** YouTube monetization ke liye apply karo
**Month 4+:** Brand collabs, community features

---

💙 **Emergency:** iCall: 9152987821 | Vandrevala: 1860-2662-345
