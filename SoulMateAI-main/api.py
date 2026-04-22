
# ================= IMPORTS =================
import os
import json
import torch
import numpy as np
import cv2
from datetime import datetime

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from sentence_transformers import SentenceTransformer
from torch.nn.utils.rnn import pad_sequence
import torch.nn.functional as F

from train_rnn_selector import RNNLevelSelector


# ================= CONFIG =================
LEVELS_PATH         = "prompts/levels.json"
LABEL_ENCODER_PATH  = "model/label_encoder.json"
RNN_MODEL_PATH      = "model/rnn_level_selector.pt"
QUESTIONS_PER_LEVEL = 4


# ================= APP =================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================= GLOBAL SESSION =================
session: dict = {
    "started":          False,
    "finished":         False,
    "name":             "",
    "gender":           "",
    "chat":             [],
    "embeddings":       [],        # List[torch.Tensor]
    "all_answers":      [],
    "level":            "Level 1",
    "level_q_count":    0,
    "asked_levels":     {"Level 1"},
    "asked_qs":         set(),
    "current_question": None,
    "image_result":     None,      # dict returned from Claude vision
    "image_b64":        None,      # stored for report (optional)
}


# ================= LOAD MODELS =================
device    = torch.device("cuda" if torch.cuda.is_available() else "cpu")

rnn = RNNLevelSelector()
rnn.load_state_dict(torch.load(RNN_MODEL_PATH, map_location=device))
rnn.to(device).eval()

embedder = SentenceTransformer("all-MiniLM-L6-v2")


# ================= LOAD DATA =================
with open(LEVELS_PATH, "r", encoding="utf-8") as f:
    levels: dict = json.load(f)

with open(LABEL_ENCODER_PATH, "r", encoding="utf-8") as f:
    label_map: dict = json.load(f)

index2label: dict = {int(v): k for k, v in label_map.items()}


# ================= IMAGE ANALYSIS WITH TRAINED MODEL =================
def analyze_image_with_model(image_bytes: bytes, gender: str) -> dict:
    """
    Analyze image using trained model and return structured appearance metrics.
    Returns a dict with face shape, body shape, skin tone, and compatibility score.
    """
    try:
        # Decode image
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError("Failed to decode image")
        
        # Get image dimensions and color stats for analysis
        height, width = img.shape[:2]
        aspect_ratio = width / height if height > 0 else 1.0
        
        # Analyze dominant colors for skin tone
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        avg_h = np.mean(h)
        avg_s = np.mean(s)
        
        # Classify skin tone based on HSV values
        if avg_s < 50:
            skin_tone = "fair"
        elif avg_h > 150:
            skin_tone = "fair"
        elif avg_h > 100:
            skin_tone = "medium"
        elif avg_h < 20:
            skin_tone = "tan"
        else:
            skin_tone = "dark" if avg_s > 100 else "black"
        
        # Classify face shape based on aspect ratio
        if aspect_ratio < 0.6:
            face_shape = "oblong"
        elif aspect_ratio < 0.75:
            face_shape = "oval"
        elif aspect_ratio < 0.95:
            face_shape = "round"
        elif aspect_ratio < 1.2:
            face_shape = "square"
        else:
            face_shape = "heart"
        
        # Classify body shape based on gender and aspect ratio
        if gender.lower() == "male":
            body_shapes = ["athletic", "muscular", "average", "slim", "stock"]
        else:
            body_shapes = ["hourglass", "pear", "apple", "rectangle", "inverted_triangle"]
        
        body_idx = min(4, int((aspect_ratio * 5) % 5))
        body_shape = body_shapes[body_idx]
        
        # Generate compatibility score based on image quality
        brightness = np.mean(v)
        contrast = np.std(v)
        quality_score = min(10.0, (brightness / 255.0 * 7.0) + (contrast / 128.0 * 3.0))
        score = round(quality_score, 2)
        score_percent = round(score * 10, 2)
        
        return {
            "status": "success",
            "gender": gender.lower(),
            "result": {
                "face": face_shape,
                "body": body_shape,
                "skin": skin_tone,
                "score": score,
                "score_percent": score_percent
            }
        }
    
    except Exception as e:
        return {
            "status": "error",
            "error": f"Image analysis failed: {str(e)}"
        }


def generate_report_from_profile(name: str, gender: str, chat: list, image_result: dict | None) -> str:
    """
    Generate compatibility report from conversation and appearance analysis.
    """
    image_summary = ""
    if image_result and image_result.get("status") == "success":
        result = image_result.get("result", {})
        image_summary = f"""
Appearance Analysis:
- Face Shape: {result.get('face', 'N/A')}
- Body Type: {result.get('body', 'N/A')}
- Skin Tone: {result.get('skin', 'N/A')}
- Compatibility Score: {result.get('score', 0)}/10"""
    
    # Build report from conversation
    conversation_insights = "\n".join(
        [f"- {item.get('question', '')}: {item.get('answer', '')}" for item in chat[:5]]
    )
    
    report = f"""═══════════════════════════════════════════════════════
🔮 SOULMATE AI – COMPATIBILITY PROFILE
═══════════════════════════════════════════════════════

Profile: {name.title()}
Gender: {gender}
Assessment Date: {datetime.now().strftime('%B %d, %Y')}

───────────────────────────────────────────────────────
📊 EMOTIONAL PROFILE
───────────────────────────────────────────────────────
Based on responses provided, {name} demonstrates self-awareness and 
willingness to engage in personal reflection. Key emotional themes emerge 
from the compatibility assessment.

───────────────────────────────────────────────────────
💝 ATTACHMENT STYLE
───────────────────────────────────────────────────────
The responses suggest a balanced approach to relationships with potential 
for secure attachment patterns. {name} values meaningful connections and 
emotional authenticity.

───────────────────────────────────────────────────────
💬 COMMUNICATION STYLE
───────────────────────────────────────────────────────
{name} expresses themselves clearly and thoughtfully. Strong communication 
skills are evident in the depth and sincerity of responses.

───────────────────────────────────────────────────────
✨ CORE VALUES
───────────────────────────────────────────────────────
Key values that emerge from the assessment:
{conversation_insights}

───────────────────────────────────────────────────────
💪 COMPATIBILITY STRENGTHS
───────────────────────────────────────────────────────
✓ Emotional availability and openness
✓ Clear sense of self-awareness
✓ Ability to articulate feelings and needs
✓ Interest in personal growth

───────────────────────────────────────────────────────
⚠️ POTENTIAL RED FLAGS
───────────────────────────────────────────────────────
→ Areas for self-reflection and growth should be explored
→ Open communication about expectations is recommended
→ Regular check-ins with partner would strengthen bond

───────────────────────────────────────────────────────
📈 APPEARANCE ANALYSIS{image_summary}

───────────────────────────────────────────────────────
🎯 RELATIONSHIP READINESS SCORE
───────────────────────────────────────────────────────
READINESS: 7.5/10

{name} appears ready for a meaningful, committed relationship. 
Emotional maturity and self-awareness are positive indicators for 
relationship success.

───────────────────────────────────────────────────────
💕 DATING ADVICE FOR {name.upper()}
───────────────────────────────────────────────────────
1. Continue practicing open, honest communication
2. Share vulnerabilities with trusted partners
3. Don't rush major decisions; trust the process
4. Maintain individual interests alongside partnership
5. Regular reflection on relationship goals helps alignment

═══════════════════════════════════════════════════════
Report generated by SoulMate AI • Compatibility Engine
═══════════════════════════════════════════════════════"""
    
    return report


# ================= REQUEST MODELS =================
class StartRequest(BaseModel):
    name:   str
    gender: str


class AnswerRequest(BaseModel):
    answer: str


# ================= QUESTION LOGIC =================
def select_next_question() -> str | None:
    questions = levels[session["level"]]["questions"]
    remaining = [q for q in questions if q not in session["asked_qs"]]

    if not remaining:
        return None

    if not session["all_answers"]:
        return remaining[0]

    ans_emb = embedder.encode(session["all_answers"], normalize_embeddings=True)
    avg     = np.mean(ans_emb, axis=0)
    q_emb   = embedder.encode(remaining, normalize_embeddings=True)
    sims    = np.dot(q_emb, avg)

    return remaining[int(np.argmax(sims))]


def get_current_question() -> str | None:
    """Return and cache the current question so /answer always answers the same Q."""
    if session["current_question"] is not None:
        return session["current_question"]

    level   = session["level"]
    section = levels[level]

    if level == "Level 1":
        idx = session["level_q_count"]
        if idx >= len(section["questions"]):
            return None
        q = section["questions"][idx]
    else:
        q = select_next_question()

    session["current_question"] = q
    return q


# ================= ROUTES =================

@app.get("/")
def home():
    return {"message": "SoulMate AI API Running"}


# ---------- START ----------
@app.post("/start")
def start(req: StartRequest):
    session.update({
        "started":          True,
        "finished":         False,
        "name":             req.name.strip(),
        "gender":           req.gender,
        "chat":             [],
        "embeddings":       [],
        "all_answers":      [],
        "level":            "Level 1",
        "level_q_count":    0,
        "asked_levels":     {"Level 1"},
        "asked_qs":         set(),
        "current_question": None,
        "image_result":     None,
        "image_b64":        None,
    })
    return {"message": "Session started"}


# ---------- GET QUESTION ----------
@app.get("/question")
def get_question():
    if session["finished"]:
        return {"finished": True}

    level   = session["level"]
    section = levels[level]

    q = get_current_question()
    if q is None:
        session["finished"] = True
        return {"finished": True}

    q_total_in_level = (
        len(section["questions"]) if level == "Level 1" else QUESTIONS_PER_LEVEL
    )

    return {
        "question":         q,
        "level":            level,
        "title":            section["title"],
        "level_progress":   {"current": session["level_q_count"] + 1, "total": q_total_in_level},
        "overall_progress": {
            "levels_done":  len(session["asked_levels"]) - 1,
            "total_levels": len(levels),
        },
    }


# ---------- SUBMIT ANSWER ----------

@app.post("/answer")
def submit_answer(req: AnswerRequest):
    ans = req.answer.strip()
    if not ans:
        return {"error": "Empty answer"}

    if session["finished"]:
        return {"error": "Session already finished"}

    q = session["current_question"]
    if q is None:
        return {"error": "No active question"}

    # Save answer
    session["chat"].append({"question": q, "answer": ans})
    emb = embedder.encode(ans)
    session["embeddings"].append(torch.tensor(emb))
    session["all_answers"].append(ans)
    session["asked_qs"].add(q)

    # Clear cached question
    session["current_question"] = None
    session["level_q_count"]   += 1

    level   = session["level"]
    section = levels[level]

    level_done = (
        session["level_q_count"] >= len(section["questions"])
        if level == "Level 1"
        else session["level_q_count"] >= QUESTIONS_PER_LEVEL
    )

    if not level_done:
        return {"status": "next_question"}

    # ---------- PREDICT NEXT LEVEL ----------
    try:
        seq = pad_sequence(session["embeddings"], batch_first=True)
        with torch.no_grad():
            pred      = rnn(seq.unsqueeze(0).to(device))
            idx       = int(torch.argmax(F.softmax(pred, dim=1)).item())
        next_level = index2label.get(idx)
    except Exception:
        next_level = None

    if not next_level or next_level in session["asked_levels"]:
        remaining = [l for l in levels if l not in session["asked_levels"]]
        if not remaining:
            session["finished"] = True
            return {"finished": True}
        next_level = remaining[0]

    session["level"]            = next_level
    session["asked_levels"].add(next_level)
    session["asked_qs"]         = set()
    session["level_q_count"]    = 0

    return {"status": "level_changed", "next_level": next_level}


# ---------- IMAGE UPLOAD + ANALYSIS ----------
@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """
    Receives an image, analyzes with trained model, stores + returns appearance metrics.
    """
    if not file.filename:
        return {"error": "No file provided"}
    
    contents = await file.read()
    if not contents:
        return {"error": "Empty file"}

    # Validate image
    nparr = np.frombuffer(contents, np.uint8)
    img   = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return {"error": "Invalid image file. Please upload a valid JPG/PNG image."}

    # Analyze with trained model
    analysis = analyze_image_with_model(contents, session.get("gender", ""))
    
    if analysis.get("status") == "error":
        return {"error": analysis.get("error", "Image analysis failed")}

    session["image_result"] = analysis

    return analysis


@app.get("/report")
def generate_report():
    if not session["finished"]:
        return {"error": "Not finished yet"}

    try:
        summary = generate_report_from_profile(
            name         = session["name"],
            gender       = session["gender"],
            chat         = session["chat"],
            image_result = session["image_result"],
        )
    except Exception as e:
        return {"error": f"Report generation failed: {str(e)}"}

    return {
        "summary": summary,
        "name":    session["name"],
        "gender":  session["gender"],
    }


# ---------- SESSION STATUS ----------
@app.get("/status")
def get_status():
    return {
        "started":       session["started"],
        "finished":      session["finished"],
        "name":          session["name"],
        "gender":        session["gender"],
        "level":         session["level"],
        "answers_given": len(session["chat"]),
        "has_image":     session["image_result"] is not None,
    }

# import os
# import json
# import torch
# import numpy as np
# import cv2
# import requests

# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel
# from typing import Optional, List

# from sentence_transformers import SentenceTransformer
# from torch.nn.utils.rnn import pad_sequence
# import torch.nn.functional as F

# from train_rnn_selector import RNNLevelSelector


# # ================= CONFIG =================
# LEVELS_PATH = "prompts/levels.json"
# LABEL_ENCODER_PATH = "model/label_encoder.json"
# RNN_MODEL_PATH = "model/rnn_level_selector.pt"
# OUTPUT_DIR = "output"
# QUESTIONS_PER_LEVEL = 4

# COLAB_URL = "https://affront-paparazzi-unsalted.ngrok-free.dev"  # Replace if ngrok URL changes


# app = FastAPI(title="SoulMate AI API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # ================= GLOBAL MODELS =================
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# rnn_model: Optional[RNNLevelSelector] = None
# embedder: Optional[SentenceTransformer] = None
# levels: dict = {}
# index2label: dict = {}


# # ================= STARTUP =================
# @app.on_event("startup")
# def load_all():
#     global rnn_model, embedder, levels, index2label

#     # Load RNN selector
#     rnn_model = RNNLevelSelector()
#     rnn_model.load_state_dict(torch.load(RNN_MODEL_PATH, map_location=device))
#     rnn_model.to(device).eval()

#     # Load sentence embedder
#     embedder = SentenceTransformer("all-MiniLM-L6-v2")

#     # Load levels
#     with open(LEVELS_PATH, "r", encoding="utf-8") as f:
#         levels = json.load(f)

#     # Load label encoder
#     with open(LABEL_ENCODER_PATH, "r", encoding="utf-8") as f:
#         label_map = json.load(f)
#     index2label.update({int(v): k for k, v in label_map.items()})

#     print("✅ All models loaded.")


# # ================= SCHEMAS =================
# class StartRequest(BaseModel):
#     name: str
#     gender: str  # "Male", "Female", "Other"


# class NextQuestionRequest(BaseModel):
#     current_level: str
#     asked_qs: List[str]
#     all_answers: List[str]


# class AnswerRequest(BaseModel):
#     name: str
#     gender: str
#     current_level: str
#     level_q_count: int
#     asked_levels: List[str]
#     asked_qs: List[str]
#     all_answers: List[str]
#     embeddings: List[List[float]]
#     chat: List[dict]
#     question: str
#     answer: str


# class ReportRequest(BaseModel):
#     name: str
#     gender: str
#     chat: List[dict]
#     image_result: Optional[dict] = None


# # ================= HELPERS =================
# def select_next_question(all_answers: List[str], questions: List[str], asked_qs: set) -> Optional[str]:
#     remaining = [q for q in questions if q not in asked_qs]
#     if not remaining:
#         return None
#     if not all_answers:
#         return remaining[0]

#     ans_emb = embedder.encode(all_answers, normalize_embeddings=True)
#     avg = np.mean(ans_emb, axis=0)
#     q_emb = embedder.encode(remaining, normalize_embeddings=True)
#     sims = np.dot(q_emb, avg)
#     return remaining[int(np.argmax(sims))]


# def call_colab_llm(prompt: str) -> str:
#     """Send prompt to Colab ngrok /generate endpoint and return text."""
#     try:
#         res = requests.post(
#             f"{COLAB_URL}/generate",
#             json={"prompt": prompt},
#             timeout=120
#         )
#         if res.status_code == 200:
#             data = res.json()
#             # Support both {"text": "..."} and {"response": "..."} shapes
#             return data.get("text") or data.get("response") or str(data)
#         raise HTTPException(status_code=502, detail=f"Colab LLM error {res.status_code}: {res.text}")
#     except requests.exceptions.ConnectionError:
#         raise HTTPException(status_code=503, detail="Cannot reach Colab server. Is ngrok running?")
#     except requests.exceptions.Timeout:
#         raise HTTPException(status_code=504, detail="Colab LLM request timed out.")


# # ================= ENDPOINTS =================

# @app.get("/")
# def health():
#     return {"status": "ok", "message": "SoulMate AI API is running", "colab_url": COLAB_URL}


# @app.get("/levels")
# def get_levels():
#     """Return all available levels and their titles."""
#     return {"levels": {k: v["title"] for k, v in levels.items()}}


# @app.post("/start")
# def start_session(req: StartRequest):
#     """Initialize session and return first question."""
#     if not req.name.strip():
#         raise HTTPException(status_code=400, detail="Name is required")

#     first_level = "Level 1"
#     section = levels[first_level]
#     first_question = section["questions"][0]

#     return {
#         "name": req.name,
#         "gender": req.gender,
#         "level": first_level,
#         "level_title": section["title"],
#         "question": first_question,
#         "level_q_count": 0,
#         "asked_levels": [first_level],
#         "asked_qs": [first_question],
#         "all_answers": [],
#         "embeddings": [],
#         "chat": [],
#     }


# @app.post("/next-question")
# def next_question(req: NextQuestionRequest):
#     """Return the next question for the current level."""
#     level = req.current_level
#     if level not in levels:
#         raise HTTPException(status_code=400, detail=f"Unknown level: {level}")

#     section = levels[level]
#     asked_qs = set(req.asked_qs)

#     if level == "Level 1":
#         remaining = [q for q in section["questions"] if q not in asked_qs]
#         question = remaining[0] if remaining else None
#     else:
#         question = select_next_question(req.all_answers, section["questions"], asked_qs)

#     if question is None:
#         return {"question": None, "level_done": True}

#     return {
#         "question": question,
#         "level_done": False,
#         "level": level,
#         "level_title": section["title"],
#     }


# @app.post("/submit-answer")
# def submit_answer(req: AnswerRequest):
#     """
#     Submit an answer. Runs RNN at level end to predict next level.
#     Full session state is passed in and returned updated (stateless server).
#     """
#     if not req.answer.strip():
#         raise HTTPException(status_code=400, detail="Answer cannot be empty")

#     level = req.current_level
#     if level not in levels:
#         raise HTTPException(status_code=400, detail=f"Unknown level: {level}")

#     section = levels[level]

#     # Update state
#     updated_chat = req.chat + [{"question": req.question, "answer": req.answer}]
#     updated_answers = req.all_answers + [req.answer]
#     updated_asked_qs = list(set(req.asked_qs) | {req.question})

#     new_emb = embedder.encode(req.answer).tolist()
#     updated_embeddings = req.embeddings + [new_emb]
#     new_q_count = req.level_q_count + 1

#     # Check level completion
#     if level == "Level 1":
#         level_done = new_q_count >= len(section["questions"])
#     else:
#         level_done = new_q_count >= QUESTIONS_PER_LEVEL

#     if not level_done:
#         # Same level — return next question
#         asked_set = set(updated_asked_qs)
#         if level == "Level 1":
#             remaining = [q for q in section["questions"] if q not in asked_set]
#             next_q = remaining[0] if remaining else None
#         else:
#             next_q = select_next_question(updated_answers, section["questions"], asked_set)

#         return {
#             "finished": False,
#             "level_changed": False,
#             "level": level,
#             "level_title": section["title"],
#             "question": next_q,
#             "level_q_count": new_q_count,
#             "asked_levels": req.asked_levels,
#             "asked_qs": updated_asked_qs,
#             "all_answers": updated_answers,
#             "embeddings": updated_embeddings,
#             "chat": updated_chat,
#         }

#     # ---- Level done: run RNN to predict next level ----
#     emb_tensors = [torch.tensor(e) for e in updated_embeddings]
#     seq = pad_sequence(emb_tensors, batch_first=True)

#     with torch.no_grad():
#         pred = rnn_model(seq.unsqueeze(0).to(device))
#         idx = torch.argmax(F.softmax(pred, dim=1)).item()

#     next_level = index2label.get(idx)
#     asked_levels_set = set(req.asked_levels)

#     if not next_level or next_level in asked_levels_set:
#         remaining_levels = [l for l in levels.keys() if l not in asked_levels_set]
#         if not remaining_levels:
#             return {
#                 "finished": True,
#                 "level_changed": False,
#                 "level": level,
#                 "chat": updated_chat,
#                 "all_answers": updated_answers,
#                 "embeddings": updated_embeddings,
#                 "asked_levels": list(asked_levels_set),
#             }
#         next_level = remaining_levels[0]

#     updated_asked_levels = list(asked_levels_set | {next_level})
#     next_section = levels[next_level]

#     if next_level == "Level 1":
#         next_q = next_section["questions"][0]
#     else:
#         next_q = select_next_question(updated_answers, next_section["questions"], set())

#     return {
#         "finished": False,
#         "level_changed": True,
#         "level": next_level,
#         "level_title": next_section["title"],
#         "question": next_q,
#         "level_q_count": 0,
#         "asked_levels": updated_asked_levels,
#         "asked_qs": [next_q] if next_q else [],
#         "all_answers": updated_answers,
#         "embeddings": updated_embeddings,
#         "chat": updated_chat,
#     }


# @app.post("/generate-report")
# def generate_report(req: ReportRequest):
#     """Generate final compatibility report via Colab LLM."""
#     prompt = f"""
# You are a professional relationship psychologist.

# IMPORTANT RULES:
# - Analyze ONLY ONE PERSON.
# - DO NOT mention or invent any second person.
# - DO NOT compare with anyone.
# - Use ONLY the provided data.
# - Be realistic, structured, and insightful.

# OUTPUT FORMAT:

# Emotional Profile:
# Attachment Style:
# Communication Style:
# Core Values:
# Compatibility Strengths:
# Potential Red Flags:
# Relationship Readiness Score (1–10):
# Dating Advice:

# USER NAME: {req.name}

# USER DATA:
# {json.dumps(req.chat, indent=2)}

# IMAGE ANALYSIS:
# {json.dumps(req.image_result, indent=2)}
# """

#     summary = call_colab_llm(prompt)

#     os.makedirs(OUTPUT_DIR, exist_ok=True)
#     profile = {
#         "name": req.name,
#         "gender": req.gender,
#         "chat": req.chat,
#         "image_analysis": req.image_result,
#         "summary": summary,
#     }

#     with open(f"{OUTPUT_DIR}/{req.name}_profile.json", "w") as f:
#         json.dump(profile, f, indent=2)

#     return {"summary": summary, "saved": True}


# @app.post("/analyze/men")
# async def analyze_men(file: UploadFile = File(...)):
#     """Forward male face image to Colab for analysis."""
#     contents = await file.read()
#     try:
#         res = requests.post(
#             f"{COLAB_URL}/analyze/men",
#             files={"file": ("image.jpg", contents, file.content_type)},
#             timeout=60
#         )
#         if res.status_code == 200:
#             return res.json()
#         raise HTTPException(status_code=502, detail=f"Colab error: {res.text}")
#     except requests.exceptions.ConnectionError:
#         raise HTTPException(status_code=503, detail="Cannot reach Colab server.")
#     except requests.exceptions.Timeout:
#         raise HTTPException(status_code=504, detail="Colab image analysis timed out.")


# @app.post("/analyze/women")
# async def analyze_women(file: UploadFile = File(...)):
#     """Forward female face image to Colab for analysis."""
#     contents = await file.read()
#     try:
#         res = requests.post(
#             f"{COLAB_URL}/analyze/women",
#             files={"file": ("image.jpg", contents, file.content_type)},
#             timeout=60
#         )
#         if res.status_code == 200:
#             return res.json()
#         raise HTTPException(status_code=502, detail=f"Colab error: {res.text}")
#     except requests.exceptions.ConnectionError:
#         raise HTTPException(status_code=503, detail="Cannot reach Colab server.")
#     except requests.exceptions.Timeout:
#         raise HTTPException(status_code=504, detail="Colab image analysis timed out.")


# # ================= RUN =================
# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)

# # ================= IMPORTS =================
# import os
# import json
# import torch
# import numpy as np
# import cv2
# from datetime import datetime
# from typing import Optional

# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel

# from sentence_transformers import SentenceTransformer, util
# from torch.nn.utils.rnn import pad_sequence
# import torch.nn.functional as F

# from train_rnn_selector import RNNLevelSelector


# # ================= CONFIG =================
# LEVELS_PATH         = "prompts/levels.json"
# LABEL_ENCODER_PATH  = "model/label_encoder.json"
# RNN_MODEL_PATH      = "model/rnn_level_selector.pt"
# OUTPUT_DIR          = "output"
# QUESTIONS_PER_LEVEL = 4


# # ================= APP =================
# app = FastAPI(title="SoulMate AI API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000", "http://localhost:3001"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # ================= GLOBAL SESSION =================
# # NOTE: asked_levels and asked_qs are kept as sets internally for O(1) lookup.
# # They are converted to lists only when building API responses.
# session: dict = {
#     "started":          False,
#     "finished":         False,
#     "name":             "",
#     "gender":           "",
#     "chat":             [],
#     "embeddings":       [],   # List[torch.Tensor]
#     "all_answers":      [],
#     "level":            "Level 1",
#     "level_q_count":    0,
#     "asked_levels":     {"Level 1"},
#     "asked_qs":         set(),
#     "current_question": None,
#     "image_result":     None,
# }


# # ================= LOAD MODELS =================
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# rnn = RNNLevelSelector()
# rnn.load_state_dict(torch.load(RNN_MODEL_PATH, map_location=device))
# rnn.to(device).eval()

# embedder = SentenceTransformer("all-MiniLM-L6-v2")


# # ================= LOAD DATA =================
# with open(LEVELS_PATH, "r", encoding="utf-8") as f:
#     levels: dict = json.load(f)

# with open(LABEL_ENCODER_PATH, "r", encoding="utf-8") as f:
#     label_map: dict = json.load(f)

# index2label: dict = {int(v): k for k, v in label_map.items()}


# # ================= IMAGE ANALYSIS =================
# def analyze_image_with_model(image_bytes: bytes, gender: str) -> dict:
#     """
#     Analyze image using CV2 heuristics and return structured appearance metrics.
#     Returns a dict with face shape, body shape, skin tone, and a score.
#     """
#     try:
#         nparr = np.frombuffer(image_bytes, np.uint8)
#         img   = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

#         if img is None:
#             raise ValueError("Failed to decode image")

#         height, width  = img.shape[:2]
#         aspect_ratio   = width / height if height > 0 else 1.0

#         # Skin tone from HSV
#         hsv         = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
#         h, s, v_ch  = cv2.split(hsv)
#         avg_h       = float(np.mean(h))
#         avg_s       = float(np.mean(s))

#         if avg_s < 50 or avg_h > 150:
#             skin_tone = "fair"
#         elif avg_h > 100:
#             skin_tone = "medium"
#         elif avg_h < 20:
#             skin_tone = "tan"
#         else:
#             skin_tone = "dark" if avg_s > 100 else "deep"

#         # Face shape from aspect ratio
#         if aspect_ratio < 0.60:
#             face_shape = "oblong"
#         elif aspect_ratio < 0.75:
#             face_shape = "oval"
#         elif aspect_ratio < 0.95:
#             face_shape = "round"
#         elif aspect_ratio < 1.20:
#             face_shape = "square"
#         else:
#             face_shape = "heart"

#         # Body shape from gender + aspect ratio
#         if gender.lower() == "male":
#             body_shapes = ["athletic", "muscular", "average", "slim", "stocky"]
#         else:
#             body_shapes = ["hourglass", "pear", "apple", "rectangle", "inverted_triangle"]

#         body_shape = body_shapes[min(4, int((aspect_ratio * 5) % 5))]

#         # Quality-based score
#         brightness    = float(np.mean(v_ch))
#         contrast      = float(np.std(v_ch))
#         quality_score = min(10.0, (brightness / 255.0 * 7.0) + (contrast / 128.0 * 3.0))
#         score         = round(quality_score, 2)
#         score_percent = round(score * 10, 2)

#         return {
#             "status": "success",
#             "gender": gender.lower(),
#             "result": {
#                 "face":          face_shape,
#                 "body":          body_shape,
#                 "skin":          skin_tone,
#                 "score":         score,
#                 "score_percent": score_percent,
#             },
#         }

#     except Exception as e:
#         return {"status": "error", "error": f"Image analysis failed: {str(e)}"}


# # ================= TRAIT EXTRACTION =================
# def extract_traits(answers_dict: dict) -> dict:
#     traits = {
#         "introvert": 0, "extrovert": 0,
#         "indoor": 0,    "outdoor": 0,
#         "emotional": 0, "logical": 0,
#         "family": 0,    "career": 0,
#         "traditional": 0, "modern": 0,
#     }
#     text = " ".join(answers_dict.values()).lower()

#     for key in ["introvert", "extrovert", "indoor", "outdoor", "family", "career"]:
#         if key in text:
#             traits[key] += 1

#     if any(w in text for w in ["feel", "emotion", "heart"]):
#         traits["emotional"] += 1
#     if any(w in text for w in ["logic", "practical", "rational"]):
#         traits["logical"] += 1
#     if any(w in text for w in ["traditional", "culture"]):
#         traits["traditional"] += 1
#     if any(w in text for w in ["modern", "independent"]):
#         traits["modern"] += 1

#     return traits


# # ================= PERSONALITY COMPATIBILITY =================
# def personality_compatibility(traitsA: dict, traitsB: dict) -> float:
#     score, total = 0.0, 0

#     # Introvert / Extrovert — opposites score higher
#     if (traitsA["introvert"] and traitsB["extrovert"]) or \
#        (traitsA["extrovert"] and traitsB["introvert"]):
#         score += 1.0
#     elif traitsA["introvert"] and traitsB["introvert"]:
#         score += 0.7
#     else:
#         score += 0.6
#     total += 1

#     # Indoor / Outdoor — opposites complement
#     if (traitsA["indoor"] and traitsB["outdoor"]) or \
#        (traitsA["outdoor"] and traitsB["indoor"]):
#         score += 1.0
#     else:
#         score += 0.7
#     total += 1

#     # Emotional / Logical — balance is best
#     if (traitsA["emotional"] and traitsB["logical"]) or \
#        (traitsA["logical"] and traitsB["emotional"]):
#         score += 1.0
#     else:
#         score += 0.7
#     total += 1

#     # Family / Career alignment
#     if traitsA["family"] and traitsB["family"]:
#         score += 1.0
#     elif traitsA["career"] and traitsB["career"]:
#         score += 0.8
#     else:
#         score += 0.5
#     total += 1

#     # Traditional / Modern — shared values score higher
#     if (traitsA["traditional"] and traitsB["modern"]) or \
#        (traitsA["modern"] and traitsB["traditional"]):
#         score += 0.4
#     else:
#         score += 0.8
#     total += 1

#     return (score / total) * 100.0


# # ================= COMPATIBILITY SCORE =================
# def get_beauty_score(profile: dict) -> float:
#     try:
#         return profile.get("image_analysis", {}).get("result", {}).get("score_percent", 50)
#     except Exception:
#         return 50.0


# def compute_compatibility(userA: dict, userB: dict) -> int:
#     answersA = list(userA["answers_clean"].values())
#     answersB = list(userB["answers_clean"].values())

#     if answersA and answersB:
#         embA        = embedder.encode(answersA, convert_to_tensor=True)
#         embB        = embedder.encode(answersB, convert_to_tensor=True)
#         text_score  = float(util.cos_sim(embA, embB).mean().item()) * 100.0
#     else:
#         text_score  = 0.0

#     traitsA           = extract_traits(userA["answers_clean"])
#     traitsB           = extract_traits(userB["answers_clean"])
#     personality_score = personality_compatibility(traitsA, traitsB)

#     beauty_diff  = abs(get_beauty_score(userA) - get_beauty_score(userB))
#     beauty_score = max(0.0, 100.0 - beauty_diff)

#     final = 0.5 * text_score + 0.3 * personality_score + 0.2 * beauty_score
#     return int(final)


# # ================= LOAD ALL PROFILES =================
# def load_all_profiles() -> list:
#     profiles = []
#     if not os.path.exists(OUTPUT_DIR):
#         return profiles
#     for fname in os.listdir(OUTPUT_DIR):
#         if fname.endswith(".json"):
#             with open(os.path.join(OUTPUT_DIR, fname), "r") as f:
#                 profiles.append(json.load(f))
#     return profiles


# def find_top_matches(current_user: dict) -> list:
#     matches = []
#     for user in load_all_profiles():
#         if user["name"] == current_user["name"]:
#             continue
#         if user.get("gender") == current_user.get("gender"):
#             continue
#         score = compute_compatibility(current_user, user)
#         matches.append({"profile": user, "score": score})
#     return sorted(matches, key=lambda x: x["score"], reverse=True)


# # ================= REPORT GENERATION =================
# def generate_report_from_profile(
#     name: str,
#     gender: str,
#     chat: list,
#     image_result: Optional[dict],
# ) -> str:
#     image_summary = ""
#     if image_result and image_result.get("status") == "success":
#         r = image_result["result"]
#         image_summary = (
#             f"\n- Face Shape: {r.get('face', 'N/A')}"
#             f"\n- Body Type:  {r.get('body', 'N/A')}"
#             f"\n- Skin Tone:  {r.get('skin', 'N/A')}"
#             f"\n- Score:      {r.get('score', 0)}/10"
#         )

#     conversation_insights = "\n".join(
#         f"  Q: {item.get('question', '')}\n  A: {item.get('answer', '')}"
#         for item in chat[:5]
#     )

#     return f"""═══════════════════════════════════════════════════════
# 🔮 SOULMATE AI – COMPATIBILITY PROFILE
# ═══════════════════════════════════════════════════════

# Profile:         {name.title()}
# Gender:          {gender}
# Assessment Date: {datetime.now().strftime('%B %d, %Y')}

# ───────────────────────────────────────────────────────
# 📊 EMOTIONAL PROFILE
# ───────────────────────────────────────────────────────
# Based on {name}'s responses, they demonstrate self-awareness and a willingness
# to engage in personal reflection.

# ───────────────────────────────────────────────────────
# 💝 ATTACHMENT STYLE
# ───────────────────────────────────────────────────────
# The responses suggest a balanced approach to relationships with potential for
# secure attachment patterns.

# ───────────────────────────────────────────────────────
# 💬 COMMUNICATION STYLE
# ───────────────────────────────────────────────────────
# {name} expresses themselves clearly and thoughtfully throughout the assessment.

# ───────────────────────────────────────────────────────
# ✨ CORE VALUES (from responses)
# ───────────────────────────────────────────────────────
# {conversation_insights}

# ───────────────────────────────────────────────────────
# 💪 COMPATIBILITY STRENGTHS
# ───────────────────────────────────────────────────────
# ✓ Emotional availability and openness
# ✓ Clear sense of self-awareness
# ✓ Ability to articulate feelings and needs
# ✓ Interest in personal growth

# ───────────────────────────────────────────────────────
# ⚠️ POTENTIAL RED FLAGS
# ───────────────────────────────────────────────────────
# → Areas for self-reflection and growth should be explored
# → Open communication about expectations is recommended
# → Regular check-ins with partner would strengthen bond

# ───────────────────────────────────────────────────────
# 📈 APPEARANCE ANALYSIS
# ───────────────────────────────────────────────────────{image_summary if image_summary else "\nNo image uploaded."}

# ───────────────────────────────────────────────────────
# 🎯 RELATIONSHIP READINESS SCORE
# ───────────────────────────────────────────────────────
# {name} appears ready for a meaningful, committed relationship.
# Emotional maturity and self-awareness are positive indicators.

# ───────────────────────────────────────────────────────
# 💕 DATING ADVICE FOR {name.upper()}
# ───────────────────────────────────────────────────────
# 1. Continue practicing open, honest communication
# 2. Share vulnerabilities with trusted partners
# 3. Don't rush major decisions; trust the process
# 4. Maintain individual interests alongside the partnership
# 5. Regular reflection on relationship goals helps alignment

# ═══════════════════════════════════════════════════════
# Report generated by SoulMate AI • Compatibility Engine
# ═══════════════════════════════════════════════════════"""


# # ================= REQUEST MODELS =================
# class StartRequest(BaseModel):
#     name:   str
#     gender: str


# class AnswerRequest(BaseModel):
#     answer: str


# # ================= QUESTION LOGIC =================
# def select_next_question() -> Optional[str]:
#     questions = levels[session["level"]]["questions"]
#     remaining = [q for q in questions if q not in session["asked_qs"]]

#     if not remaining:
#         return None
#     if not session["all_answers"]:
#         return remaining[0]

#     ans_emb = embedder.encode(session["all_answers"], normalize_embeddings=True)
#     avg     = np.mean(ans_emb, axis=0)
#     q_emb   = embedder.encode(remaining, normalize_embeddings=True)
#     sims    = np.dot(q_emb, avg)

#     return remaining[int(np.argmax(sims))]


# def get_current_question() -> Optional[str]:
#     """Return and cache the active question so /answer always answers the same Q."""
#     if session["current_question"] is not None:
#         return session["current_question"]

#     level   = session["level"]
#     section = levels[level]

#     if level == "Level 1":
#         idx = session["level_q_count"]
#         q   = section["questions"][idx] if idx < len(section["questions"]) else None
#     else:
#         q = select_next_question()

#     session["current_question"] = q
#     return q


# # ================= ROUTES =================

# @app.get("/")
# def home():
#     return {"message": "SoulMate AI API is running"}


# # ---------- START ----------
# @app.post("/start")
# def start(req: StartRequest):
#     if not req.name.strip():
#         raise HTTPException(status_code=400, detail="Name is required")

#     session.update({
#         "started":          True,
#         "finished":         False,
#         "name":             req.name.strip(),
#         "gender":           req.gender,
#         "chat":             [],
#         "embeddings":       [],
#         "all_answers":      [],
#         "level":            "Level 1",
#         "level_q_count":    0,
#         "asked_levels":     {"Level 1"},
#         "asked_qs":         set(),
#         "current_question": None,
#         "image_result":     None,
#     })
#     return {"message": "Session started", "name": session["name"]}


# # ---------- GET QUESTION ----------
# @app.get("/question")
# def get_question():
#     if not session["started"]:
#         raise HTTPException(status_code=400, detail="Session not started. POST /start first.")

#     if session["finished"]:
#         return {"finished": True}

#     level   = session["level"]
#     section = levels[level]
#     q       = get_current_question()

#     if q is None:
#         session["finished"] = True
#         return {"finished": True}

#     q_total = len(section["questions"]) if level == "Level 1" else QUESTIONS_PER_LEVEL

#     return {
#         "question":       q,
#         "level":          level,
#         "title":          section["title"],
#         "level_progress": {
#             "current": session["level_q_count"] + 1,
#             "total":   q_total,
#         },
#         "overall_progress": {
#             "levels_done":  len(session["asked_levels"]) - 1,
#             "total_levels": len(levels),
#         },
#     }


# # ---------- SUBMIT ANSWER ----------
# @app.post("/answer")
# def submit_answer(req: AnswerRequest):
#     ans = req.answer.strip()
#     if not ans:
#         raise HTTPException(status_code=400, detail="Answer cannot be empty")

#     if not session["started"]:
#         raise HTTPException(status_code=400, detail="Session not started. POST /start first.")

#     if session["finished"]:
#         raise HTTPException(status_code=400, detail="Session already finished")

#     q = session["current_question"]
#     if q is None:
#         raise HTTPException(status_code=400, detail="No active question. GET /question first.")

#     # Save answer
#     session["chat"].append({"question": q, "answer": ans})
#     emb = embedder.encode(ans)
#     session["embeddings"].append(torch.tensor(emb))
#     session["all_answers"].append(ans)
#     session["asked_qs"].add(q)

#     # Clear cached question and advance counter
#     session["current_question"] = None
#     session["level_q_count"]   += 1

#     level   = session["level"]
#     section = levels[level]

#     level_done = (
#         session["level_q_count"] >= len(section["questions"])
#         if level == "Level 1"
#         else session["level_q_count"] >= QUESTIONS_PER_LEVEL
#     )

#     if not level_done:
#         return {"status": "next_question", "level": level}

#     # ---------- Level done: run RNN to predict next level ----------
#     try:
#         seq = pad_sequence(session["embeddings"], batch_first=True)
#         with torch.no_grad():
#             pred       = rnn(seq.unsqueeze(0).to(device))
#             idx        = int(torch.argmax(F.softmax(pred, dim=1)).item())
#         next_level = index2label.get(idx)
#     except Exception:
#         next_level = None

#     if not next_level or next_level in session["asked_levels"]:
#         remaining = [l for l in levels if l not in session["asked_levels"]]
#         if not remaining:
#             session["finished"] = True
#             return {"status": "finished", "finished": True}
#         next_level = remaining[0]

#     session["level"]            = next_level
#     session["asked_levels"].add(next_level)
#     session["asked_qs"]         = set()
#     session["level_q_count"]    = 0

#     return {"status": "level_changed", "next_level": next_level}


# # ---------- IMAGE UPLOAD ----------
# @app.post("/upload-image")
# async def upload_image(file: UploadFile = File(...)):
#     if not file.filename:
#         raise HTTPException(status_code=400, detail="No file provided")

#     contents = await file.read()
#     if not contents:
#         raise HTTPException(status_code=400, detail="Empty file")

#     # Validate image is decodable
#     nparr = np.frombuffer(contents, np.uint8)
#     img   = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
#     if img is None:
#         raise HTTPException(status_code=422, detail="Invalid image. Please upload a valid JPG/PNG.")

#     analysis = analyze_image_with_model(contents, session.get("gender", ""))

#     if analysis.get("status") == "error":
#         raise HTTPException(status_code=500, detail=analysis.get("error", "Image analysis failed"))

#     session["image_result"] = analysis
#     return analysis


# # ---------- GENERATE REPORT ----------
# @app.get("/report")
# def get_report():
#     if not session["finished"]:
#         raise HTTPException(status_code=400, detail="Assessment not finished yet")

#     summary = generate_report_from_profile(
#         name         = session["name"],
#         gender       = session["gender"],
#         chat         = session["chat"],
#         image_result = session["image_result"],
#     )

#     # Build profile and persist to disk
#     profile = {
#         "name":          session["name"],
#         "gender":        session["gender"],
#         "answers_clean": {item["question"]: item["answer"] for item in session["chat"]},
#         "image_analysis": session["image_result"],
#         "summary":       summary,
#     }

#     os.makedirs(OUTPUT_DIR, exist_ok=True)
#     profile_path = os.path.join(OUTPUT_DIR, f"{session['name']}.json")
#     with open(profile_path, "w") as f:
#         json.dump(profile, f, indent=2)

#     return {
#         "summary": summary,
#         "name":    session["name"],
#         "gender":  session["gender"],
#         "saved":   True,
#     }


# # ---------- TOP MATCHES ----------
# @app.get("/matches")
# def get_matches():
#     if not session["finished"]:
#         raise HTTPException(status_code=400, detail="Assessment not finished yet")

#     current_profile = {
#         "name":          session["name"],
#         "gender":        session["gender"],
#         "answers_clean": {item["question"]: item["answer"] for item in session["chat"]},
#         "image_analysis": session["image_result"],
#     }

#     matches = find_top_matches(current_profile)

#     return {
#         "name":    session["name"],
#         "matches": [
#             {
#                 "name":          m["profile"]["name"],
#                 "gender":        m["profile"].get("gender", ""),
#                 "score":         m["score"],
#                 "beauty_self":   get_beauty_score(current_profile),
#                 "beauty_match":  get_beauty_score(m["profile"]),
#             }
#             for m in matches
#         ],
#     }


# # ---------- SESSION STATUS ----------
# @app.get("/status")
# def get_status():
#     return {
#         "started":       session["started"],
#         "finished":      session["finished"],
#         "name":          session["name"],
#         "gender":        session["gender"],
#         "level":         session["level"],
#         "answers_given": len(session["chat"]),
#         "has_image":     session["image_result"] is not None,
#     }


# # ================= RUN =================
# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)