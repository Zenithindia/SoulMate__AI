#  SoulMate AI — Intelligent Compatibility Matching System

SoulMate AI is an intelligent matchmaking engine that uses AI to deeply understand users through chat, embed their personalities, and find their most compatible match using a trained neural network. It also includes an advanced RAG-based chatbot powered by LangChain and Ollama (Mistral or similar models).

---

##  Features

-  Matchmaking engine with deep learning
-  Embedding-based user personality comparison
-  Dynamic chat intake with surface → emotional → future-goal questions
-  Feedback-based fine-tuning loop
-  RAG-powered chatbot trained on expert relationship psychology prompts
-  Local LLM support (Ollama + LangChain)

---

## 🛠 Tech Stack Used

| Component            | Tool / Library                      |
|----------------------|-------------------------------------|
| Embeddings           | `sentence-transformers`             |
| Model Training       | `PyTorch`                           |
| Chatbot + RAG        | `LangChain`, `FAISS`, `Ollama`      |
| LLM (offline)        | `mistral` via `Ollama`              |
| Question Storage     | `prompts/expert_questions.txt`      |
| Compatibility Scoring| `match_model.pt` (384-dim vector NN)|

---

## Folder Structure

SoulMate AI/
├── intake_chatbot.py            # Unified user intake + RAG chatbot
├── embedder.py                 # Converts profile JSONs into embeddings
├── train_model.py              # Trains the compatibility match model
├── run_match.py                # Runs full user-to-user matching
├── match_engine.py             # Logic to calculate best match score
├── match_explainer.py          # Explains why a match occurred
├── extract_questions.py        # Converts DOCX to questions.json
├── app.py                      # (Optional) Web UI integration base
│
├── prompts/
│   ├── breakup_factors.json    # Core breakup-aware question categories
│   └── expert_questions.txt    # Optional curated RAG question set
│
├── data/
│   ├── questions.json          # Intake questions loaded in terminal UI
│   └── report 2.docx           # Source file for extracting questions
│
├── train_data/
│   ├── pairs_chat.jsonl        # Raw pairs for training
│   └── pairs_vector.jsonl      # Embedded vector format
│
├── output/
│   └── *.json                  # Saved user profiles + summaries



 Installation & Requirements

1.  Python Requirements
pip install langchain langchain-community langchain-core
pip install langchainhub
pip install langchain-ollama
pip install sentence-transformers
pip install huggingface-hub
pip install faiss-cpu
pip install tiktoken
pip install pydantic==1.10.13

Ollama for LLMs (Mistral, Gemma)

Download from https://ollama.com/download, then run:
ollama pull gemma:2b
ollama run gemma:2b

Step 1: Extract Questions

python extract_questions.py  # Converts docx to questions.json

Step 2: Intake New User

python rag_chatbot.py  # RAG-based intake with summary

Step 3: Train Compatibility Model

python train_model.py  # Uses train_data/pairs_vector.jsonl

Step 4: Run Match Engine

python run_match.py  # Matches Male ↔ Female users

Step 5: Explain a Match