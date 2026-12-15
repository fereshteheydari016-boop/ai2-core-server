
@app.get("/api/v1/books/{book_id}/preview")
def preview_book(book_id: str):

    if supabase is None:
        raise HTTPException(
            status_code=503,
            detail="اتصال به پایگاه داده برقرار نیست."
        )

    try:
        # پیدا کردن اطلاعات کتاب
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
                detail="کتاب مورد نظر در پایگاه داده پیدا نشد."
            )

        book = result.data[0]
        file_path = book.get("file_url")

        if not file_path:
            raise HTTPException(
                status_code=404,
                detail="آدرس فایل کتاب در جدول ثبت نشده است."
            )

        file_path = str(file_path).strip()

        # پشتیبانی از آدرس کامل و مسیر نسبی فایل
        if file_path.startswith("http://") or file_path.startswith("https://"):
            parsed = urlparse(file_path)
            path = unquote(parsed.path)

            marker = "/object/"

            if marker not in path:
                raise HTTPException(
                    status_code=400,
                    detail="ساختار آدرس فایل معتبر نیست."
                )

            storage_path = path.split(marker, 1)[1]
            parts = storage_path.split("/", 1)

            if len(parts) != 2 or parts[0] != "public" and parts[0] != "sign" and parts[0] != "authenticated":
                raise HTTPException(
                    status_code=400,
                    detail="آدرس فایل با ساختار Storage مطابقت ندارد."
                )

            bucket_and_file = parts[1].split("/", 1)

            if len(bucket_and_file) != 2 or bucket_and_file[0] != "textbooks":
                raise HTTPException(
                    status_code=400,
                    detail="نام مخزن فایل در آدرس صحیح نیست."
                )

            file_path = bucket_and_file[1]

        else:
            file_path = unquote(file_path)

            if file_path.startswith("textbooks/"):
                file_path = file_path[len("textbooks/"):]

        if (
            not file_path
            or file_path.startswith("/")
            or ".." in file_path.split("/")
        ):
            raise HTTPException(
                status_code=400,
                detail="مسیر فایل کتاب معتبر نیست."
            )

        print(f"Book ID: {book_id}")
        print(f"Storage bucket: textbooks")
        print(f"Storage file path: {file_path}")

        # دریافت فایل از Supabase Storage
        file_data = (
            supabase.storage
            .from_("textbooks")
            .download(file_path)
        )

        if not file_data:
            raise HTTPException(
                status_code=404,
                detail="فایل کتاب در Storage پیدا نشد یا خالی است."
            )

        # بررسی ساختار PDF
        if not file_data.startswith(b"%PDF"):
            raise HTTPException(
                status_code=422,
                detail="فایل دریافت‌شده یک PDF معتبر نیست."
            )

        # استخراج متن PDF
        pdf = PdfReader(BytesIO(file_data))

        if pdf.is_encrypted:
            raise HTTPException(
                status_code=422,
                detail="فایل PDF رمزگذاری شده است."
            )

        extracted_text = []

        for page_number, page in enumerate(pdf.pages[:10], start=1):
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

    except Exception as exc:
        print("TEXTBOOK PREVIEW ERROR")
        print("Error type:", type(exc).__name__)
        print("Error message:", str(exc))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="خواندن کتاب ناموفق بود. گزارش دقیق خطا در Render Logs ثبت شد."
        )
