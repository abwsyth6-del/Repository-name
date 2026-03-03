from fastapi import FastAPI, UploadFile, File
import shutil
import os
from brain import diagnose

app = FastAPI()


@app.post("/scan/")
async def scan_xray(file: UploadFile = File(...)):
    # حفظ الصورة المؤقتة القادمة من الطبيب
    with open("temp_xray.jpg", "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # إرسالها للمخ للتشخيص
    result = diagnose("temp_xray.jpg")

    # حذف الصورة المؤقتة بعد الفحص للخصوصية
    os.remove("temp_xray.jpg")

    return {"status": "success", "diagnosis": result}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)