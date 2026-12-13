
import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client
from groq import Groq

app = FastAPI(
    title="AI 2",
    description="Educational AI Platform",
    version="1.3.0"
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


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="کلید موتور هوش مصنوعی تنظیم نشده است."
        )

    return Groq(api_key=api_key)


@app.get("/")
def home():
    return {
        "name": "AI 2",
        "status": "online",
        "version": "1.3.0",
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

    try:
        client = get_groq_client()

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "تو AI 2 هستی؛ یک دستیار آموزشی هوشمند. "
                        "به زبان کاربر، دقیق و قابل فهم پاسخ بده."
                    )
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ],
            max_tokens=700
        )

        answer = response.choices[0].message.content or ""

        return {
            "assistant": "AI 2",
            "status": "success",
            "ai_connected": True,
            "provider": "Groq",
            "message": answer
        }

    except HTTPException:
        raise
    except Exception as error:
        print("Groq chat failed:", repr(error))
        raise HTTPException(
            status_code=502,
            detail="ارتباط با موتور هوش مصنوعی برقرار نشد."
        )


@app.post("/api/v1/learn")
def learn(request: LearnRequest):
    if not request.topic.strip():
        raise HTTPException(
            status_code=400,
            detail="موضوع آموزشی را وارد کنید."
        )

    try:
        client = get_groq_client()

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "تو معلم هوشمند AI 2 هستی. "
                        "درس را متناسب با پایه تحصیلی، ساده، دقیق "
                        "و مرحله‌به‌مرحله آموزش بده. "
                        "مثال، تمرین و پرسش پایانی ارائه کن."
                    )
                },
                {
                    "role": "user",
                    "content": f"""
مقطع: {request.education_level}
پایه: {request.grade}
درس: {request.subject}
موضوع: {request.topic}
هدف یادگیری: {request.learning_goal}
روش تدریس: {request.teaching_method}
سؤال دانش‌آموز: {request.question or "ندارد"}

یک درس کامل و جذاب طراحی کن.
شامل:
۱. هدف‌های یادگیری
۲. توضیح ساده درس
۳. مثال کاربردی
۴. تمرین
۵. پرسش پایانی
"""
                }
            ],
            max_tokens=1200
        )

        return {
            "success": True,
            "system": "AI 2",
            "ai_connected": True,
            "provider": "Groq",
            "education_level": request.education_level,
            "grade": request.grade,
            "subject": request.subject,
            "topic": request.topic,
            "lesson": response.choices[0].message.content or ""
        }

    except HTTPException:
        raise
    except Exception as error:
        print("Learning request failed:", repr(error))
        raise HTTPException(
            status_code=502,
            detail="در تولید درس خطایی رخ داد."
        )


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
        "real_ai_connected": bool(
            os.environ.get("GROQ_API_KEY", "").strip()
        ),
        "database_configured": supabase is not None
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
