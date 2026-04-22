import json
import os
from sentence_transformers import SentenceTransformer

# Avoid TensorFlow import issues
os.environ["USE_TF"] = "0"
os.environ["TRANSFORMERS_NO_TF"] = "1"

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Helper to flatten chat pair
def flatten_chat(chat):
    return " ".join([f"Q: {pair['question']} A: {pair['answer']}" for pair in chat])

# Use paths relative to current script
def process_pairs():
    base_dir = os.path.dirname(__file__)
    input_path = os.path.join(base_dir, "pairs_chat.jsonl")
    output_path = os.path.join(base_dir, "pairs_vector.jsonl")

    #  Create output directory if missing
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    #  Check if input file exists
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"[ERROR] Input file not found: {input_path}")

    with open(input_path, "r", encoding="utf-8") as fin, open(output_path, "w", encoding="utf-8") as fout:
        for line in fin:
            item = json.loads(line)
            chat1 = flatten_chat(item["chat1"])
            chat2 = flatten_chat(item["chat2"])

            vec1 = model.encode(chat1).tolist()
            vec2 = model.encode(chat2).tolist()

            fout.write(json.dumps({
                "vec1": vec1,
                "vec2": vec2,
                "label": item["label"]
            }) + "\n")

    print(f"[OK] Saved vectorized training data to {output_path}")

if __name__ == "__main__":
    process_pairs()
