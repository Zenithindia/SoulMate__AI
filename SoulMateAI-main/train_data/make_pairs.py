import os
import json
import random
from embedder import embed_user, load_user
import numpy as np

def load_all_profiles(path="output"):
    users = []
    for file in os.listdir(path):
        if file.endswith(".json"):
            users.append(load_user(os.path.join(path, file)))
    return users

def cosine_sim(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def generate_pairs(users, save_path="train_data/pairs.jsonl"):
    with open(save_path, "w") as out:
        for i, u1 in enumerate(users):
            if u1["gender"] == "Male":
                for u2 in users:
                    if u2["gender"] == "Female":
                        v1, v2 = embed_user(u1), embed_user(u2)
                        score = cosine_sim(v1, v2)
                        label = 1 if score > 0.7 else 0
                        out.write(json.dumps({
                            "vec1": v1.tolist(),
                            "vec2": v2.tolist(),
                            "label": label
                        }) + "\n")
    print(f"✅ Pairs saved to {save_path}")
