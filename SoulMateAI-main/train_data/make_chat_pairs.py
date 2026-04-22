import os, json
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def load_users(folder="output"):
    users = []
    for file in os.listdir(folder):
        if file.endswith(".json"):
            with open(os.path.join(folder, file)) as f:
                users.append(json.load(f))
    return users

def flatten_chat(chat_history):
    return " ".join([f"Q: {item['question']} A: {item['answer']}" for item in chat_history])

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def make_training_pairs(users, out_path="train_data/pairs.jsonl"):
    os.makedirs("train_data", exist_ok=True)
    with open(out_path, "w") as out:
        for user1 in users:
            for user2 in users:
                if user1["user_id"] == user2["user_id"]:
                    continue
                if user1["gender"] == user2["gender"]:
                    continue

                text1 = flatten_chat(user1["chat_history"])
                text2 = flatten_chat(user2["chat_history"])

                emb1 = model.encode(text1)
                emb2 = model.encode(text2)
                sim = cosine_similarity(emb1, emb2)

                label = 1 if sim > 0.7 else 0

                out.write(json.dumps({
                    "vec1": emb1.tolist(),
                    "vec2": emb2.tolist(),
                    "label": label
                }) + "\n")

    print(f" Training data written to: {out_path}")
