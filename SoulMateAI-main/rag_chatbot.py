# import os
# import json
# import torch
# import numpy as np
# from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain.chains import ConversationalRetrievalChain
# from langchain.memory import ConversationBufferMemory
# from langchain_ollama import OllamaLLM
# from sentence_transformers import SentenceTransformer
# from torch.nn.utils.rnn import pad_sequence
# import torch.nn.functional as F

# from sklearn.preprocessing import LabelEncoder

# # Load the trained RNN model
# from train_rnn_selector import RNNLevelSelector  # assumes train_rnn_selector.py defines this class


# def run_rag_intake():
#     print("\n🔮 Welcome to SoulMate AI Adaptive Compatibility Chatbot")
#     name = input("Enter your name: ")
#     gender = input("Enter your gender (Male/Female): ")

#     # Load level-wise questions
#     with open("prompts/levels.json", "r", encoding="utf-8") as f:
#         level_data = json.load(f)

#     # Load RNN model and supporting items
#     device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
#     rnn_model = RNNLevelSelector()
#     rnn_model.load_state_dict(torch.load("model/rnn_level_selector.pt", map_location=device))
#     rnn_model.to(device).eval()

#     with open("model/label_encoder.json", "r") as f:
#         label_mapping = json.load(f)
#         index2label = {int(v): k for k, v in label_mapping.items()}     
#         label2index = {k: int(v) for k, v in label_mapping.items()}

#     embedder = SentenceTransformer("all-MiniLM-L6-v2")

#     # LangChain setup
#     all_questions = []
#     metadatas = []
#     for level, section in level_data.items():
#         for q in section["questions"]:
#             all_questions.append(q)
#             metadatas.append({"level": level, "title": section["title"]})

#     embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
#     retriever = FAISS.from_texts(all_questions, embeddings, metadatas=metadatas).as_retriever()
#     llm = OllamaLLM(model="mistral")
#     memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
#     chain = ConversationalRetrievalChain.from_llm(llm=llm, retriever=retriever, memory=memory)

#     chat_history = []
#     answered_levels = set()
#     answer_embeddings = []

#     current_level = "Level 1"

#     while current_level and current_level in level_data:
#         print(f"\n🧠 Starting {level_data[current_level]['title']} ({current_level})")
#         questions = level_data[current_level]["questions"]

#         for question in questions:
#             print(f"  {question}")
#             user_input = input("You: ")
#             if user_input.strip().lower() == "exit":
#                 return
#             chat_history.append({"question": question, "answer": user_input})

#             # Embed for prediction later
#             ans_vec = embedder.encode(user_input)
#             answer_embeddings.append(torch.tensor(ans_vec, dtype=torch.float32))

#         answered_levels.add(current_level)

#         # RNN prediction of next level
#         if len(answer_embeddings) > 1:
#             seq = pad_sequence(answer_embeddings, batch_first=True)
#             with torch.no_grad():
#                 logits = rnn_model(seq.unsqueeze(0).to(device))
#                 pred_index = torch.argmax(F.softmax(logits, dim=1)).item()
#                 next_level = index2label[pred_index]
#         else:
#             next_level = "Level 2"

#         # Avoid loops
#         if next_level in answered_levels:
#             break

#         current_level = next_level

#     # Summarize
#     print("\n🧾 Generating compatibility insights...")
#     summary_prompt = (
#         "Analyze the following user responses and give a psychological summary of their relationship tendencies, including emotional depth, communication style, and possible red flags or green lights for compatibility:\n"
#         + json.dumps(chat_history, indent=2)
#     )
#     result = chain.invoke({"question": summary_prompt})
#     summary = result["answer"] if isinstance(result, dict) and "answer" in result else result

#     print("\n💡 Compatibility Profile:")
#     print(summary)

#     # Save
#     os.makedirs("output", exist_ok=True)
#     profile_path = f"output/{name.lower()}_deep_profile.json"
#     with open(profile_path, "w", encoding="utf-8") as f:
#         json.dump({
#             "name": name,
#             "gender": gender,
#             "chat": chat_history,
#             "summary": summary
#         }, f, indent=2)

#     print(f"\n✅ Deep profile saved to {profile_path}")

# if __name__ == "__main__":
#     run_rag_intake()
    # 







import os
import json
import torch
import numpy as np

from sentence_transformers import SentenceTransformer
from torch.nn.utils.rnn import pad_sequence
import torch.nn.functional as F

from langchain_ollama import OllamaLLM
from train_rnn_selector import RNNLevelSelector


# =====================================================
# CONFIG
# =====================================================
LEVELS_PATH = "prompts/levels.json"
LABEL_ENCODER_PATH = "model/label_encoder.json"
RNN_MODEL_PATH = "model/rnn_level_selector.pt"
OUTPUT_DIR = "output"

QUESTIONS_PER_LEVEL = 4
SIMILARITY_THRESHOLD = 0.35


# =====================================================
# SMART QUESTION SELECTOR
# =====================================================
def select_next_question(previous_answers, questions, asked_qs, embedder):
    """
    Selects the next question based on semantic distance
    from ALL previous answers (not just last answer).
    """

    remaining = [q for q in questions if q not in asked_qs]
    if not remaining:
        return None

    # If no prior answers (start of level)
    if not previous_answers:
        return remaining[0]

    # Average embedding of previous answers
    answer_embs = embedder.encode(previous_answers, normalize_embeddings=True)
    avg_answer_emb = np.mean(answer_embs, axis=0)

    question_embs = embedder.encode(remaining, normalize_embeddings=True)
    sims = np.dot(question_embs, avg_answer_emb)

    best_idx = np.argmax(sims)

    if sims[best_idx] < SIMILARITY_THRESHOLD:
        return remaining[0]

    return remaining[best_idx]


# =====================================================
# MAIN ENGINE
# =====================================================
def run_rag_intake():
    print("\n🔮 Welcome to SoulMate AI – Adaptive Compatibility Engine\n")

    name = input("Enter your name: ").strip()
    gender = input("Enter your gender: ").strip()

    # -------------------------------------------------
    # LOAD DATA
    # -------------------------------------------------
    with open(LEVELS_PATH, "r", encoding="utf-8") as f:
        level_data = json.load(f)

    with open(LABEL_ENCODER_PATH, "r", encoding="utf-8") as f:
        label_mapping = json.load(f)
        index2label = {int(v): k for k, v in label_mapping.items()}

    level_keys = list(level_data.keys())

    # -------------------------------------------------
    # LOAD MODELS
    # -------------------------------------------------
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    rnn_model = RNNLevelSelector()
    rnn_model.load_state_dict(
        torch.load(RNN_MODEL_PATH, map_location=device, weights_only=True)
    )
    rnn_model.to(device).eval()

    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    llm = OllamaLLM(model="gemma:2b", temperature=0.4)

    # -------------------------------------------------
    # STATE
    # -------------------------------------------------
    chat_history = []
    answer_embeddings = []
    asked_levels = set()

    # =====================================================
    # LEVEL 1 — ASK ALL QUESTIONS (MANDATORY BASE)
    # =====================================================
    current_level = "Level 1"
    asked_levels.add(current_level)

    print(f"\n🧠 {level_data[current_level]['title']} ({current_level})")

    for q in level_data[current_level]["questions"]:
        print(f"\n  {q}")
        ans = input("You: ").strip()

        chat_history.append({
            "level": current_level,
            "question": q,
            "answer": ans
        })

        emb = embedder.encode(ans)
        answer_embeddings.append(torch.tensor(emb, dtype=torch.float32))

    # =====================================================
    # LEVEL 2 → LEVEL 7 (ADAPTIVE, 3–4 QUESTIONS EACH)
    # =====================================================
    while len(asked_levels) < len(level_keys):

        # ---- Predict next best level ----
        seq = pad_sequence(answer_embeddings, batch_first=True)

        with torch.no_grad():
            logits = rnn_model(seq.unsqueeze(0).to(device))
            pred_index = torch.argmax(F.softmax(logits, dim=1)).item()

        predicted_level = index2label.get(pred_index)

        # ---- Fallback safety ----
        if (
            predicted_level is None
            or predicted_level in asked_levels
            or predicted_level not in level_data
        ):
            predicted_level = next(
                lvl for lvl in level_keys if lvl not in asked_levels
            )

        asked_levels.add(predicted_level)
        section = level_data[predicted_level]

        print(f"\n🧠 {section['title']} ({predicted_level})")

        asked_qs = set()
        level_answers = []

        for _ in range(QUESTIONS_PER_LEVEL):
            q = select_next_question(
                level_answers,
                section["questions"],
                asked_qs,
                embedder
            )
            if q is None:
                break

            asked_qs.add(q)
            print(f"\n  {q}")
            ans = input("You: ").strip()

            chat_history.append({
                "level": predicted_level,
                "question": q,
                "answer": ans
            })

            level_answers.append(ans)
            emb = embedder.encode(ans)
            answer_embeddings.append(torch.tensor(emb, dtype=torch.float32))

    # =====================================================
    # FINAL PSYCHOLOGICAL SUMMARY
    # =====================================================
    print("\n🧾 Generating deep compatibility insights...\n")

    summary_prompt = f"""
You are a senior relationship psychologist AI.

Analyze the following responses and generate:
1. Emotional profile
2. Attachment style
3. Communication style
4. Core values
5. Compatibility strengths
6. Potential red flags
7. Relationship readiness score (1–10)

User Responses:
{json.dumps(chat_history, indent=2)}
"""

    try:
        summary = llm.invoke(summary_prompt)
    except Exception as e:
        summary = f"Summary generation failed: {str(e)}"

    print("\n💡 COMPATIBILITY PROFILE\n")
    print(summary)

    # =====================================================
    # SAVE PROFILE
    # =====================================================
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = f"{OUTPUT_DIR}/{name.lower()}_deep_profile.json"

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "name": name,
            "gender": gender,
            "chat": chat_history,
            "summary": summary
        }, f, indent=2)

    print(f"\n✅ Profile saved to {out_path}")


# =====================================================
# ENTRY POINT
# =====================================================
if __name__ == "__main__":
    run_rag_intake()


