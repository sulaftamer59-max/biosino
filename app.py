# app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

# =====================
# إعداد الواجهة واللغة
# =====================
st.set_page_config(page_title="📊 Business Analytics AI", layout="wide")

# اختيار اللغة
language = st.sidebar.selectbox("Language / اللغة", ["English", "عربي"])

texts = {
    "English": {
        "title": "📊 Business Analytics AI Assistant",
        "upload_file": "Upload your sales/product data (CSV or Excel)",
        "dashboard": "📈 Dashboard",
        "metrics": ["Total Sales", "Average Profit", "Top Selling Product", "Lowest Selling Product"],
        "suggestions": "💡 Suggestions",
        "no_data": "No data uploaded yet.",
        "export": "Export Report to Excel",
        "ai_assistant": "🤖 Ask AI Assistant",
        "ask_placeholder": "Type your question here (e.g., Which product sold the most?)",
        "send": "Send",
        "reply": "AI Answer"
    },
    "عربي": {
        "title": "📊 مساعد الذكاء الاصطناعي لتحليل الأعمال",
        "upload_file": "ارفع بيانات المبيعات/المنتجات (CSV أو Excel)",
        "dashboard": "📈 لوحة التحكم",
        "metrics": ["إجمالي المبيعات", "متوسط الربح", "أعلى منتج مبيعًا", "أقل منتج مبيعًا"],
        "suggestions": "💡 اقتراحات",
        "no_data": "لم يتم رفع أي بيانات بعد.",
        "export": "تصدير التقرير إلى Excel",
        "ai_assistant": "🤖 اسأل مساعد الذكاء الاصطناعي",
        "ask_placeholder": "اكتب سؤالك هنا (مثلاً: أي منتج الأكثر مبيعًا؟)",
        "send": "إرسال",
        "reply": "إجابة الذكاء الاصطناعي"
    }
}

t = texts[language]

st.title(t["title"])

# =====================
# رفع البيانات
# =====================
uploaded_file = st.file_uploader(t["upload_file"], type=["csv","xlsx"])
if uploaded_file:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    st.success("✅ Data loaded successfully!" if language=="English" else "✅ تم تحميل البيانات بنجاح!")
    st.dataframe(df)

    # =====================
    # Dashboard
    # =====================
    st.subheader(t["dashboard"])
    if "Quantity" in df.columns and "Unit Price" in df.columns:
        df["Total Price"] = df["Quantity"] * df["Unit Price"]
    else:
        st.warning("Columns 'Quantity' and 'Unit Price' are required." if language=="English" else "الأعمدة 'Quantity' و 'Unit Price' مطلوبة.")
        st.stop()

    # Metrics
    total_sales = df["Total Price"].sum()
    avg_profit = df["Total Price"].mean()
    top_product = df.loc[df["Total Price"].idxmax()]["Name"]
    lowest_product = df.loc[df["Total Price"].idxmin()]["Name"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(t["metrics"][0], f"{total_sales:.2f}")
    col2.metric(t["metrics"][1], f"{avg_profit:.2f}")
    col3.metric(t["metrics"][2], top_product)
    col4.metric(t["metrics"][3], lowest_product)

    # Plotly chart
    fig = px.bar(df, x="Name", y="Total Price", color="Total Price", title="Sales by Product")
    st.plotly_chart(fig, use_container_width=True)

    # =====================
    # Suggestions
    # =====================
    st.subheader(t["suggestions"])
    suggestions = []
    for idx, row in df.iterrows():
        if row["Total Price"] < avg_profit*0.5:
            suggestions.append(f"- Consider promoting or discounting '{row['Name']}'" if language=="English" else f"- فكر في ترويج أو خصم للمنتج '{row['Name']}'")
    if suggestions:
        st.write("\n".join(suggestions))
    else:
        st.write("No suggestions needed!" if language=="English" else "لا توجد اقتراحات حاليًا!")

    # =====================
    # Export to Excel
    # =====================
    if st.button(t["export"]):
        export_file = "business_report.xlsx"
        df.to_excel(export_file, index=False)
        st.success(f"{export_file} saved!" if language=="English" else f"تم حفظ {export_file}!")

    # =====================
    # AI Assistant (simple)
    # =====================
    st.subheader(t["ai_assistant"])
    if "messages" not in st.session_state:
        st.session_state.messages = []

    user_input = st.text_input(t["ask_placeholder"])
    if st.button(t["send"]):
        if user_input:
            # Simple rule-based AI
            reply = ""
            q = user_input.lower()
            if "most" in q or "top" in q or "الأكثر" in q or "أعلى" in q:
                reply = top_product
            elif "least" in q or "lowest" in q or "الأقل" in q or "أقل" in q:
                reply = lowest_product
            elif "total" in q or "إجمالي" in q:
                reply = f"{total_sales:.2f}"
            else:
                reply = "I can answer top/lowest/total sales questions!" if language=="English" else "يمكنني الإجابة عن أسئلة الأعلى/الأقل/إجمالي المبيعات فقط!"
            st.session_state.messages.append({"user": user_input, "reply": reply})
            st.experimental_rerun()

    for msg in st.session_state.messages:
        st.markdown(f"**You / أنت:** {msg['user']}")
        st.markdown(f"**{t['reply']}:** {msg['reply']}")

else:
    st.info(t["no_data"])
