import torch
import os
import json
from embedder import embed_user, load_user
from train_model import MatchModel
import numpy as np

def load_model(path="model/match_model.pt"):
    model = MatchModel(input_dim=384)
    model.load_state_dict(torch.load(path))
    model.eval()
    return model

def get_all_users(path="output"):
    if not os.path.exists(path):
        print(f"[WARN] No output folder found at '{path}'.")
        return []
    
    user_files = [f for f in os.listdir(path) if f.endswith(".json")]
    if not user_files:
        print(f"[WARN] No user profiles found in '{path}'.")
        return []
    
    users = []
    for f in user_files:
        try:
            users.append(load_user(os.path.join(path, f)))
        except Exception as e:
            print(f"[ERROR] Failed to load {f}: {e}")
    return users

def match_users():
    users = get_all_users()
    if not users:
        print("[ERROR] No users found to match.")
        return

    males = [u for u in users if u.get("gender") == "Male"]
    females = [u for u in users if u.get("gender") == "Female"]

    if not males or not females:
        print("[ERROR] Need at least one male and one female user to match.")
        return

    model = load_model()

    for m in males:
        mv = torch.tensor(embed_user(m)).unsqueeze(0)
        best_match = None
        best_score = -1

        for f in females:
            fv = torch.tensor(embed_user(f)).unsqueeze(0)
            with torch.no_grad():
                score = model(mv, fv).item()
            if score > best_score:
                best_score = score
                best_match = f

        print(f"\n[RESULT] {m['name']} best match: {best_match['name']} — Score: {round(best_score * 100, 2)}%")

def start_matching():
    print("[INFO] Starting user matching...")
    match_users()

if __name__ == "__main__":
    start_matching()
import torch