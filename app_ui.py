import requests
import streamlit as st

CREATORS_NAME = "RWEMA JACKSON & HASHIMWE EL Able"
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="SewageLens AI",
    page_icon="💧",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stApp {
            background-color: #0f172a;
            color: #f8fafc;
        }
        .header-box {
            background: linear-gradient(135deg, #1e293b 0%, #0f766e 100%);
            padding: 18px 22px;
            border-radius: 14px;
            border: 1px solid #334155;
            margin-bottom: 16px;
        }
        .header-title {
            font-size: 1.5rem;
            font-weight: 700;
            margin: 0;
            color: #ffffff;
        }
        .header-sub {
            font-size: 0.92rem;
            color: #cbd5e1;
            margin-top: 4px;
        }
        .metric-card {
            background-color: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 12px 14px;
            margin-bottom: 10px;
        }
        .metric-label {
            font-size: 0.78rem;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .metric-value {
            font-size: 1.15rem;
            font-weight: 700;
            color: #5eead4;
            margin-top: 2px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def default_welcome(account_label: str) -> list[dict]:
    return [
        {
            "role": "assistant",
            "content": (
                f"Welcome to **SewageLens AI**, co-developed by **{CREATORS_NAME}**. "
                f"Active account: **`{account_label}`** (persistent analysis & chat history enabled). "
                "Enter **any water volume (L)** and upload a **water image**, then click **Analyze Water** "
                "to get contamination assessment and **complete end-to-end filtering steps**, "
                "or ask about **safe water storage, reuse/irrigation, hygiene, and health protection**."
            ),
        }
    ]


def local_water_fallback(question: str, vol_value: float) -> str:
    q = (question or "").strip().lower()
    vol = max(float(vol_value or 50.0), 0.1)
    if any(k in q for k in ["store", "storage", "tank", "container", "algae", "lid"]):
        return (
            f"### Safe Water Storage for **{vol:g} L**:\n"
            "1. Use clean, food-safe containers (such as food-grade HDPE tanks, clean jerrycans, or stainless steel).\n"
            "2. Keep containers covered tightly and stored in a cool, shaded place away from direct sunlight.\n"
            "3. Dispense hygienically using a tap or clean scoop rather than dipping unwashed hands."
        )
    if any(k in q for k in ["reuse", "irrigation", "farming", "rainwater", "save"]):
        return (
            f"### Water Reuse & Conservation for **{vol:g} L**:\n"
            "1. Filtered/settled water can be directed toward agricultural irrigation, landscaping, or non-drinking utility uses.\n"
            "2. Capture roof rainwater through coarse filtration into sealed storage tanks.\n"
            "3. Fix leaks early and avoid unnecessary water waste."
        )
    return (
        f"### Step-by-Step Purification & Filtering for **{vol:g} L**:\n"
        "1. Remove coarse debris and let suspended solids settle.\n"
        "2. Filter through clean sand and activated carbon media.\n"
        "3. Disinfect (measured chlorination, boiling, or certified filtration/UV) and verify water quality before use."
    )


def authenticate_into_session(acc_name: str, pwd: str) -> tuple[bool, str]:
    clean = (acc_name or "guest").strip() or "guest"
    try:
        res = requests.post(
            f"{BACKEND_URL}/account/login",
            json={"account_name": clean, "password": pwd or ""},
            timeout=15,
        )
        if res.status_code == 200:
            acc_data = res.json().get("account", {})
            analyses = acc_data.get("analyses", [])
            chats = acc_data.get("chats", [])
            st.session_state.active_account = acc_data.get("account_name", clean)
            st.session_state.active_password = pwd or ""
            st.session_state.analysis_result = analyses[-1] if analyses else None
            st.session_state.saved_analyses = analyses
            st.session_state.messages = chats if chats else default_welcome(st.session_state.active_account)
            return True, f"Account `{st.session_state.active_account}` loaded successfully!"
        try:
            detail = res.json().get("detail", res.text)
        except Exception:
            detail = res.text
        return False, detail
    except requests.exceptions.ConnectionError:
        return False, "Unable to connect to backend at http://127.0.0.1:8000."


if "active_account" not in st.session_state:
    st.session_state.active_account = "guest"
if "active_password" not in st.session_state:
    st.session_state.active_password = ""
if "messages" not in st.session_state:
    st.session_state.messages = default_welcome(st.session_state.active_account)
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "saved_analyses" not in st.session_state:
    st.session_state.saved_analyses = []


def send_chat_message(prompt_text: str, vol_value: float, acc_name: str, pwd_value: str):
    st.session_state.messages.append({"role": "user", "content": prompt_text})

    latest = st.session_state.analysis_result or {}
    payload = {
        "question": prompt_text,
        "account_name": acc_name,
        "password": pwd_value or "",
        "volume_liters": latest.get("volume_liters", vol_value),
        "contamination_level": latest.get("contamination_level"),
        "brightness": latest.get("brightness"),
    }

    try:
        chat_res = requests.post(
            f"{BACKEND_URL}/chat",
            json=payload,
            timeout=30,
        )
        if chat_res.status_code == 200:
            reply_text = chat_res.json().get("reply") or local_water_fallback(prompt_text, vol_value)
        else:
            reply_text = local_water_fallback(prompt_text, vol_value)
    except requests.exceptions.ConnectionError:
        reply_text = local_water_fallback(prompt_text, vol_value)

    st.session_state.messages.append({"role": "assistant", "content": reply_text})


st.markdown(
    f"""
    <div class="header-box">
        <div class="header-title">💧 SewageLens AI</div>
        <div class="header-sub">Arbitrary Water Volume Analysis, End-to-End Filtering Steps, Safe Water Storage &amp; Password-Protected Accounts &bull; Co-developed by <strong>{CREATORS_NAME}</strong></div>
    </div>
    """,
    unsafe_allow_html=True,
)

acc_col1, acc_col2, acc_col3 = st.columns([1.6, 1.4, 1])
with acc_col1:
    account_input = st.text_input(
        "👤 Account Name",
        value=st.session_state.active_account,
        placeholder="e.g., rwema_jackson",
    )
with acc_col2:
    password_input = st.text_input(
        "🔒 Password",
        value=st.session_state.active_password,
        type="password",
        placeholder="Enter account password",
    )
with acc_col3:
    st.write("")
    st.write("")
    if st.button("🔐 Login / Save Account", use_container_width=True):
        ok, msg = authenticate_into_session(account_input, password_input)
        if ok:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)

current_account = (account_input or st.session_state.active_account or "guest").strip() or "guest"
current_password = password_input if password_input != "" else st.session_state.active_password

left_col, right_col = st.columns([1, 1.7], gap="large")

with left_col:
    st.markdown("### 🧪 Water Contamination Analysis")

    volume_liters = st.number_input(
        "Water Volume (Liters — any volume)",
        min_value=0.1,
        value=float(
            st.session_state.analysis_result["volume_liters"]
            if st.session_state.analysis_result
            else 50.0
        ),
        step=10.0,
    )

    uploaded_file = st.file_uploader(
        "Upload Water Image (JPG / PNG)",
        type=["jpg", "jpeg", "png"],
    )

    if uploaded_file is not None:
        st.image(uploaded_file, caption="Uploaded Water Sample", use_container_width=True)

    if st.button("Analyze Water", type="primary", use_container_width=True):
        if uploaded_file is None:
            st.warning("Please upload a water image first.")
        else:
            with st.spinner("Analyzing water image and preparing filtering steps..."):
                try:
                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type or "image/jpeg",
                        )
                    }
                    data = {
                        "volume_liters": volume_liters,
                        "account_name": current_account,
                        "password": current_password,
                    }

                    response = requests.post(
                        f"{BACKEND_URL}/analyze",
                        data=data,
                        files=files,
                        timeout=30,
                    )

                    if response.status_code == 200:
                        res = response.json()
                        st.session_state.active_account = current_account
                        st.session_state.active_password = current_password
                        st.session_state.analysis_result = res
                        st.session_state.saved_analyses.append(res)
                        steps_text = res.get("filtering_steps") or ""
                        if steps_text:
                            st.session_state.messages.append(
                                {"role": "assistant", "content": steps_text}
                            )
                        st.success(
                            f"Analysis completed and saved under `{current_account}`!"
                        )
                    else:
                        try:
                            detail = response.json().get("detail", response.text)
                        except Exception:
                            detail = response.text
                        st.error(f"Error ({response.status_code}): {detail}")
                except requests.exceptions.ConnectionError:
                    st.error(
                        "Unable to connect to backend at http://127.0.0.1:8000."
                    )

    if st.session_state.analysis_result:
        res = st.session_state.analysis_result
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Contamination Level</div>
                <div class="metric-value">{str(res["contamination_level"]).upper()}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Volume &amp; Brightness</div>
                <div class="metric-value">{res["volume_liters"]:g} L &bull; {res["brightness"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.info(res["recommendation"])

        if res.get("filtering_steps"):
            with st.expander("📋 Complete End-to-End Filtering Steps", expanded=True):
                st.markdown(res["filtering_steps"])

    if st.session_state.get("saved_analyses"):
        with st.expander(
            f"🗂️ Saved History for `{st.session_state.active_account}` ({len(st.session_state.saved_analyses)})"
        ):
            for item in reversed(st.session_state.saved_analyses[-5:]):
                st.caption(
                    f"• {item.get('timestamp', '')} — {item.get('volume_liters', 0):g} L | "
                    f"Level: {str(item.get('contamination_level', '')).upper()} | "
                    f"Brightness: {item.get('brightness', '')}"
                )

with right_col:
    st.markdown("### 🤖 SewageLens AI Assistant")

    q_col1, q_col2 = st.columns(2)
    with q_col1:
        if st.button("📋 Filtering Steps", use_container_width=True):
            send_chat_message(
                "Give me complete step-by-step filtering and purification steps for this water.",
                volume_liters,
                st.session_state.active_account,
                st.session_state.active_password,
            )
            st.rerun()
        if st.button("🪣 Safe Water Storage", use_container_width=True):
            send_chat_message(
                "How should I store treated water safely to prevent contamination?",
                volume_liters,
                st.session_state.active_account,
                st.session_state.active_password,
            )
            st.rerun()
    with q_col2:
        if st.button("🌱 Reuse & Irrigation", use_container_width=True):
            send_chat_message(
                "How can this water be reused for agriculture, irrigation, or rainwater conservation?",
                volume_liters,
                st.session_state.active_account,
                st.session_state.active_password,
            )
            st.rerun()
        if st.button("👥 Project Creators", use_container_width=True):
            send_chat_message(
                "Who co-developed SewageLens AI?",
                volume_liters,
                st.session_state.active_account,
                st.session_state.active_password,
            )
            st.rerun()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_prompt := st.chat_input("Ask SewageLens AI about filtering, water storage, reuse, or health safety..."):
        send_chat_message(
            user_prompt,
            volume_liters,
            st.session_state.active_account,
            st.session_state.active_password,
        )
        st.rerun()