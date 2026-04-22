import uuid
import json
import os

def get_basic_info():
    return {
        "user_id": str(uuid.uuid4())[:8],
        "name": input("Name: "),
        "gender": input("Gender (Male/Female): ").capitalize(),
        "age": int(input("Age: ")),
        "height_cm": int(input("Height (in cm): ")),
        "weight_kg": int(input("Weight (in kg): "))
    }

def get_deep_answers():
    with open("data/questions.json", "r", encoding="utf-8") as f:

        questions = json.load(f)
    
    answers = {}
    chat_history = []
    for q in questions:
        answers[q] = input(f"{q}\n> ")
    return answers,chat_history

def save_user_profile(profile):
    os.makedirs("output", exist_ok=True)
    path = f"output/user_{profile['user_id']}.json"
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    print(f" Saved user profile: {path}")

def run_intake():
    profile = get_basic_info()
    profile["answers"],profile["chat_history"] = get_deep_answers()
    save_user_profile(profile)
