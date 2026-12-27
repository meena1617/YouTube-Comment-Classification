from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import tensorflow as tf
from sentence_transformers import SentenceTransformer
from deep_translator import GoogleTranslator
import re
import requests
import os
from dotenv import load_dotenv

# loading env
load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

app = FastAPI()

# Load models
try:
    model = tf.keras.models.load_model("ANN.h5")
    label_encoder = joblib.load("label_encoder.pkl")

    # Load SentenceTransformer with HF token
    embed_model = SentenceTransformer(
        "all-MiniLM-L6-v2",
        use_auth_token=HF_TOKEN
    )

    translator = GoogleTranslator(source="auto", target="en")
except Exception as e:
    print("Model loading error:", e)
    raise e

# Helper functions
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def translate_text(text):
    try:
        return translator.translate(text)
    except Exception:
        return text

def get_youtube_comments(video_id):
    comments = []
    YOUTUBE_API_KEY = "your youtube api key" # mention the youtube api key here
    url = f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={video_id}&maxResults=100&key={YOUTUBE_API_KEY}"

    response = requests.get(url)
    data = response.json()

    for item in data.get("items", []):
        comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
        comments.append(comment)
    return comments

# api schema
class VideoRequest(BaseModel):
    video_id: str

#api endpoint
@app.post("/classify_comments")
def classify_comments(req: VideoRequest):
    comments = get_youtube_comments(req.video_id)
    results = {label: [] for label in label_encoder.classes_}

    for text in comments:
        cleaned = clean_text(text)
        translated = translate_text(cleaned)
        embedding = embed_model.encode([translated])
        pred = model.predict(embedding)
        label = label_encoder.inverse_transform([pred.argmax(axis=1)[0]])[0]
        results[label].append(text)

    return results


@app.get("/")
def root():
    return {"status": "Server running fine"}
