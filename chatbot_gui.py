import streamlit as st
import PyPDF2
import requests
import os
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی
load_dotenv()
api_key = os.getenv("TOGETHER_API_KEY")
api_url = "https://api.together.xyz/v1/chat/completions"

# تابع پرسش از API
def ask_together(pdf_text, question):
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    messages = [
        {"role": "system", "content": "تو یک مشاور حرفه‌ای هستی، فقط بر اساس محتوای زیر پاسخ می‌دی، و فقط به زبان فارسی پاسخ بده."},
        {"role": "user", "content": f"{pdf_text}\n\nسوال من: {question}"}
    ]

    data = {
        "model": "mistralai/Mixtral-8x7B-Instruct-v0.1",
        "messages": messages,
        "max_tokens": 500,
        "temperature": 0.7
    }

    response = requests.post(api_url, headers=headers, json=data)

    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return f"❌ خطای API: {response.status_code} - {response.text}"

# تنظیمات اولیه Streamlit
st.set_page_config(page_title="📄  ربات روشن گلد  PDF", layout="centered")
st.title(" ABROSHAN GOLD ")

# نگهداری تاریخچه چت
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# آپلود فایل PDF
uploaded_file = st.file_uploader("🗂 فایل PDF راهنمای فروش رو آپلود کن", type="pdf")

# ادامه فقط در صورت آپلود فایل
if uploaded_file is not None:
    # خواندن مستقیم PDF از فایل آپلودی (بدون ذخیره روی دیسک)
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    pdf_text = ""
    for page in pdf_reader.pages:
        pdf_text += page.extract_text()

    st.success("✅ فایل با موفقیت خوانده شد.")

    # ورودی سوال
    question = st.text_input("❓ سوالت رو بنویس:")

    if st.button("📤 ارسال سوال") and question:
        with st.spinner("در حال دریافت پاسخ..."):
            answer = ask_together(pdf_text, question)

        # ذخیره در تاریخچه
        st.session_state.chat_history.append((question, answer))

# نمایش تاریخچه گفتگو
if st.session_state.chat_history:
    st.subheader("📜 تاریخچه گفتگو")
    for i, (q, a) in enumerate(st.session_state.chat_history, 1):
        st.markdown(f"❓ سوال {i}: {q}")
        st.markdown(f"🧠 پاسخ: {a}")