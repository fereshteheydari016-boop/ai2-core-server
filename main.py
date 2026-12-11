
import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client
from groq import Groq

app = FastAPI(
    title="AI 2",
    description="Educational AI Platform",
    version="1.2.0"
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
    

class LearnRequest(BaseModel):
    education_level: str = "ابتدایی"
    grade: str = "ششم"
    subject: str = "علوم"
    topic: str
    question: Optional[str] = None
    learning_goal: str = "یادگیری عمیق"
    teaching_method: str = "ترکیبی"


@app.get("/")
def home():
    return {
        "name": "AI 2",
        "status": "online",
        "version": "1.2.0",
        "message": "به هوش مصنوعی AI 2 خوش آمدید",
        "mode": "free_demo"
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
    if supabase is None:
        return {
            "architecture": "multi-engine",
            "providers": [],
            "connected": False
        }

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
            "providers": [],
            "connected": False
        }



@app.post("/api/v1/chat")
def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="پیام خالی است"
        )

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="کلید هوش مصنوعی تنظیم نشده است."
        )

    try:
        
client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            client = Groq(api_key=api_key)

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "تو AI 2 هستی؛ یک دستیار آموزشی هوشمند. "
                        "پاسخ‌ها را متناسب با مقطع تحصیلی کاربر، "
                        "ساده، دقیق و آموزشی ارائه کن. "
                        "در صورت نیاز مثال و تمرین بده."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"مقطع تحصیلی: {request.education_level}\n"
                        f"حالت: {request.mode}\n"
                        f"پیام: {request.message}"
                    )
                }
            ],
            max_tokens=700
        )

        answer = response.choices[0].message.content or ""

        return {
            "assistant": "AI 2",
            "status": "success",
            "ai_connected": True,
            "provider": "OpenAI",
            "message": answer
        }

    except Exception as error:
        print("AI request failed:", repr(error))
        raise HTTPException(
            status_code=502,
            detail="ارتباط با موتور هوش مصنوعی برقرار نشد."
        )



@app.post("/api/v1/learn")
def learn(request: LearnRequest):
    topic = request.topic.strip()

    if not topic:
        raise HTTPException(
            status_code=400,
            detail="موضوع آموزشی را وارد کنید."
        )

    return {
        "success": True,
        "system": "AI 2",
        "mode": "free_demo",
        "ai_connected": False,
        "education_level": request.education_level,
        "grade": request.grade,
        "subject": request.subject,
        "topic": topic,
        "learning_goal": request.learning_goal,
        "teaching_method": request.teaching_method,
        "lesson": {
            "title": f"آموزش موضوع: {topic}",
            "steps": [
                "۱. معرفی موضوع با زبان ساده",
                "۲. بررسی مثال از زندگی روزمره",
                "۳. یادگیری نکات اصلی",
                "۴. انجام تمرین"
            ],
            "practice": [
                f"موضوع «{topic}» را توضیح دهید.",
                "یک مثال مرتبط بنویسید.",
                "سه نکته مهم درس را بیان کنید."
            ]
        },
        "message": "طرح آموزشی آزمایشی آماده شد."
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


@app.get("/api/v1/system")
def system_info():
    return {
        "name": "AI 2",
        "architecture": "multi-engine",
        "mode": "free_demo",
        "real_ai_connected": bool(os.environ.get("OPENAI_API_KEY", "").strip()),
        "database_configured": supabase is not None
    }
