import torch
import torch.nn as nn
import torch.optim as optim
import json
import os

class MatchModel(nn.Module):
    def __init__(self, input_dim=384):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim * 2, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 1),
            nn.Sigmoid()
        )

    def forward(self, x1, x2):
        x = torch.cat([x1, x2], dim=1)
        return self.net(x)

def load_data(path="train_data/pairs_vector.jsonl"):
    X1, X2, Y = [], [], []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            if "vec1" in item and "vec2" in item:
                X1.append(item["vec1"])
                X2.append(item["vec2"])
                Y.append([item.get("label", 0)])  # Default to 0 if label missing
            elif "chat1" in item and "chat2" in item:
                from sentence_transformers import SentenceTransformer
                model = SentenceTransformer("all-MiniLM-L6-v2")

                def flatten_chat(chat):
                    return " ".join([f"Q: {q['question']} A: {q['answer']}" for q in chat])

                vec1 = model.encode(flatten_chat(item["chat1"])).tolist()
                vec2 = model.encode(flatten_chat(item["chat2"])).tolist()
                X1.append(vec1)
                X2.append(vec2)
                Y.append([item.get("label", 0)])
            else:
                continue
    return torch.tensor(X1, dtype=torch.float32), torch.tensor(X2, dtype=torch.float32), torch.tensor(Y, dtype=torch.float32)

def train():
    x1, x2, y = load_data()
    model = MatchModel()
    loss_fn = nn.BCELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    for epoch in range(20):
        model.train()
        optimizer.zero_grad()
        out = model(x1, x2)
        loss = loss_fn(out, y)
        loss.backward()
        optimizer.step()
        print(f"Epoch {epoch+1} — Loss: {loss.item():.4f}")

    os.makedirs("model", exist_ok=True)
    torch.save(model.state_dict(), "model/match_model.pt")
    print(" Model trained and saved to model/match_model.pt")

if __name__ == "__main__":
    train()
