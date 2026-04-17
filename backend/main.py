"""
SunoZara Backend — FastAPI
Run: pip install fastapi uvicorn python-multipart aiofiles google-generativeai passlib bcrypt python-jose
Then: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
import json, os, uuid, shutil, hashlib, time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import google.generativeai as genai

app = FastAPI(title="SunoZara API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Paths ──────────────────────────────────────────────
BASE = Path(__file__).parent
DATA_FILE = BASE / "data" / "stories.json"
USERS_FILE = BASE / "data" / "users.json"
SETTINGS_FILE = BASE / "data" / "settings.json"
AUDIO_DIR = BASE / "uploads" / "audio"
DATA_FILE.parent.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# ── Serve audio files ──────────────────────────────────
app.mount("/audio", StaticFiles(directory=str(AUDIO_DIR)), name="audio")

# ── Data helpers ───────────────────────────────────────
def read_json(path, default):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except: pass
    return default

def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def get_stories(): return read_json(DATA_FILE, [])
def save_stories(data): write_json(DATA_FILE, data)
def get_settings(): return read_json(SETTINGS_FILE, {
    "admin_password_hash": hashlib.sha256("sunozara123".encode()).hexdigest(),
    "gemini_api_key": "",
    "auto_publish": False,
    "ai_screen": True,
    "crisis_alert": True,
    "site_name": "SunoZara",
    "helpline": "iCall: 9152987821"
})
def save_settings(s): write_json(SETTINGS_FILE, s)

# Seed data
def seed():
    if not get_stories():
        save_stories([
            {"id": str(uuid.uuid4()), "mood": "lonely", "text": "Mujhe lagta tha sirf main hi aisa hoon jo ratko rota hoon bina kisi wajah ke. Aaj pata chala bahut saare log aisa karte hain.", "date": "2025-04-10", "status": "approved", "hearts": 124, "has_audio": False, "audio_url": None, "ai_analysis": None, "submitted_at": "2025-04-10T10:00:00"},
            {"id": str(uuid.uuid4()), "mood": "family", "text": "Ghar mein sab theek dikhta hai bahar se. Par andar — parents roz ladte hain, main kamre mein headphones lagake baitha rehta hoon.", "date": "2025-04-09", "status": "approved", "hearts": 89, "has_audio": False, "audio_url": None, "ai_analysis": None, "submitted_at": "2025-04-09T14:00:00"},
            {"id": str(uuid.uuid4()), "mood": "love", "text": "Usne mujhe block kar diya bina kuch bole. 2 saal ki relationship. Main abhi bhi samajh nahi pa raha kya hua.", "date": "2025-04-08", "status": "approved", "hearts": 201, "has_audio": False, "audio_url": None, "ai_analysis": None, "submitted_at": "2025-04-08T09:00:00"},
            {"id": str(uuid.uuid4()), "mood": "career", "text": "Engineering ki padhai chhod dena chahta hoon. Par parents ne itne sapne dekhe hain. Raat ko neend nahi aati.", "date": "2025-04-07", "status": "approved", "hearts": 312, "has_audio": False, "audio_url": None, "ai_analysis": None, "submitted_at": "2025-04-07T20:00:00"},
            {"id": str(uuid.uuid4()), "mood": "anxiety", "text": "Exams ke time pe mujhe bahut anxiety hoti hai. Haath kaanpte hain. Kisi ko bataya nahi kyunki sab kehte weak kyun hai.", "date": "2025-04-06", "status": "approved", "hearts": 156, "has_audio": False, "audio_url": None, "ai_analysis": None, "submitted_at": "2025-04-06T16:00:00"},
            {"id": str(uuid.uuid4()), "mood": "family", "text": "Meri maa aur papa ke beech sab theek nahi hai. Main beech mein hun aur kuch nahi kar sakta.", "date": "2025-04-12", "status": "pending", "hearts": 0, "has_audio": False, "audio_url": None, "ai_analysis": None, "submitted_at": "2025-04-12T08:00:00"},
            {"id": str(uuid.uuid4()), "mood": "lonely", "text": "College mein 2 saal ho gaye. Ek bhi dost nahi bana. Sab groups mein hain. Main akela canteen mein baitha rehta hoon.", "date": "2025-04-13", "status": "pending", "hearts": 0, "has_audio": False, "audio_url": None, "ai_analysis": None, "submitted_at": "2025-04-13T11:00:00"},
        ])

seed()

# ── Auth ───────────────────────────────────────────────
security = HTTPBearer(auto_error=False)
TOKENS: dict = {}  # token -> expiry

def create_token():
    tok = str(uuid.uuid4())
    TOKENS[tok] = time.time() + 86400  # 24h
    return tok

def verify_token(creds: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    if not creds: raise HTTPException(status_code=401, detail="Token required")
    tok = creds.credentials
    if tok not in TOKENS or TOKENS[tok] < time.time():
        raise HTTPException(status_code=401, detail="Token expired or invalid")
    return tok

# ── AUTH ROUTES ────────────────────────────────────────
@app.post("/api/auth/login")
async def login(body: dict):
    settings = get_settings()
    pw_hash = hashlib.sha256(body.get("password","").encode()).hexdigest()
    if pw_hash != settings.get("admin_password_hash"):
        raise HTTPException(status_code=401, detail="Wrong password")
    return {"token": create_token(), "message": "Login successful"}

@app.post("/api/auth/logout")
async def logout(tok: str = Depends(verify_token)):
    TOKENS.pop(tok, None)
    return {"message": "Logged out"}

# ── PUBLIC ROUTES ──────────────────────────────────────
@app.get("/api/stories")
async def public_stories():
    stories = [s for s in get_stories() if s.get("status") == "approved"]
    return {"stories": sorted(stories, key=lambda x: x.get("submitted_at",""), reverse=True), "total": len(stories)}

@app.get("/api/stats")
async def public_stats():
    stories = get_stories()
    approved = [s for s in stories if s.get("status") == "approved"]
    return {
        "total_stories": len(approved),
        "total_hearts": sum(s.get("hearts", 0) for s in approved),
        "moods": list(set(s["mood"] for s in approved))
    }

@app.post("/api/stories/submit")
async def submit_story(
    mood: str = Form(...),
    text: str = Form(...),
    consent: bool = Form(...),
    audio: Optional[UploadFile] = File(None)
):
    if not consent: raise HTTPException(400, "Consent required")
    if len(text.strip()) < 10: raise HTTPException(400, "Story too short")

    story_id = str(uuid.uuid4())
    audio_url = None
    has_audio = False

    if audio and audio.filename:
        ext = Path(audio.filename).suffix.lower()
        if ext not in [".mp3", ".wav", ".ogg", ".m4a", ".webm"]:
            raise HTTPException(400, "Only audio files allowed")
        filename = f"{story_id}{ext}"
        dest = AUDIO_DIR / filename
        with open(dest, "wb") as f:
            shutil.copyfileobj(audio.file, f)
        audio_url = f"/audio/{filename}"
        has_audio = True

    settings = get_settings()
    new_story = {
        "id": story_id,
        "mood": mood,
        "text": text.strip(),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "status": "approved" if settings.get("auto_publish") else "pending",
        "hearts": 0,
        "has_audio": has_audio,
        "audio_url": audio_url,
        "ai_analysis": None,
        "submitted_at": datetime.now().isoformat(),
        "crisis_flag": False,
    }

    # Auto AI screen if enabled
    if settings.get("ai_screen") and settings.get("gemini_api_key"):
        try:
            analysis = await run_gemini_analysis(text, settings["gemini_api_key"])
            new_story["ai_analysis"] = analysis
            if analysis.get("crisis"):
                new_story["crisis_flag"] = True
                new_story["status"] = "flagged"
        except: pass

    stories = get_stories()
    stories.append(new_story)
    save_stories(stories)
    return {"message": "Story received!", "id": story_id, "status": new_story["status"]}

@app.post("/api/stories/{story_id}/heart")
async def add_heart(story_id: str):
    stories = get_stories()
    for s in stories:
        if s["id"] == story_id:
            s["hearts"] = s.get("hearts", 0) + 1
            save_stories(stories)
            return {"hearts": s["hearts"]}
    raise HTTPException(404, "Story not found")

# ── ADMIN ROUTES ───────────────────────────────────────
@app.get("/api/admin/stories")
async def admin_stories(
    status_filter: str = "all",
    _: str = Depends(verify_token)
):
    stories = get_stories()
    if status_filter != "all":
        stories = [s for s in stories if s.get("status") == status_filter]
    return {"stories": sorted(stories, key=lambda x: x.get("submitted_at",""), reverse=True), "total": len(stories)}

@app.get("/api/admin/stats")
async def admin_stats(_: str = Depends(verify_token)):
    stories = get_stories()
    approved = [s for s in stories if s.get("status") == "approved"]
    pending  = [s for s in stories if s.get("status") == "pending"]
    rejected = [s for s in stories if s.get("status") == "rejected"]
    flagged  = [s for s in stories if s.get("status") == "flagged"]
    mood_counts = {}
    for s in stories:
        mood_counts[s["mood"]] = mood_counts.get(s["mood"], 0) + 1
    return {
        "total": len(stories), "approved": len(approved),
        "pending": len(pending), "rejected": len(rejected),
        "flagged": len(flagged),
        "total_hearts": sum(s.get("hearts",0) for s in approved),
        "mood_breakdown": mood_counts,
        "audio_count": sum(1 for s in stories if s.get("has_audio")),
    }

@app.patch("/api/admin/stories/{story_id}")
async def update_story(story_id: str, body: dict, _: str = Depends(verify_token)):
    stories = get_stories()
    for s in stories:
        if s["id"] == story_id:
            if "status" in body: s["status"] = body["status"]
            if "hearts" in body: s["hearts"] = body["hearts"]
            save_stories(stories)
            return s
    raise HTTPException(404, "Story not found")

@app.delete("/api/admin/stories/{story_id}")
async def delete_story(story_id: str, _: str = Depends(verify_token)):
    stories = get_stories()
    story = next((s for s in stories if s["id"] == story_id), None)
    if not story: raise HTTPException(404, "Story not found")
    # Delete audio if exists
    if story.get("audio_url"):
        try: (BASE / story["audio_url"].lstrip("/")).unlink()
        except: pass
    save_stories([s for s in stories if s["id"] != story_id])
    return {"message": "Deleted"}

@app.post("/api/admin/stories/{story_id}/analyze")
async def analyze_story(story_id: str, _: str = Depends(verify_token)):
    settings = get_settings()
    if not settings.get("gemini_api_key"):
        raise HTTPException(400, "Gemini API key not configured")
    stories = get_stories()
    story = next((s for s in stories if s["id"] == story_id), None)
    if not story: raise HTTPException(404, "Story not found")
    analysis = await run_gemini_analysis(story["text"], settings["gemini_api_key"])
    story["ai_analysis"] = analysis
    if analysis.get("crisis"): story["crisis_flag"] = True
    save_stories(stories)
    return {"analysis": analysis}

@app.post("/api/admin/stories/approve-all")
async def approve_all(_: str = Depends(verify_token)):
    stories = get_stories()
    count = 0
    for s in stories:
        if s.get("status") == "pending":
            s["status"] = "approved"; count += 1
    save_stories(stories)
    return {"approved": count}

@app.get("/api/admin/settings")
async def get_settings_route(_: str = Depends(verify_token)):
    s = get_settings()
    safe = {k: v for k, v in s.items() if k not in ["admin_password_hash", "gemini_api_key"]}
    safe["has_gemini_key"] = bool(s.get("gemini_api_key"))
    return safe

@app.patch("/api/admin/settings")
async def update_settings(body: dict, _: str = Depends(verify_token)):
    s = get_settings()
    if "new_password" in body:
        s["admin_password_hash"] = hashlib.sha256(body["new_password"].encode()).hexdigest()
    if "gemini_api_key" in body:
        s["gemini_api_key"] = body["gemini_api_key"]
    for key in ["auto_publish", "ai_screen", "crisis_alert", "site_name", "helpline"]:
        if key in body: s[key] = body[key]
    save_settings(s)
    return {"message": "Settings updated"}

@app.get("/api/admin/export")
async def export_data(_: str = Depends(verify_token)):
    return {"stories": get_stories(), "exported_at": datetime.now().isoformat()}

# ── GEMINI AI ──────────────────────────────────────────
async def run_gemini_analysis(text: str, api_key: str) -> dict:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-pro")
    prompt = f"""You are a compassionate content moderator for SunoZara, an anonymous Indian safe space platform.

Analyze this story submission:
"{text}"

Return ONLY valid JSON (no markdown, no explanation):
{{
  "safe": true/false,
  "crisis": true/false,
  "summary_hi": "2 sentence Hindi summary of the main emotion",
  "summary_en": "2 sentence English summary",
  "category": "one word",
  "sentiment": "positive/negative/mixed/neutral",
  "recommendation": "approve/reject/review",
  "reason": "brief English reason",
  "support_needed": true/false,
  "keywords": ["word1","word2"],
  "tone": "sad/angry/hopeful/confused/relieved"
}}

Crisis = any mention of suicide, self-harm, immediate danger. Safe = appropriate for public anonymous posting."""

    resp = model.generate_content(prompt)
    raw = resp.text.strip().replace("```json","").replace("```","").strip()
    return json.loads(raw)

@app.get("/")
async def root():
    return {"message": "SunoZara API is running!", "docs": "/docs"}
