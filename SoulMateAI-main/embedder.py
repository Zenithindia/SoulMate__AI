# from sentence_transformers import SentenceTransformer
# import json
# import numpy as np
# import os

# # Disable TensorFlow to avoid conflicts
# os.environ["USE_TF"] = "0"

# # Load sentence embedding model
# model = SentenceTransformer("all-MiniLM-L6-v2")

# def embed_user(profile):
#     """
#     Embeds user profile from either shallow (intake) or deep (RAG-based) format.
#     Supports both dict- and list-based answer formats.
#     """
#     if "answers" in profile:
#         if isinstance(profile["answers"], dict):  # Dict format
#             text = " ".join(profile["answers"].values())
#         elif isinstance(profile["answers"], list):  # List of Q/A pairs
#             text = " ".join([a["answer"] for a in profile["answers"]])
#         else:
#             raise ValueError(" Unknown 'answers' structure")
#     elif "chat" in profile:
#         text = " ".join([f"Q: {pair['question']} A: {pair['answer']}" for pair in profile["chat"]])
#     else:
#         raise ValueError(" Invalid profile format: missing 'answers' or 'chat'")

#     return model.encode(text)


# def load_user(filepath):
#     with open(filepath, "r", encoding="utf-8") as f:
#         return json.load(f)



from sentence_transformers import SentenceTransformer
import json
import numpy as np
import os

# Disable TensorFlow to avoid conflicts
os.environ["USE_TF"] = "0"

# Load sentence embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_user(profile):
    """
    Robust embedding for all profile versions:
    - RAG deep intake (chat)
    - Shallow intake (answers)
    - Summary-only fallback
    """

    text_chunks = []

    # Preferred: deep RAG chat
    if "chat" in profile and isinstance(profile["chat"], list):
        for pair in profile["chat"]:
            q = pair.get("question", "")
            a = pair.get("answer", "")
            text_chunks.append(f"Q: {q} A: {a}")

    # Shallow intake
    elif "answers" in profile:
        if isinstance(profile["answers"], dict):
            text_chunks.extend(profile["answers"].values())
        elif isinstance(profile["answers"], list):
            text_chunks.extend([a.get("answer", "") for a in profile["answers"]])

    # Fallback: summary only
    elif "summary" in profile:
        text_chunks.append(profile["summary"])

    else:
        raise ValueError("Profile has no embeddable text")

    final_text = " ".join(text_chunks).strip()

    if not final_text:
        raise ValueError("Empty profile text after processing")

    return model.encode(final_text)


def load_user(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
