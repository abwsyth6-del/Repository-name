import streamlit as st
import requests
from PIL import Image
from fpdf import FPDF
import datetime

# إعدادات واجهة المستخدم
st.set_page_config(page_title="AI Medical Dashboard", layout="centered")


# دالة إنشاء التقرير (تم تعديل الترميز هنا)
def generate_pdf(result_text, image_path):
    pdf = FPDF()
    pdf.add_page()

    # عنوان التقرير
    pdf.set_font("Arial", 'B', 20)
    pdf.cell(200, 20, txt="Medical Diagnosis Report", ln=True, align='C')
    pdf.ln(10)

    # تفاصيل التقرير
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)

    # تحويل النتيجة للإنجليزية للتقرير فقط لتجنب خطأ الـ Latin-1
    english_result = "Infection / Positive" if "مصاب" in result_text else "Normal / Negative"
    pdf.cell(200, 10, txt=f"Diagnosis Result: {english_result}", ln=True)
    pdf.ln(10)

    # إضافة صورة الأشعة للتقرير
    pdf.image(image_path, x=50, w=100)
    pdf.ln(10)

    # ملاحظة طبية
    pdf.set_font("Arial", 'I', 10)
    pdf.multi_cell(0, 10,
                   txt="Notice: This analysis was performed by an AI system. Please review it with a specialist doctor.")

    return pdf.output(dest='S').encode('latin-1')


# تصميم الواجهة العربية
st.title("🏥 نظام التحليل الطبي وإصدار التقارير")
st.write("ارفع صورة الأشعة السينية (X-ray) للحصول على فحص ذكي وتقرير PDF.")

file = st.file_uploader("اختر ملف الصورة...", type=["jpg", "png", "jpeg"])

if file:
    img = Image.open(file)
    st.image(img, caption="الصورة المرفوعة للفحص", use_container_width=True)

    if st.button("بدء التحليل وإعداد التقرير"):
        with st.spinner("جاري فحص الصورة..."):
            # حفظ مؤقت للصورة لاستخدامها في التقرير
            with open("temp_scan.jpg", "wb") as f:
                f.write(file.getbuffer())

            # إرسال الصورة للمحرك (FastAPI)
            try:
                files = {"file": file.getvalue()}
                response = requests.post("http://127.0.0.1:8000/scan/", files=files)

                if response.status_code == 200:
                    res = response.json()
                    diagnosis = res['diagnosis']

                    # إظهار النتيجة بالعربية في المتصفح
                    st.success(f"النتيجة النهائية: {diagnosis}")

                    # إنشاء زر تحميل التقرير
                    pdf_bytes = generate_pdf(diagnosis, "temp_scan.jpg")
                    st.download_button(
                        label="📥 تحميل التقرير الطبي (PDF)",
                        data=pdf_bytes,
                        file_name="Medical_Report.pdf",
                        mime="application/pdf"
                    )
                else:
                    st.error("المحرك (main.py) لا يستجيب. تأكد من تشغيله.")
            except Exception as e:
                st.error("حدث خطأ في الاتصال بالسيرفر.")