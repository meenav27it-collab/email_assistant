import streamlit as st
from datetime import datetime
import uuid
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Email Campaign Drafting Assistant",
    page_icon="📧",
    layout="wide"
)

# ---------------- SESSION STATE ----------------
if "emails" not in st.session_state:
    st.session_state.emails = []

# ---------------- EMAIL GENERATOR ----------------
def generate_email(product, tone):
    if tone == "Friendly":
        return f"Hey there! 😊\n\nExcited about {product}! Hope you're doing great!"
    elif tone == "Formal":
        return f"Dear Sir/Madam,\n\nWe would like to inform you about {product}."
    elif tone == "Marketing":
        return f"🔥 Exclusive Offer on {product}!\nGrab it before it ends!"
    else:
        return f"Hello, here is information about {product}."

# ---------------- BACKGROUND STYLE ----------------
st.markdown("""
<style>
.stApp {
    background-color: #0b0f1a;
    color: white;
}
.card {
    background: #111827;
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0px 0px 10px rgba(255,255,255,0.05);
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<h1 style='text-align:center;
background: linear-gradient(90deg,#f58529,#dd2a7b,#8134af,#515bd4);
-webkit-background-clip:text;
-webkit-text-fill-color:transparent;
font-size:42px;'>
📧 MailGen Premium Dashboard
</h1>
""", unsafe_allow_html=True)

st.markdown("---")

# ---------------- STATS CARDS ----------------
col1, col2, col3, col4 = st.columns(4)

col1.markdown(f"<div class='card'>📨<br><h2>{len(st.session_state.emails)}</h2><p>Total Emails</p></div>", unsafe_allow_html=True)
col2.markdown("<div class='card'>🚀<br><h2>98%</h2><p>Success Rate</p></div>", unsafe_allow_html=True)
col3.markdown("<div class='card'>⚡<br><h2>5</h2><p>Active Campaigns</p></div>", unsafe_allow_html=True)
col4.markdown("<div class='card'>📊<br><h2>Live</h2><p>Status</p></div>", unsafe_allow_html=True)

st.markdown("---")

# ---------------- INPUT SECTION ----------------
st.subheader("📧 Generate Email")

product = st.text_input("Enter Product / Event")
tone = st.selectbox("Select Tone", ["Friendly", "Formal", "Marketing"])

if st.button("🚀 Generate Email"):
    if product:
        email_text = generate_email(product, tone)

        entry = {
            "id": str(uuid.uuid4()),
            "product": product,
            "tone": tone,
            "email": email_text,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        st.session_state.emails.append(entry)
        st.success("Email Generated Successfully! 🎉")
    else:
        st.warning("Please enter a product/event")

st.markdown("---")

# ---------------- GRAPH SECTION ----------------
st.subheader("📊 Email Activity Graph")

if st.session_state.emails:
    df = pd.DataFrame(st.session_state.emails)
    df["count"] = 1
    df_grouped = df.groupby("tone").count()["count"]

    fig, ax = plt.subplots()
    ax.bar(df_grouped.index, df_grouped.values)
    ax.set_title("Emails by Tone")
    st.pyplot(fig)
else:
    st.info("No data yet to show graph")

st.markdown("---")

# ---------------- SEARCH ----------------
st.subheader("🔍 Search Emails")
search = st.text_input("Search by product or tone")

filtered = [
    e for e in st.session_state.emails
    if search.lower() in e["product"].lower()
    or search.lower() in e["tone"].lower()
] if search else st.session_state.emails

# ---------------- HISTORY ----------------
st.subheader("📜 Email Inbox Style History")

for i, e in enumerate(reversed(filtered)):
    with st.expander(f"📩 {e['product']} | {e['tone']} | {e['time']}"):
        st.code(e["email"])

        colA, colB = st.columns(2)

        with colA:
            if st.button(f"🔁 Regenerate {i}"):
                e["email"] = generate_email(e["product"], e["tone"])
                st.rerun()

        with colB:
            if st.button(f"🗑 Delete {i}"):
                st.session_state.emails.remove(e)
                st.rerun()

st.markdown("---")

# ---------------- DOWNLOAD ----------------
if st.session_state.emails:
    txt_data = ""
    for e in st.session_state.emails:
        txt_data += f"{e['time']} | {e['product']} | {e['tone']}\n{e['email']}\n\n"

    st.download_button(
        "📥 Download Emails (TXT)",
        txt_data,
        file_name="MailGen_Emails.txt"
    )