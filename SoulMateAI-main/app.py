# import os
# import json
# import torch
# import numpy as np
# import streamlit as st
# import cv2
# import requests

# from sentence_transformers import SentenceTransformer
# from torch.nn.utils.rnn import pad_sequence
# import torch.nn.functional as F

# from transformers import AutoModelForCausalLM, AutoTokenizer
# from train_rnn_selector import RNNLevelSelector


# # ================= CONFIG =================
# LEVELS_PATH = "prompts/levels.json"
# LABEL_ENCODER_PATH = "model/label_encoder.json"
# RNN_MODEL_PATH = "model/rnn_level_selector.pt"
# OUTPUT_DIR = "output"

# QUESTIONS_PER_LEVEL = 4
# COLAB_URL = "https://affront-paparazzi-unsalted.ngrok-free.dev"



# # ================= IMAGE =================
# def load_image(uploaded_file):
#     file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
#     img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
#     img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#     return img


# # ================= LLM =================
# class QwenLLM:
#     def __init__(self):
#         self.device = "cuda" if torch.cuda.is_available() else "cpu"

#         self.tokenizer = AutoTokenizer.from_pretrained(
#             "Qwen/Qwen2.5-0.5B-Instruct"
#         )

#         self.model = AutoModelForCausalLM.from_pretrained(
#             "Qwen/Qwen2.5-0.5B-Instruct",
#             torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
#         ).to(self.device)

#     def invoke(self, prompt):
#         inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

#         outputs = self.model.generate(
#             **inputs,
#             max_new_tokens=700,
#             temperature=0.5,
#             top_p=0.9,
#             repetition_penalty=1.2,
#             do_sample=True,
#             eos_token_id=self.tokenizer.eos_token_id
#         )

#         text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

#         # 🔥 REMOVE PROMPT ECHO
#         return text.replace(prompt, "").strip()


# # ================= LOAD =================
# @st.cache_resource
# def load_models():
#     device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

#     rnn = RNNLevelSelector()
#     rnn.load_state_dict(torch.load(RNN_MODEL_PATH, map_location=device))
#     rnn.to(device).eval()

#     embedder = SentenceTransformer("all-MiniLM-L6-v2")
#     llm = QwenLLM()

#     return rnn, embedder, llm, device


# @st.cache_data
# def load_data():
#     with open(LEVELS_PATH, "r", encoding="utf-8") as f:
#         levels = json.load(f)

#     with open(LABEL_ENCODER_PATH, "r", encoding="utf-8") as f:
#         label_map = json.load(f)

#     index2label = {int(v): k for k, v in label_map.items()}
#     return levels, index2label


# # ================= STATE =================
# def init_state():
#     if "started" not in st.session_state:
#         st.session_state.started = False
#         st.session_state.finished = False

#         st.session_state.name = ""
#         st.session_state.gender = ""

#         st.session_state.chat = []
#         st.session_state.embeddings = []
#         st.session_state.all_answers = []

#         st.session_state.level = "Level 1"
#         st.session_state.level_q_count = 0

#         st.session_state.asked_levels = {"Level 1"}
#         st.session_state.asked_qs = set()

#         st.session_state.image_result = None


# # ================= QUESTION =================
# def select_next_question(all_answers, questions, asked_qs, embedder):
#     remaining = [q for q in questions if q not in asked_qs]
#     if not remaining:
#         return None

#     if not all_answers:
#         return remaining[0]

#     ans_emb = embedder.encode(all_answers, normalize_embeddings=True)
#     avg = np.mean(ans_emb, axis=0)

#     q_emb = embedder.encode(remaining, normalize_embeddings=True)
#     sims = np.dot(q_emb, avg)

#     return remaining[np.argmax(sims)]


# # ================= MAIN =================
# def main():
#     st.set_page_config(page_title="SoulMate AI", layout="centered")
#     st.title("🔮 SoulMate AI – Adaptive Compatibility Engine")

#     init_state()
#     levels, index2label = load_data()
#     rnn, embedder, llm, device = load_models()

#     # ================= START =================
#     if not st.session_state.started:
#         with st.form("start"):
#             name = st.text_input("Name")
#             gender = st.selectbox("Gender", ["Female", "Male", "Other"])
#             ok = st.form_submit_button("Start")

#         if ok and name:
#             st.session_state.started = True
#             st.session_state.name = name
#             st.session_state.gender = gender
#             st.rerun()
#         return

#     # ================= IMAGE =================
#     st.subheader("📸 Upload Image (Optional)")
#     file = st.file_uploader("Upload face image", type=["jpg", "png", "jpeg"])

#     if file:
#         img = load_image(file)
#         st.image(img, caption="Uploaded Image")

#         if st.button("Analyze Image"):
#             with st.spinner("Analyzing..."):
#                 _, buffer = cv2.imencode(".jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))

#                 endpoint = "/analyze/men" if st.session_state.gender == "Male" else "/analyze/women"

#                 try:
#                     res = requests.post(
#                         COLAB_URL + endpoint,
#                         files={"file": buffer.tobytes()},
#                         timeout=60
#                     )

#                     if res.status_code == 200:
#                         st.session_state.image_result = res.json()
#                     else:
#                         st.error(res.text)

#                 except Exception as e:
#                     st.error(str(e))

#     if st.session_state.image_result:
#         st.subheader("🧬 Appearance Analysis")
#         st.json(st.session_state.image_result)

#     # ================= FINAL REPORT =================
#     if st.session_state.finished:
#         st.subheader("🧾 Final Compatibility Report")

#         # 🔥 STRONG PROMPT (NO HALLUCINATION)
#         prompt = f"""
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

# USER NAME: {st.session_state.name}

# USER DATA:
# {json.dumps(st.session_state.chat, indent=2)}

# IMAGE ANALYSIS:
# {json.dumps(st.session_state.image_result, indent=2)}
# """

#         with st.spinner("Generating report..."):
#             summary = llm.invoke(prompt)

#         st.markdown(summary)

#         os.makedirs(OUTPUT_DIR, exist_ok=True)

#         with open(f"{OUTPUT_DIR}/{st.session_state.name}_profile.json", "w") as f:
#             json.dump({
#                 "name": st.session_state.name,
#                 "gender": st.session_state.gender,
#                 "chat": st.session_state.chat,
#                 "image_analysis": st.session_state.image_result,
#                 "summary": summary
#             }, f, indent=2)

#         st.success("Saved successfully!")
#         return

#     # ================= QUESTIONS =================
#     level = st.session_state.level
#     section = levels[level]

#     st.subheader(f"🧠 {section['title']}")

#     if level == "Level 1":
#         q = section["questions"][st.session_state.level_q_count]
#     else:
#         q = select_next_question(
#             st.session_state.all_answers,
#             section["questions"],
#             st.session_state.asked_qs,
#             embedder
#         )

#     if q is None:
#         st.session_state.finished = True
#         st.rerun()
#         return

#     st.write(q)
#     ans = st.text_input("Your answer", key=q)

#     if st.button("Submit"):
#         if not ans.strip():
#             st.warning("Enter answer")
#             return

#         st.session_state.chat.append({"question": q, "answer": ans})

#         emb = embedder.encode(ans)
#         st.session_state.embeddings.append(torch.tensor(emb))
#         st.session_state.all_answers.append(ans)
#         st.session_state.asked_qs.add(q)

#         st.session_state.level_q_count += 1

#         level_done = (
#             st.session_state.level_q_count >= len(section["questions"])
#             if level == "Level 1"
#             else st.session_state.level_q_count >= QUESTIONS_PER_LEVEL
#         )

#         if not level_done:
#             st.rerun()
#             return

#         seq = pad_sequence(st.session_state.embeddings, batch_first=True)

#         with torch.no_grad():
#             pred = rnn(seq.unsqueeze(0).to(device))
#             idx = torch.argmax(F.softmax(pred, dim=1)).item()

#         next_level = index2label.get(idx)

#         if not next_level or next_level in st.session_state.asked_levels:
#             remaining = [l for l in levels.keys() if l not in st.session_state.asked_levels]

#             if not remaining:
#                 st.session_state.finished = True
#                 st.rerun()
#                 return

#             next_level = remaining[0]

#         st.session_state.level = next_level
#         st.session_state.asked_levels.add(next_level)
#         st.session_state.asked_qs = set()
#         st.session_state.level_q_count = 0

#         st.rerun()


# if __name__ == "__main__":
#     main()



import os
import json
import torch
import numpy as np
import streamlit as st
import cv2
import requests

from sentence_transformers import SentenceTransformer, util
from torch.nn.utils.rnn import pad_sequence
import torch.nn.functional as F

from transformers import AutoModelForCausalLM, AutoTokenizer
from train_rnn_selector import RNNLevelSelector


# ================= CONFIG =================
LEVELS_PATH = "prompts/levels.json"
LABEL_ENCODER_PATH = "model/label_encoder.json"
RNN_MODEL_PATH = "model/rnn_level_selector.pt"
OUTPUT_DIR = "output"

QUESTIONS_PER_LEVEL = 4
COLAB_URL = "https://statolithic-unsuffused-tuan.ngrok-free.dev"


# ================= IMAGE =================
def load_image(uploaded_file):
    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    return img


# ================= BEAUTY SCORE =================
def get_beauty_score(user):
    try:
        return user.get("image_analysis", {}).get("result", {}).get("score_percent", 50)
    except:
        return 50

# ================= TRAIT EXTRACTION =================
def extract_traits(answers_dict):
    traits = {
        "introvert": 0,
        "extrovert": 0,
        "indoor": 0,
        "outdoor": 0,
        "emotional": 0,
        "logical": 0,
        "family": 0,
        "career": 0,
        "traditional": 0,
        "modern": 0
    }

    text = " ".join(answers_dict.values()).lower()

    if "introvert" in text:
        traits["introvert"] += 1
    if "extrovert" in text:
        traits["extrovert"] += 1

    if "indoor" in text:
        traits["indoor"] += 1
    if "outdoor" in text:
        traits["outdoor"] += 1

    if any(w in text for w in ["feel", "emotion", "heart"]):
        traits["emotional"] += 1
    if any(w in text for w in ["logic", "practical", "rational"]):
        traits["logical"] += 1

    if "family" in text:
        traits["family"] += 1
    if "career" in text:
        traits["career"] += 1

    if any(w in text for w in ["traditional", "culture"]):
        traits["traditional"] += 1
    if any(w in text for w in ["modern", "independent"]):
        traits["modern"] += 1

    return traits


# ================= PERSONALITY MATCH =================
def personality_compatibility(traitsA, traitsB):
    score = 0
    total = 0

    # Introvert-Extrovert
    if traitsA["introvert"] and traitsB["extrovert"]:
        score += 1
    elif traitsA["extrovert"] and traitsB["introvert"]:
        score += 1
    elif traitsA["introvert"] and traitsB["introvert"]:
        score += 0.7
    elif traitsA["extrovert"] and traitsB["extrovert"]:
        score += 0.6
    total += 1

    # Indoor/Outdoor
    if traitsA["indoor"] and traitsB["outdoor"]:
        score += 1
    elif traitsA["outdoor"] and traitsB["indoor"]:
        score += 1
    else:
        score += 0.7
    total += 1

    # Emotional vs Logical
    if traitsA["emotional"] and traitsB["logical"]:
        score += 1
    elif traitsA["logical"] and traitsB["emotional"]:
        score += 1
    else:
        score += 0.7
    total += 1

    # Family vs Career
    if traitsA["family"] and traitsB["family"]:
        score += 1
    elif traitsA["career"] and traitsB["career"]:
        score += 0.8
    else:
        score += 0.5
    total += 1

    # Traditional vs Modern
    if traitsA["traditional"] and traitsB["modern"]:
        score += 0.4
    elif traitsA["modern"] and traitsB["traditional"]:
        score += 0.4
    else:
        score += 0.8
    total += 1

    return (score / total) * 100
# ================= LLM =================
class QwenLLM:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct")

        self.model = AutoModelForCausalLM.from_pretrained(
            "Qwen/Qwen2.5-0.5B-Instruct",
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
        ).to(self.device)

    def invoke(self, prompt):
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        outputs = self.model.generate(
            **inputs,
            max_new_tokens=600,
            temperature=0.6,
            top_p=0.9,
            do_sample=True,
            repetition_penalty=1.1,
            eos_token_id=self.tokenizer.eos_token_id
        )

        text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return text.replace(prompt, "").strip()


# ================= LOAD ALL PROFILES =================
def load_all_profiles():
    profiles = []
    if not os.path.exists(OUTPUT_DIR):
        return profiles

    for file in os.listdir(OUTPUT_DIR):
        if file.endswith(".json"):
            with open(os.path.join(OUTPUT_DIR, file)) as f:
                profiles.append(json.load(f))
    return profiles


# ================= COMPATIBILITY =================
# ================= UPDATED COMPATIBILITY =================
def compute_compatibility(userA, userB, embedder):
    # TEXT SIMILARITY
    answersA = list(userA["answers_clean"].values())
    answersB = list(userB["answers_clean"].values())

    if answersA and answersB:
        embA = embedder.encode(answersA, convert_to_tensor=True)
        embB = embedder.encode(answersB, convert_to_tensor=True)

        similarity_matrix = util.cos_sim(embA, embB)
        text_score = similarity_matrix.mean().item() * 100
    else:
        text_score = 0

    # PERSONALITY SCORE
    traitsA = extract_traits(userA["answers_clean"])
    traitsB = extract_traits(userB["answers_clean"])

    personality_score = personality_compatibility(traitsA, traitsB)

    # BEAUTY SCORE
    beautyA = get_beauty_score(userA)
    beautyB = get_beauty_score(userB)

    beauty_diff = abs(beautyA - beautyB)
    beauty_score = max(0, 100 - beauty_diff)

    # FINAL SCORE
    final_score = (
        0.5 * text_score +
        0.3 * personality_score +
        0.2 * beauty_score
    )

    return int(final_score)
# ================= FIND MATCHES =================
def find_top_matches(current_user, embedder):
    profiles = load_all_profiles()
    matches = []

    for user in profiles:
        if user["name"] == current_user["name"]:
            continue

        if user["gender"] == current_user["gender"]:
            continue

        score = compute_compatibility(current_user, user, embedder)

        matches.append({
            "profile": user,
            "score": score
        })

    # sort all matches
    matches = sorted(matches, key=lambda x: x["score"], reverse=True)

    return matches   # ❌ removed [:3]

# ================= LOAD =================
@st.cache_resource
def load_models():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    rnn = RNNLevelSelector()
    rnn.load_state_dict(torch.load(RNN_MODEL_PATH, map_location=device))
    rnn.to(device).eval()

    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    llm = QwenLLM()

    return rnn, embedder, llm, device


@st.cache_data
def load_data():
    with open(LEVELS_PATH, "r", encoding="utf-8") as f:
        levels = json.load(f)

    with open(LABEL_ENCODER_PATH, "r", encoding="utf-8") as f:
        label_map = json.load(f)

    index2label = {int(v): k for k, v in label_map.items()}
    return levels, index2label


# ================= STATE =================
def init_state():
    if "started" not in st.session_state:
        st.session_state.started = False
        st.session_state.finished = False

        st.session_state.name = ""
        st.session_state.gender = ""

        st.session_state.chat = []
        st.session_state.embeddings = []
        st.session_state.all_answers = []

        st.session_state.level = "Level 1"
        st.session_state.level_q_count = 0

        st.session_state.asked_levels = {"Level 1"}
        st.session_state.asked_qs = set()

        st.session_state.image_result = None


# ================= QUESTION =================
def select_next_question(all_answers, questions, asked_qs, embedder):
    remaining = [q for q in questions if q not in asked_qs]
    if not remaining:
        return None

    if not all_answers:
        return remaining[0]

    ans_emb = embedder.encode(all_answers, normalize_embeddings=True)
    avg = np.mean(ans_emb, axis=0)

    q_emb = embedder.encode(remaining, normalize_embeddings=True)
    sims = np.dot(q_emb, avg)

    return remaining[np.argmax(sims)]


# ================= MAIN =================
def main():
    st.set_page_config(page_title="SoulMate AI", layout="centered")
    st.title("🔮 SoulMate AI – Adaptive Compatibility Engine")

    init_state()
    levels, index2label = load_data()
    rnn, embedder, llm, device = load_models()

    # START
    if not st.session_state.started:
        with st.form("start"):
            name = st.text_input("Name")
            gender = st.selectbox("Gender", ["Female", "Male", "Other"])
            ok = st.form_submit_button("Start")

        if ok and name:
            st.session_state.started = True
            st.session_state.name = name
            st.session_state.gender = gender
            st.rerun()
        return

    # IMAGE
    st.subheader("📸 Upload Image (Optional)")
    file = st.file_uploader("Upload face image", type=["jpg", "png", "jpeg"])

    if file:
        img = load_image(file)
        st.image(img)

        if st.button("Analyze Image"):
            with st.spinner("Analyzing..."):
                _, buffer = cv2.imencode(".jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))

                endpoint = "/analyze/men" if st.session_state.gender == "Male" else "/analyze/women"

                res = requests.post(
                    COLAB_URL + endpoint,
                    files={"file": buffer.tobytes()},
                    timeout=60
                )

                if res.status_code == 200:
                    st.session_state.image_result = res.json()

    if st.session_state.image_result:
        st.subheader("🧬 Appearance Analysis")
        st.json(st.session_state.image_result)

    # FINAL REPORT + MATCHES
    if st.session_state.finished:
        st.subheader("🧾 Your Compatibility Report")

        prompt = f"""
Analyze this person psychologically.

Provide:
- Emotional profile
- Attachment style
- Communication style
- Core values
- Strengths
- Red flags
- Relationship readiness score (1–10)
- Dating advice

DATA:
{json.dumps(st.session_state.chat, indent=2)}
"""

        summary = llm.invoke(prompt)
        st.markdown(summary)

        profile_data = {
            "name": st.session_state.name,
            "gender": st.session_state.gender,
            "answers_clean": {
                item["question"]: item["answer"]
                for item in st.session_state.chat
            },
            "image_analysis": st.session_state.image_result,
            "summary": summary
        }

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(f"{OUTPUT_DIR}/{st.session_state.name}.json", "w") as f:
            json.dump(profile_data, f, indent=2)

        st.success("Saved successfully!")

        # MATCHES
        st.subheader("💘 Top Matches For You")

        matches = find_top_matches(profile_data, embedder)

        for match in matches:
            st.markdown(f"### {match['profile']['name']}")
            st.progress(match["score"] / 100)
            st.write(f"Compatibility: {match['score']}%")

            st.write(f"Your Beauty: {get_beauty_score(profile_data)}%")
            st.write(f"Their Beauty: {get_beauty_score(match['profile'])}%")

            explain_prompt = f"""
Explain why these two people are compatible.

Person A:
{json.dumps(profile_data['answers_clean'], indent=2)}

Person B:
{json.dumps(match['profile']['answers_clean'], indent=2)}
"""

            explanation = llm.invoke(explain_prompt)
            st.write(explanation)

        return

    # QUESTIONS FLOW (UNCHANGED ✅)
    level = st.session_state.level
    section = levels[level]

    st.subheader(f"🧠 {section['title']}")

    if level == "Level 1":
        q = section["questions"][st.session_state.level_q_count]
    else:
        q = select_next_question(
            st.session_state.all_answers,
            section["questions"],
            st.session_state.asked_qs,
            embedder
        )

    if q is None:
        st.session_state.finished = True
        st.rerun()
        return

    st.write(q)
    ans = st.text_input("Your answer", key=q)

    if st.button("Submit"):
        if not ans.strip():
            st.warning("Enter answer")
            return

        st.session_state.chat.append({"question": q, "answer": ans})

        emb = embedder.encode(ans)
        st.session_state.embeddings.append(torch.tensor(emb))
        st.session_state.all_answers.append(ans)
        st.session_state.asked_qs.add(q)

        st.session_state.level_q_count += 1

        level_done = (
            st.session_state.level_q_count >= len(section["questions"])
            if level == "Level 1"
            else st.session_state.level_q_count >= QUESTIONS_PER_LEVEL
        )

        if not level_done:
            st.rerun()
            return

        seq = pad_sequence(st.session_state.embeddings, batch_first=True)

        with torch.no_grad():
            pred = rnn(seq.unsqueeze(0).to(device))
            idx = torch.argmax(F.softmax(pred, dim=1)).item()

        next_level = index2label.get(idx)

        if not next_level or next_level in st.session_state.asked_levels:
            remaining = [l for l in levels.keys() if l not in st.session_state.asked_levels]

            if not remaining:
                st.session_state.finished = True
                st.rerun()
                return

            next_level = remaining[0]

        st.session_state.level = next_level
        st.session_state.asked_levels.add(next_level)
        st.session_state.asked_qs = set()
        st.session_state.level_q_count = 0

        st.rerun()


if __name__ == "__main__":
    main()