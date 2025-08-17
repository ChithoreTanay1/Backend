import os
import random
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from PIL import Image

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Welcome to my API"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=[ "http://localhost:5173",
                    "http://localhost:8000"
                    ],  # dev only; lock this down in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# placeholder model loader
def load_models():
    # load torch / other models here once at startup
    return None

MODELS = load_models()


def dummy_score(image_path: str) -> float:
    # Replace this with real scoring (NIMA / CLIP) later
    return round(random.uniform(5.0, 9.5), 2)


@app.post("/upload")
async def upload_images(files: List[UploadFile] = File(...)):
    results = []
    for file in files:
        safe_name = file.filename
        file_path = os.path.join(UPLOAD_DIR, safe_name)
        with open(file_path, "wb") as f:
            f.write(await file.read())

        # verify image
        try:
            img = Image.open(file_path)
            img.verify()
        except Exception:
            results.append({"filename": file.filename, "error": "invalid_image"})
            continue

        score = dummy_score(file_path)
        results.append({"filename": file.filename, "score": score})

    # sort high -> low (optional)
    results.sort(key=lambda r: r.get("score", 0), reverse=True)
    return results