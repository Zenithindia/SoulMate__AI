# import json
# import os
# from sentence_transformers import SentenceTransformer
# from sklearn.metrics.pairwise import cosine_similarity

# # Load embedding model once
# model = SentenceTransformer("all-MiniLM-L6-v2")

# def flatten_qa_pairs(user):
#     return [f"Q: {qa['question']} A: {qa['answer']}" for qa in user.get("chat", [])]

# def load_user(path):
#     with open(path, "r", encoding="utf-8") as f:
#         return json.load(f)

# def find_male_and_female_users(folder="output"):
#     users = []
#     for fname in os.listdir(folder):
#         if fname.endswith(".json"):
#             try:
#                 user = load_user(os.path.join(folder, fname))
#                 users.append(user)
#             except Exception as e:
#                 print(f"[WARN] Failed to load {fname}: {e}")

#     male = next((u for u in users if u.get("gender", "").lower() == "male"), None)
#     female = next((u for u in users if u.get("gender", "").lower() == "female"), None)

#     return male, female

# def explain_match(user1, user2, top_k=3):
#     if not user1 or not user2:
#         print("[ERROR] Could not find both a male and a female user.")
#         return

#     user1_qas = flatten_qa_pairs(user1)
#     user2_qas = flatten_qa_pairs(user2)

#     if not user1_qas or not user2_qas:
#         print("[ERROR] Missing chat data in one or both user profiles.")
#         return

#     embeddings1 = model.encode(user1_qas)
#     embeddings2 = model.encode(user2_qas)

#     sim_scores = []
#     for i, emb1 in enumerate(embeddings1):
#         for j, emb2 in enumerate(embeddings2):
#             sim = cosine_similarity([emb1], [emb2])[0][0]
#             sim_scores.append((sim, user1_qas[i], user2_qas[j]))

#     sim_scores.sort(reverse=True, key=lambda x: x[0])
#     top_matches = sim_scores[:top_k]

#     print(f"\n Match Explanation between {user1['name']} and {user2['name']}:")

#     for idx, (score, qa1, qa2) in enumerate(top_matches, 1):
#         print(f"\n🔹 Common Interest #{idx}:")
#         print(f" - {user1['name']}: {qa1}")
#         print(f" - {user2['name']}: {qa2}")
#         print(f"   → Similarity: {round(score * 100, 2)}%")

# if __name__ == "__main__":
#     male_user, female_user = find_male_and_female_users("output")
#     explain_match(male_user, female_user)
# import torch



import json
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load embedding model once
model = SentenceTransformer("all-MiniLM-L6-v2")


# ------------------ UTILITIES ------------------

def load_user(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def flatten_qa_pairs(user):
    """
    Safely flatten chat into Q/A strings.
    Returns empty list if chat is missing or malformed.
    """
    chat = user.get("chat")
    if not isinstance(chat, list):
        return []

    pairs = []
    for qa in chat:
        if "question" in qa and "answer" in qa:
            pairs.append(f"Q: {qa['question']} A: {qa['answer']}")
    return pairs


def load_all_users(folder="output"):
    users = []
    for fname in os.listdir(folder):
        if not fname.endswith(".json"):
            continue
        try:
            user = load_user(os.path.join(folder, fname))
            users.append(user)
        except Exception as e:
            print(f"[WARN] Skipping {fname}: {e}")
    return users


def split_by_gender(users):
    males = []
    females = []

    for u in users:
        gender = u.get("gender", "").lower()
        if gender == "male":
            males.append(u)
        elif gender == "female":
            females.append(u)

    return males, females


# ------------------ MATCH EXPLANATION ------------------

def explain_match(male, female, top_k=3):
    male_qas = flatten_qa_pairs(male)
    female_qas = flatten_qa_pairs(female)

    if not male_qas or not female_qas:
        return None  # silently skip broken profiles

    emb_m = model.encode(male_qas)
    emb_f = model.encode(female_qas)

    similarities = []

    for i, em in enumerate(emb_m):
        for j, ef in enumerate(emb_f):
            score = cosine_similarity([em], [ef])[0][0]
            similarities.append(
                (score, male_qas[i], female_qas[j])
            )

    similarities.sort(reverse=True, key=lambda x: x[0])
    return similarities[:top_k]


def explain_all_matches(folder="output", top_k=3):
    users = load_all_users(folder)
    males, females = split_by_gender(users)

    if not males or not females:
        print("[ERROR] Need at least one male and one female profile.")
        return

    for male in males:
        print(f"\n==============================")
        print(f"👨 {male.get('name', 'Unknown')} — MATCH INSIGHTS")
        print(f"==============================")

        for female in females:
            matches = explain_match(male, female, top_k)

            if not matches:
                continue

            print(f"\n With {female.get('name', 'Unknown')}:")

            for idx, (score, q1, q2) in enumerate(matches, 1):
                print(f"\n  🔹 Similarity #{idx}")
                print(f"   - {male['name']}: {q1}")
                print(f"   - {female['name']}: {q2}")
                print(f"     → Match Strength: {round(score * 100, 2)}%")


# ------------------ MAIN ------------------

if __name__ == "__main__":
    explain_all_matches(folder="output", top_k=3)
