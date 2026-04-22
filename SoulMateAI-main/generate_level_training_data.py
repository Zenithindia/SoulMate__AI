import json
import random

# Generate 1000 synthetic level training vectors
data = []
for _ in range(1000):
    sequence_length = random.randint(1, 5)  # number of question embeddings so far
    sequence = [[round(random.uniform(0, 1), 4) for _ in range(384)] for _ in range(sequence_length)]
    label = random.randint(0, 6)  # next level to be asked (7 levels: 0 to 6)
    data.append({"sequence": sequence, "label": label})

# Save as JSONL
with open("train_data/level_training_vectors.jsonl", "w") as f:
    for entry in data:
        json.dump(entry, f)
        f.write("\n")

print("✅ 1000 training vectors saved to train_data/level_training_vectors.jsonl")
