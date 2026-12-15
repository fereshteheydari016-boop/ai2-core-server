
import os
import traceback
from io import BytesIO
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client
from groq import Groq
from pypdf import PdfReader


app = FastAPI(
    title="AI 2",
    description="Educational AI Platform",
    version="1.4.2"
)

supabase: Optional[Client] = None


# -----------------------------
# DATABASE CONNECTION
# -----------------------------

@app.on_event("startup")
def connect_supabase():
    global supabase

    url = os.getenv("SUPABASE_URL", "").strip()

    key = (
        os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
        or os.getenv("SUPABASE_SERVER_KEY", "").strip()
        or os.getenv("SUPABASE_ANON_KEY", "").strip()
    )

    if not url or not key:
        print("Supabase environment variables are missing")
        return

    try:
        supabase = create_client(url, key)
        print("Supabase client initialized")

    except Exception:
        supabase = None
        print("Supabase initialization failed:")
        traceback.print_exc()


# -----------------------------
# DATA MODELS
# -----------------------------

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


# -----------------------------
# AI ENGINE
# -----------------------------

def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="کلید موتور هوش مصنوعی تنظیم نشده است."
        )

    return Groq(api_key=api_key)


# -----------------------------
# HOME
# -----------------------------

@app.get("/")
def home():
    return {
        "name": "AI 2",
        "status": "online",
        "version": "1.4.2",
        "message": "به هوش مصنوعی AI 2 خوش آمدید",
        "mode": "free_demo"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# -----------------------------
# DATABASE STATUS
# -----------------------------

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

    except Exception:
        print("Supabase database error:")
        traceback.print_exc()

        return {
            "connected": False,
            "message": "Database connection could not be verified"
        }


# -----------------------------
# AI PROVIDERS
# -----------------------------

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

    except Exception:
        print("Providers error:")
        traceback.print_exc()

        return {
            "architecture": "multi-engine",
            "providers": [],
            "connected": False
        }


# -----------------------------
# CHAT
# -----------------------------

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

    except Exception:
        print("Groq chat failed:")
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail="ارتباط با موتور هوش مصنوعی برقرار نشد."
        )


# -----------------------------
# EDUCATIONAL LESSON GENERATION
# -----------------------------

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

    except Exception:
        print("Learning request failed:")
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail="در تولید درس خطایی رخ داد."
        )


# -----------------------------
# TEXTBOOK PDF READER
# -----------------------------

@app.get("/api/v1/books/{book_id}/preview")
def preview_book(book_id: str):

    if supabase is None:
        raise HTTPException(
            status_code=503,
            detail="اتصال به پایگاه داده برقرار نیست."
        )

    try:
        result = (
            supabase.table("books")
            .select("*")
            .eq("id", book_id)
            .limit(1)
            .execute()
        )

        if not result.data:
            raise HTTPException(
                status_code=404,
                detail="کتاب مورد نظر پیدا نشد."
            )

        book = result.data[0]
        file_path = book.get("file_url")

        if not file_path:
            raise HTTPException(
                status_code=404,
                detail="مسیر فایل کتاب ثبت نشده است."
            )

        file_path = file_path.strip()

        if file_path.startswith("textbooks/"):
            file_path = file_path[len("textbooks/"):]

        if (
            not file_path
            or file_path.startswith("/")
            or "://" in file_path
            or ".." in file_path
        ):
            raise HTTPException(
                status_code=400,
                detail="مسیر فایل کتاب معتبر نیست."
            )

        print("Downloading textbook:", file_path)

        file_data = (
            supabase.storage
            .from_("textbooks")
            .download(file_path)
        )

        if not file_data:
            raise HTTPException(
                status_code=404,
                detail="فایل کتاب خالی یا پیدا نشده است."
            )

        pdf = PdfReader(BytesIO(file_data))

        extracted_text = []

        for page_number, page in enumerate(
            pdf.pages[:10],
            start=1
        ):
            page_text = page.extract_text() or ""

            extracted_text.append(
                f"صفحه {page_number}:\n{page_text}"
            )

        preview = "\n\n".join(extracted_text)

        return {
            "success": True,
            "book": book.get("title", "کتاب درسی"),
            "grade": book.get("grade"),
            "subject": book.get("subject"),
            "total_pages": len(pdf.pages),
            "preview_pages": min(10, len(pdf.pages)),
            "preview": preview[:12000]
        }

    except HTTPException:
        raise

    except Exception:
        print("PDF extraction failed:")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="خواندن فایل کتاب با خطا مواجه شد."
        )


# -----------------------------
# EDUCATION FEATURES
# -----------------------------

@app.get("/api/v1/education")
def education():
    return {
        "features": [
            "آموزش همه مقاطع",
            "یادگیری ترکیبی",
            "یادگیری اکتشافی",
            "تمرین و ارزشیابی",
            "آموزش و پرورش تطبیقی",
            "مقایسه نظام‌های آموزشی کشورها",
            "خواندن کتاب‌های درسی PDF"
        ]
    }


# -----------------------------
# SYSTEM INFORMATION
# -----------------------------

@app.get("/api/v1/system")
def system_info():

    return {
        "name": "AI 2",
        "architecture": "multi-engine",
        "mode": "free_demo",
        "version": "1.4.2",
        "real_ai_connected": bool(
            os.environ.get("GROQ_API_KEY", "").strip()
        ),
        "database_configured": supabase is not None
    }


# -----------------------------
# SERVER
# -----------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
