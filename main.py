
import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client

app = FastAPI(
    title="AI 2",
    description="Educational AI Platform",
    version="1.1.1"
)

supabase: Optional[Client] = None


@app.on_event("startup")
def connect_supabase():
    global supabase

    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_ANON_KEY")

    if url and key:
        try:
            supabase = create_client(url, key)
            print("Supabase client initialized")
        except Exception as error:
            print("Supabase initialization failed:", repr(error))
    else:
        print("Supabase environment variables are missing")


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


@app.get("/api/v1/database-status")
def database_status():
    if supabase is None:
        return {
            "connected": False,
            "message": "Supabase is not configured"
        }

    try:
        supabase.table("providers").select("id").limit(1).execute()
        return {
            "connected": True,
            "message": "Supabase connection successful"
        }
    except Exception as error:
        print("Supabase database error:", repr(error))
        return {
            "connected": False,
            "message": "Database connection could not be verified"
        }


@app.get("/api/v1/providers")
def providers():
    if supabase is not None:
        try:
            result = supabase.table("providers").select("*").execute()
            return {
                "architecture": "multi-engine",
                "providers": result.data,
                "connected": True
            }
        except Exception as error:
            print("Providers error:", repr(error))

    return {
        "architecture": "multi-engine",
        "providers": ["OpenAI", "Gemini", "Claude"],
        "connected": False
    }


@app.post("/api/v1/chat")
def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="پیام خالی است"
        )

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

