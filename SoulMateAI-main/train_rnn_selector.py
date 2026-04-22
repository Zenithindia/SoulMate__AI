import torch
import torch.nn as nn
import torch.optim as optim
import json
import os
from torch.utils.data import Dataset, DataLoader


# Automatically generate label encoder
level_names = [
    "Level 1",
    "Level 2",
    "Level 3",
    "Level 4",
    "Level 5",
    "Level 6",
    "Level 7"
]

label_encoder = {level: idx for idx, level in enumerate(level_names)}
os.makedirs("model", exist_ok=True)
with open("model/label_encoder.json", "w") as f:
    json.dump(label_encoder, f, indent=2)

print("✅ label_encoder.json saved to model/")

class RNNLevelSelector(nn.Module):
    def __init__(self, input_size=384, hidden_size=128, num_layers=1, output_size=7):
        super(RNNLevelSelector, self).__init__()
        self.rnn = nn.GRU(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        # x: (batch_size, seq_len, input_size)
        out, _ = self.rnn(x)
        out = out[:, -1, :]  # last time step
        out = self.fc(out)
        return out

# Custom Dataset
class LevelDataset(Dataset):
    def __init__(self, path):
        self.samples = []
        with open(path, "r") as f:
            for line in f:
                item = json.loads(line)
                self.samples.append(item)

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        sample = self.samples[idx]
        sequence = torch.tensor(sample["sequence"], dtype=torch.float32)  # (seq_len, 384)
        label = torch.tensor(sample["label"], dtype=torch.long)
        return sequence, label

# Collate function to handle varying sequence lengths
def collate_fn(batch):
    sequences, labels = zip(*batch)
    lengths = [len(seq) for seq in sequences]
    max_len = max(lengths)
    padded = torch.zeros(len(sequences), max_len, 384)
    for i, seq in enumerate(sequences):
        padded[i, :len(seq)] = seq
    return padded, torch.tensor(labels)

def train():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"🔧 Training on: {device}")

    dataset = LevelDataset("train_data/level_training_vectors.jsonl")
    loader = DataLoader(dataset, batch_size=32, shuffle=True, collate_fn=collate_fn)

    model = RNNLevelSelector().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    for epoch in range(10):
        total_loss = 0
        for batch_x, batch_y in loader:
            batch_x, batch_y = batch_x.to(device), batch_y.to(device)

            output = model(batch_x)
            loss = criterion(output, batch_y)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        print(f"📘 Epoch {epoch+1} - Loss: {total_loss/len(loader):.4f}")

    os.makedirs("model", exist_ok=True)
    torch.save(model.state_dict(), "model/rnn_level_selector.pt")
    print("✅ RNN Level Selector model saved to model/rnn_level_selector.pt")

if __name__ == "__main__":
    train()
