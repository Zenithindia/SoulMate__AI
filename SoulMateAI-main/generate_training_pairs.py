import os
import json
import random
from sentence_transformers import SentenceTransformer

# Constants
OUTPUT_DIR = "output"
TRAIN_FILE = "train_data/pairs_vector.jsonl"
MODEL_NAME = "all-MiniLM-L6-v2"

# Load Sentence Transformer model
model = SentenceTransformer(MODEL_NAME)

def flatten_chat(chat):
    """Concatenates Q&A pairs into a single string."""
    return " ".join([f"Q: {item['question']} A: {item['answer']}" for item in chat])

def load_profiles():
    """Loads deep profiles from output/ directory."""
    profiles = []
    for file in os.listdir(OUTPUT_DIR):
        if file.endswith("_deep_profile.json"):
            path = os.path.join(OUTPUT_DIR, file)
            with open(path, "r", encoding="utf-8") as f:
                profiles.append(json.load(f))
    return profiles

def generate_pairs(profiles, num_negatives=1):
    """Generates labeled training pairs (positive and negative)."""
    males = [p for p in profiles if p.get("gender", "").lower() == "male"]
    females = [p for p in profiles if p.get("gender", "").lower() == "female"]

    if not males or not females:
        print("⚠️ Not enough male and female profiles to generate pairs.")
        return []

    pairs = []

    for m in males:
        m_text = flatten_chat(m["chat"])
        m_vec = model.encode(m_text).tolist()

        # Random positive sample
        f = random.choice(females)
        f_text = flatten_chat(f["chat"])
        f_vec = model.encode(f_text).tolist()
        pairs.append({"vec1": m_vec, "vec2": f_vec, "label": 1})

        # Negative samples
        negative_candidates = [neg for neg in females if neg["name"] != f["name"]]
        random.shuffle(negative_candidates)
        for neg in negative_candidates[:num_negatives]:
            neg_vec = model.encode(flatten_chat(neg["chat"])).tolist()
            pairs.append({"vec1": m_vec, "vec2": neg_vec, "label": 0})

    return pairs

def save_pairs(pairs):
    """Saves the training pairs as a JSONL file."""
    if not pairs:
        print("❌ No training pairs to save.")
        return

    os.makedirs(os.path.dirname(TRAIN_FILE), exist_ok=True)
    with open(TRAIN_FILE, "w", encoding="utf-8") as f:
        for pair in pairs:
            f.write(json.dumps(pair) + "\n")

    print(f"✅ Saved {len(pairs)} training pairs to {TRAIN_FILE}")

if __name__ == "__main__":
    profiles = load_profiles()
    if not profiles:
        print("❌ No deep profiles found in output/")
    else:
        training_pairs = generate_pairs(profiles, num_negatives=2)  # 1 positive + 2 negative
        save_pairs(training_pairs)
