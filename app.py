import os
import textwrap
import requests
from bs4 import BeautifulSoup
import streamlit as st
from dotenv import load_dotenv

# ----------------------------------
# Config & Styles
# ----------------------------------
st.set_page_config(page_title="Fashion AI Assistant", page_icon="👗", layout="wide")

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY", "")

st.markdown(
    """
    <style>
      .big-title{font-size:34px;font-weight:800;letter-spacing:.3px}
      .subtle{color:#6b7280}
      .card{border:1px solid #eee;border-radius:18px;padding:16px;background:white}
      .pill{display:inline-block;padding:4px 10px;border-radius:999px;background:#fce7f3;color:#9d174d;font-size:12px;margin-right:8px}
      .mono{font-family: ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,"Liberation Mono","Courier New",monospace}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="big-title">Fashion AI Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="subtle">Virtual stylist • RAG • Modest-friendly</div>', unsafe_allow_html=True)
st.write("")

# ----------------------------------
# Sidebar — API key status
# ----------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    if API_KEY:
        st.success("✅ Gemini API key loaded from .env")
    else:
        st.error("⚠️ No Gemini API key found in .env")

    st.caption("Scraping is always ON. Blog file is optional context.")
    st.markdown("---")
    st.caption("Key is always loaded from `.env`, never shown here.")

# Guardrail: import only when key is present
GEN_AI = None
if API_KEY:
    try:
        import google.generativeai as genai
        genai.configure(api_key=API_KEY)
        GEN_AI = genai
    except Exception as e:
        st.sidebar.error(f"Gemini init failed: {e}")

# ----------------------------------
# Helpers — content, scraping, prompts
# ----------------------------------
DATA_DIR = "data"
BLOG_FILE = os.path.join(DATA_DIR, "fashion_blog.txt")

@st.cache_data(show_spinner=False)
def load_blog_text() -> str:
    """Load blog notes for extra context."""
    try:
        if os.path.exists(BLOG_FILE):
            return open(BLOG_FILE, "r", encoding="utf-8").read()
        return "(No blog file found. Only scraping will be used.)"
    except Exception as e:
        return f"(Error loading blog: {e})"

# --- Scraping ---
HEADERS = {"User-Agent": "Mozilla/5.0"}

def clean_text(t: str) -> str:
    return t.strip().replace("\n", " ") if t else ""

@st.cache_data(show_spinner=True)
def fetch_khaadi(limit=10):
    try:
        url = "https://www.khaadi.com/pk/woman.html"
        res = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(res.text, "html.parser")
        items = []
        for p in soup.select(".product-item-info")[:limit]:
            name = clean_text(p.select_one(".product-item-name").text if p.select_one(".product-item-name") else "")
            price = clean_text(p.select_one(".price").text if p.select_one(".price") else "")
            items.append({"brand": "Khaadi", "name": name, "price": price, "url": url})
        return items
    except Exception:
        return []

@st.cache_data(show_spinner=True)
def fetch_sapphire(limit=10):
    try:
        url = "https://pk.sapphireonline.pk/collections/women"
        res = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(res.text, "html.parser")
        items = []
        for p in soup.select(".product-card")[:limit]:
            name = clean_text(p.select_one(".product-card-title").text if p.select_one(".product-card-title") else "")
            price = clean_text(p.select_one(".price").text if p.select_one(".price") else "")
            items.append({"brand": "Sapphire", "name": name, "price": price, "url": url})
        return items
    except Exception:
        return []

@st.cache_data(show_spinner=True)
def fetch_ethnic(limit=10):
    try:
        url = "https://www.ethnic.pk/collections/women"
        res = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(res.text, "html.parser")
        items = []
        for p in soup.select(".grid-product__content")[:limit]:
            name = clean_text(p.select_one(".grid-product__title").text if p.select_one(".grid-product__title") else "")
            price = clean_text(p.select_one(".grid-product__price").text if p.select_one(".grid-product__price") else "")
            items.append({"brand": "Ethnic", "name": name, "price": price, "url": url})
        return items
    except Exception:
        return []

@st.cache_data(show_spinner=True)
def fetch_j(limit=10):
    try:
        url = "https://www.junaidjamshed.com/woman.html"
        res = requests.get(url, headers=HEADERS, timeout=20)
        soup = BeautifulSoup(res.text, "html.parser")
        items = []
        for p in soup.select(".product-item-info")[:limit]:
            name = clean_text(p.select_one(".product-item-name").text if p.select_one(".product-item-name") else "")
            price = clean_text(p.select_one(".price").text if p.select_one(".price") else "")
            items.append({"brand": "J.", "name": name, "price": price, "url": url})
        return items
    except Exception:
        return []

@st.cache_data(show_spinner=False)
def get_catalog():
    """Always fetch scraped catalog. Never use samples."""
    data = fetch_khaadi(8) + fetch_sapphire(8) + fetch_ethnic(8) + fetch_j(8)
    return data  # may be empty

# ----------------------------------
# Tabs
# ----------------------------------
rag_tab, stylist_tab, trends_tab = st.tabs(["RAG Chat", "Virtual Stylist", "Trends"])

# ----------------- RAG Chat -----------------
with rag_tab:
    st.markdown("#### Ask anything about outfits, fabrics, seasons, brand guides")
    q = st.text_input("Your question", placeholder="e.g., Suggest breathable outfits for Karachi summer")
    if st.button("Ask", key="ask_btn"):
        if not GEN_AI:
            st.error("No Gemini API key found. Add it to .env file.")
        elif not q.strip():
            st.warning("Type a question first.")
        else:
            kb_text = load_blog_text()
            catalog = get_catalog()
            catalog_text = "\n".join([f"- {i['brand']}: {i['name']} ({i.get('price','')})" for i in catalog]) or "(No items scraped.)"

            prompt = f"""
            You are a Pakistani virtual stylist. Be concise and practical.

            USER QUESTION:
            {q}

            CONTEXT — BLOG NOTES:
            {kb_text}

            CONTEXT — CATALOG:
            {catalog_text}

            TASK:
            - Answer using the context above when possible.
            - Suggest 3 outfits with specific items and fabrics.
            - If female, add hijab color tips.
            - Mention 2–3 matching items from the catalog (brand | item) if available.
            - Keep it under 160 words.
            """
            try:
                model = GEN_AI.GenerativeModel("gemini-1.5-flash")
                resp = model.generate_content(prompt)
                st.markdown(f"""
                <div class='card'>
                  <div class='pill'>Answer</div>
                  <div>{resp.text}</div>
                </div>
                """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Gemini error: {e}")

# ----------------- Virtual Stylist -----------------
with stylist_tab:
    st.markdown("#### Personalized outfit suggestions")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        gender = st.selectbox("Gender", ["female", "male", "unisex"])
        skin = st.selectbox("Skin tone", ["fair", "wheatish", "medium", "olive", "brown", "deep"])
    with col2:
        season = st.selectbox("Season", ["summer", "spring", "autumn", "winter"])
        budget = st.selectbox("Budget", ["low", "medium", "high"])
    with col3:
        occasion = st.selectbox("Occasion", ["casual", "office", "party", "eid/wedding"])    
        style = st.selectbox("Style", ["modest (shalwar/abaya)", "asian fusion", "western"]) 
    with col4:
        height = st.number_input("Height (cm)", 120, 210, 165)
        weight = st.number_input("Weight (kg)", 35, 160, 60)

    if st.button("Get Recommendations", key="stylist_btn"):
        if not GEN_AI:
            st.error("No Gemini API key found. Add it to .env file.")
        else:
            hint = f"[style:{style} | skin:{skin} | h:{height} | w:{weight}]"
            catalog = get_catalog()
            catalog_text = "\n".join([f"- {i['brand']}: {i['name']} ({i.get('price','')})" for i in catalog]) or "(No items scraped.)"

            prompt = f"""
            You are a Pakistani virtual stylist. Create 3 complete looks.

            Gender: {gender}
            Season: {season}
            Budget: {budget}
            Occasion: {occasion}
            Extra: {hint}

            CONTEXT — SCRAPED CATALOG:
            {catalog_text}

            Requirements:
            - Use items common in PK brands (Khaadi, Sapphire, Ethnic, J.).
            - Name fabrics (lawn, cotton, chiffon, khaddar, etc.).
            - If female, include hijab/scarf color for each look.
            - Keep text scannable with bullets.
            """
            try:
                model = GEN_AI.GenerativeModel("gemini-1.5-flash")
                resp = model.generate_content(prompt)
                st.markdown(
                    f"""
                    <div class='card'>
                      <div class='pill'>Looks</div>
                      <div>{resp.text}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            except Exception as e:
                st.error(f"Gemini error: {e}")

# ----------------- Trends (placeholder) -----------------
with trends_tab:
    st.markdown("#### Brand & Social Trends (placeholder)")
    st.info(
        "Future plan: fetch Instagram/Twitter hashtags (#modestfashion, #eidcollection), brand blog highlights, top colors & items."
    )

# Footer
st.caption("Made simple — RAG with scraping + optional blog file. API key is hidden and loaded only from .env 🎀")
