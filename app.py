import json
import html
import re
import requests
import streamlit as st

st.set_page_config(
    page_title="Zomato / Swiggy Review Analyser",
    page_icon="🍽️",
    layout="wide"
)

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"

st.markdown(
    '''
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b0f14;
    --panel: #111722;
    --panel-2: #151d2b;
    --panel-3: #1a2433;
    --text: #f6f7fb;
    --muted: #98a2b3;
    --accent: #ff5722;
    --accent-2: #e23744;
    --border: rgba(255, 255, 255, 0.08);
    --shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at top left, rgba(255, 87, 34, 0.18), transparent 28%),
        radial-gradient(circle at right top, rgba(226, 55, 68, 0.14), transparent 24%),
        linear-gradient(180deg, #091019 0%, #0b0f14 42%, #070b10 100%);
    color: var(--text);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c1119 0%, #101725 100%);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: var(--text);
}

.block-container {
    max-width: 1240px;
    padding-top: 1.5rem;
    padding-bottom: 5rem;
}

.hero-shell {
    background: linear-gradient(135deg, rgba(255, 87, 34, 0.16), rgba(226, 55, 68, 0.09) 52%, rgba(255, 255, 255, 0.03));
    border: 1px solid var(--border);
    border-radius: 28px;
    padding: 24px 26px;
    box-shadow: var(--shadow);
}

.hero-grid {
    display: flex;
    align-items: center;
    gap: 18px;
}

.hero-icon {
    width: 70px;
    height: 70px;
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, rgba(255, 87, 34, 0.95), rgba(226, 55, 68, 0.92));
    box-shadow: 0 12px 30px rgba(255, 87, 34, 0.28);
    font-size: 2rem;
}

.hero-kicker {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 7px 12px;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 700;
    letter-spacing: 0.02em;
    color: #ffcfbf;
    background: rgba(255, 87, 34, 0.12);
    border: 1px solid rgba(255, 87, 34, 0.22);
    margin-bottom: 10px;
}

.hero-title {
    font-size: clamp(2rem, 4vw, 3.35rem);
    font-weight: 800;
    line-height: 1.05;
    margin-bottom: 8px;
    color: #ffffff;
}

.hero-subtitle {
    color: #c8d0dc;
    font-size: 1.02rem;
    line-height: 1.7;
    max-width: 760px;
}

.hero-meta {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-top: 16px;
}

.meta-pill {
    padding: 9px 13px;
    border-radius: 999px;
    font-size: 0.88rem;
    color: #e7edf7;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid var(--border);
}

.sidebar-brand {
    padding: 18px;
    border-radius: 24px;
    background: linear-gradient(180deg, rgba(255, 87, 34, 0.18), rgba(255, 87, 34, 0.06));
    border: 1px solid rgba(255, 87, 34, 0.22);
    margin-bottom: 16px;
}

.sidebar-title {
    font-size: 1.4rem;
    font-weight: 800;
    margin: 0;
}

.sidebar-subtitle {
    color: var(--muted);
    margin-top: 4px;
    font-size: 0.92rem;
}

.sidebar-card {
    padding: 16px;
    border-radius: 22px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid var(--border);
    margin-bottom: 14px;
}

.sidebar-label {
    color: var(--muted);
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 6px;
}

.sidebar-value {
    font-size: 1rem;
    font-weight: 600;
}

.stTextArea textarea {
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.04), rgba(255, 255, 255, 0.02)) !important;
    color: var(--text) !important;
    border: 1px solid rgba(255, 255, 255, 0.11) !important;
    border-radius: 22px !important;
    padding: 1rem !important;
    caret-color: var(--accent) !important;
    min-height: 280px !important;
}

.stTextArea textarea:focus {
    border-color: rgba(255, 87, 34, 0.6) !important;
    box-shadow: 0 0 0 1px rgba(255, 87, 34, 0.25), 0 20px 40px rgba(0, 0, 0, 0.2) !important;
}

.stButton button {
    width: 100%;
    border: none;
    border-radius: 16px;
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-2) 100%);
    color: #ffffff;
    font-weight: 800;
    padding: 0.85rem 1rem;
    box-shadow: 0 14px 28px rgba(255, 87, 34, 0.22);
    transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease;
}

.stButton button:hover {
    transform: translateY(-1px);
    filter: brightness(1.04);
    box-shadow: 0 18px 34px rgba(226, 55, 68, 0.3);
    color: #ffffff;
}

.stDownloadButton button {
    width: 100%;
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.11);
    background: rgba(255, 255, 255, 0.04);
    color: var(--text);
    font-weight: 700;
}

.ui-card {
    background: rgba(17, 23, 34, 0.88);
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 18px;
    box-shadow: var(--shadow);
}

.section-heading {
    font-size: 1.08rem;
    font-weight: 800;
    margin-bottom: 12px;
    color: #ffffff;
}

.section-subtle {
    color: var(--muted);
    font-size: 0.94rem;
    line-height: 1.65;
}

.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.14), transparent);
    margin: 1.2rem 0;
}

.metric-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
}

.metric-box {
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.04), rgba(255, 255, 255, 0.02));
    border: 1px solid var(--border);
    border-radius: 22px;
    padding: 18px;
    text-align: left;
}

.metric-label {
    color: var(--muted);
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 10px;
}

.metric-value {
    color: #ffffff;
    font-size: 1.2rem;
    font-weight: 800;
    line-height: 1.3;
}

.badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 13px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.9rem;
    border: 1px solid transparent;
}

.badge-positive { background: rgba(16, 185, 129, 0.15); color: #86efac; border-color: rgba(16, 185, 129, 0.24); }
.badge-negative { background: rgba(239, 68, 68, 0.15); color: #fca5a5; border-color: rgba(239, 68, 68, 0.24); }
.badge-neutral { background: rgba(148, 163, 184, 0.15); color: #cbd5e1; border-color: rgba(148, 163, 184, 0.22); }
.badge-mixed { background: rgba(250, 204, 21, 0.15); color: #fde68a; border-color: rgba(250, 204, 21, 0.22); }

.card-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
}

.full-span {
    grid-column: 1 / -1;
}

.result-card {
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.04), rgba(255, 255, 255, 0.02));
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 18px;
}

.result-title {
    font-size: 1rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 12px;
}

.result-text {
    color: #e7edf7;
    line-height: 1.75;
}

.chip-list {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.chip {
    padding: 8px 12px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid var(--border);
    color: #e7edf7;
    font-size: 0.92rem;
}

.good, .bad, .warn, .info {
    border-radius: 16px;
    padding: 11px 13px;
    margin: 8px 0;
    line-height: 1.5;
}

.good { background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.22); color: #d1fae5; }
.bad { background: rgba(239, 68, 68, 0.12); border: 1px solid rgba(239, 68, 68, 0.22); color: #fee2e2; }
.warn { background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.22); color: #ffedd5; }
.info { background: rgba(59, 130, 246, 0.12); border: 1px solid rgba(59, 130, 246, 0.22); color: #dbeafe; }

.small-muted {
    color: var(--muted);
    font-size: 0.92rem;
}

hr {
    border-color: rgba(255, 255, 255, 0.12);
}

@media (max-width: 900px) {
    .metric-grid,
    .card-grid {
        grid-template-columns: 1fr;
    }

    .hero-grid {
        align-items: flex-start;
    }

    .hero-icon {
        width: 60px;
        height: 60px;
    }
}
</style>
''', unsafe_allow_html=True)


def sentiment_badge_class(sentiment):
    normalized = str(sentiment).strip().lower()
    if normalized == "positive":
        return "badge-positive"
    if normalized == "negative":
        return "badge-negative"
    if normalized == "neutral":
        return "badge-neutral"
    return "badge-mixed"


def render_list_items(items, item_class):
    for item in items:
        st.markdown(f'<div class="{item_class}">{html.escape(str(item))}</div>', unsafe_allow_html=True)


def check_ollama_running():
    try:
        response = requests.get("http://localhost:11434", timeout=3)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def extract_json(text):
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        return json.loads(match.group())
    raise ValueError("Could not parse JSON from model response. Try temperature 0.1 or 0.2.")


def analyse_reviews_ollama(reviews_text, output_language, model_name, temperature):
    system_prompt = '''
You are an expert restaurant review analyst.
You convert unstructured customer reviews into a clean structured business report.
Return valid JSON only.
No markdown.
No explanation outside JSON.
'''
    user_prompt = f'''
Analyse these restaurant reviews from Zomato / Swiggy / Google reviews.

REVIEWS:
{reviews_text}

Return ONLY valid JSON in this exact format:
{{
  "overall_sentiment": "Positive / Neutral / Negative / Mixed",
  "estimated_rating_out_of_5": 4.2,
  "one_line_verdict": "short verdict",
  "summary": "short paragraph summary",
  "top_positives": ["point 1", "point 2", "point 3"],
  "top_negatives": ["point 1", "point 2", "point 3"],
  "customer_pain_points": ["point 1", "point 2", "point 3"],
  "business_suggestions": ["suggestion 1", "suggestion 2", "suggestion 3"],
  "best_for": ["family", "friends", "quick snack"],
  "keywords": ["food", "service", "ambience"]
}}

Output language: {output_language}
Keep the response practical, concise and useful.
'''
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "stream": False,
        "options": {"temperature": temperature}
    }
    response = requests.post(OLLAMA_CHAT_URL, json=payload, timeout=180)
    response.raise_for_status()
    raw_text = response.json()["message"]["content"]
    return extract_json(raw_text)


with st.sidebar:
    st.markdown(
        '''
        <div class="sidebar-brand">
            <div class="sidebar-title">🍽️ Review Analyser</div>
            <div class="sidebar-subtitle">Ollama + Qwen2.5:3b local intelligence for Zomato and Swiggy feedback.</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown(
        '''
        <div class="sidebar-card">
            <div class="sidebar-label">Model</div>
            <div class="sidebar-value">qwen2.5:3b</div>
            <div class="sidebar-subtitle" style="margin-top:8px;">Local Ollama endpoint: http://localhost:11434</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )

    model_name = st.selectbox(
        "Ollama Model",
        ["qwen2.5:3b", "llama3.2:1b", "llama3.2", "mistral"],
        index=0
    )

    output_language = st.selectbox(
        "Output Language",
        ["English", "Telugu", "Tenglish"],
        index=0
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.3,
        step=0.1,
        help="Low temperature gives more stable structured JSON output."
    )

    st.markdown(
        '''
        <div class="sidebar-card">
            <div class="sidebar-label">Quick Status</div>
            <div class="sidebar-value">Structured JSON Analysis</div>
            <div class="sidebar-subtitle" style="margin-top:8px;">Outputs sentiment, summary, positives, negatives, pain points, and suggestions.</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )

    if st.button("Clear Result"):
        st.session_state.pop("analysis_result", None)
        st.rerun()

    st.markdown(
        '''
        <div class="sidebar-card">
            <div class="sidebar-label">Setup Commands</div>
            <div class="sidebar-subtitle">Run these locally if the model is not present.</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )
    st.code("ollama pull qwen2.5:3b\nstreamlit run app.py", language="bash")

st.markdown(
    '''
    <div class="hero-shell">
        <div class="hero-grid">
            <div class="hero-icon">🍜</div>
            <div>
                <div class="hero-kicker">Powered by Ollama + Qwen2.5:3b</div>
                <div class="hero-title">Zomato / Swiggy Review Analyser</div>
                <div class="hero-subtitle">Turn raw restaurant reviews into a polished business summary with sentiment, highlights, pain points, and actions in one clean view.</div>
                <div class="hero-meta">
                    <div class="meta-pill">Local-first AI</div>
                    <div class="meta-pill">Structured JSON output</div>
                    <div class="meta-pill">Food review insights</div>
                </div>
            </div>
        </div>
    </div>
    ''',
    unsafe_allow_html=True,
)

if not check_ollama_running():
    st.error("Ollama is not running.")
    st.info("Open PowerShell and run: ollama serve")
    st.code("ollama serve\nollama pull qwen2.5:3b", language="bash")
    st.stop()

sample_reviews = '''Food was amazing and biryani quantity was good.
Delivery was very late and food became cold.
Paneer starter was tasty but too spicy.
Packaging was neat and no leakage.
Prices are high compared to quantity.
Customer support was not helpful.
Ambience is good for family.
Service was slow during weekend.
Desserts were excellent.
Overall food taste is good but delivery needs improvement.'''

left_col, right_col = st.columns([1.2, 0.8])

with left_col:
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Input Reviews</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtle">Paste 5–20 reviews. One review per line works best for the structured summary.</div>', unsafe_allow_html=True)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    reviews_text = st.text_area(
        "Paste 5–20 restaurant reviews",
        value=sample_reviews,
        height=300,
        placeholder="Example: Great food, but delivery was late and the packaging leaked.",
        help="Paste one review per line for better analysis."
    )
    review_count = len([r for r in reviews_text.splitlines() if r.strip()])
    count_col, button_col = st.columns([0.45, 0.55])
    with count_col:
        st.markdown(f'<div class="small-muted">Detected reviews: <strong>{review_count}</strong></div>', unsafe_allow_html=True)
    with button_col:
        analyse_button = st.button("Analyse Review")
    st.markdown('</div>', unsafe_allow_html=True)

with right_col:
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">What You Get</div>', unsafe_allow_html=True)
    st.markdown(
        '''
        <div class="section-subtle">
            <div style="margin-bottom:10px;">• Sentiment classification with a color-coded badge</div>
            <div style="margin-bottom:10px;">• Key positives and negatives extracted from the review set</div>
            <div style="margin-bottom:10px;">• Customer pain points and business recommendations</div>
            <div>• Clean, downloadable JSON for downstream use</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Model Tip</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtle">Keep temperature low for the most stable JSON output. If parsing fails, try 0.1 or 0.2.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

if analyse_button:
    if not reviews_text.strip():
        st.warning("Please paste some reviews first.")
    else:
        with st.spinner("Analyzing reviews locally with Ollama and Qwen2.5:3b..."):
            try:
                result = analyse_reviews_ollama(reviews_text, output_language, model_name, temperature)
                st.session_state["analysis_result"] = result
            except requests.exceptions.HTTPError as e:
                st.error(f"HTTP Error: {e}")
                st.info(f"If model is missing, run: ollama pull {model_name}")
                st.stop()
            except Exception as e:
                st.error(f"Error: {e}")
                st.info("Try temperature 0.1 or 0.2 if JSON parsing fails.")
                st.stop()

if "analysis_result" in st.session_state:
    result = st.session_state["analysis_result"]
    sentiment = result.get("overall_sentiment", "N/A")
    badge_class = sentiment_badge_class(sentiment)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Analysis Result</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-subtle">A structured snapshot of the review set for quick operational decisions.</div>', unsafe_allow_html=True)

    st.markdown(
        f'''
        <div class="ui-card" style="margin-top:16px;">
            <div class="metric-grid">
                <div class="metric-box">
                    <div class="metric-label">Overall Sentiment</div>
                    <div class="metric-value"><span class="badge {badge_class}">{html.escape(str(sentiment))}</span></div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">Estimated Rating</div>
                    <div class="metric-value">{html.escape(str(result.get("estimated_rating_out_of_5", "N/A")))} / 5</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">One-line Verdict</div>
                    <div class="metric-value">{html.escape(str(result.get("one_line_verdict", "N/A")))}</div>
                </div>
            </div>
        </div>
        ''',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)
    st.markdown(
        f'''
        <div class="result-card full-span">
            <div class="result-title">Summary</div>
            <div class="result-text">{html.escape(str(result.get("summary", "No summary available.")))}</div>
        </div>
        ''',
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="result-card"><div class="result-title">Top Positives</div>', unsafe_allow_html=True)
        render_list_items(result.get("top_positives", []), "good")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="result-card" style="margin-top:14px;"><div class="result-title">Keywords</div>', unsafe_allow_html=True)
        keywords = result.get("keywords", [])
        if keywords:
            st.markdown(
                '<div class="chip-list">' + ''.join(f'<span class="chip">{html.escape(str(item))}</span>' for item in keywords) + '</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown('<div class="section-subtle">No keywords returned.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="result-card"><div class="result-title">Top Negatives</div>', unsafe_allow_html=True)
        render_list_items(result.get("top_negatives", []), "bad")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="result-card" style="margin-top:14px;"><div class="result-title">Best For</div>', unsafe_allow_html=True)
        best_for = result.get("best_for", [])
        if best_for:
            st.markdown(
                '<div class="chip-list">' + ''.join(f'<span class="chip">{html.escape(str(item))}</span>' for item in best_for) + '</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown('<div class="section-subtle">No audience tags returned.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:14px;"></div>', unsafe_allow_html=True)

    st.markdown('<div class="card-grid">', unsafe_allow_html=True)
    st.markdown('<div class="result-card"><div class="result-title">Customer Pain Points</div>', unsafe_allow_html=True)
    render_list_items(result.get("customer_pain_points", []), "warn")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="result-card"><div class="result-title">Business Suggestions</div>', unsafe_allow_html=True)
    render_list_items(result.get("business_suggestions", []), "info")
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.download_button(
        label="Download Analysis as JSON",
        data=json.dumps(result, indent=2, ensure_ascii=False),
        file_name="restaurant_review_analysis.json",
        mime="application/json"
    )
