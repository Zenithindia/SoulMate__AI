from sentence_transformers import SentenceTransformer
import json
import numpy as np
import os
os.environ["USE_TF"] = "0"  # Disables TensorFlow inside Hugging Face transformers

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_user(profile):
    text = " ".join(profile["answers"].values())
    return model.encode(text)

def load_user(filepath):
    with open(filepath, "r") as f:
        return json.load(f)
