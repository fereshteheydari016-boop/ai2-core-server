

from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="AI 2",
    description="Educational AI Platform",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    message: str
    education_level: Optional[str] = "عمومی"
    mode: Optional[str] = "آموزشی"
    provider: Optional[str] = None


@app.get("/")
def home():
    return {
        "name": "AI 2",
        "status": "online",
        "message": "به هوش مصنوعی AI 2 خوش آمدید"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/v1/providers")
def providers():
    return {
        "architecture": "multi-engine",
        "providers": ["OpenAI", "Gemini", "Claude"],
        "connected": False
    }


@app.post("/api/v1/chat")
def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(400, "پیام خالی است")

    return {
        "assistant": "AI 2",
        "received_message": request.message,
        "education_level": request.education_level,
        "mode": request.mode,
        "provider": request.provider,
        "status": "received",
        "message": "درخواست دریافت شد؛ موتور هوش مصنوعی هنوز متصل نیست."
    }


@app.get("/api/v1/education")
def education():
    return {
        "features": [
            "آموزش همه مقاطع",
            "یادگیری ترکیبی",
            "یادگیری اکتشافی",
            "تمرین و ارزشیابی",
            "آموزش و پرورش تطبیقی",
            "مقایسه نظام‌های آموزشی کشورها"
        ]
    }
