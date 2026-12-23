
import os
import uuid
import shutil
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="MyVoice Music API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
def home():
    return {
        "app": "MyVoice Music",
        "status": "Сервер работает!"
    }

@app.post("/upload-vocal")
async def upload_vocal(
    audio: UploadFile = File(...),
    genre: str = Form("Pop"),
    mood: str = Form("Happy"),
    prompt: str = Form("")
):
    allowed = {
        ".mp3", ".wav", ".m4a", ".aac", ".ogg"
    }

    extension = Path(audio.filename or "").suffix.lower()

    if extension not in allowed:
        raise HTTPException(
            status_code=400,
            detail="Неподдерживаемый формат аудио"
        )

    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}{extension}"

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(audio.file, buffer)
    finally:
        await audio.close()

    return {
        "success": True,
        "file_id": file_id,
        "filename": file_path.name,
        "genre": genre,
        "mood": mood,
        "prompt": prompt,
        "message": "Вокал успешно загружен. Готов к подключению музыкального ИИ."
    }

@app.get("/health")
def health():
    return {"status": "ok"}
