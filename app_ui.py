import io
import re
import numpy as np
from PIL import Image, ImageDraw
import requests
import streamlit as st

st.set_page_config(
    page_title="SewageLens AI",
    page_icon="💧",
    layout="wide",
)

CONTRIBUTORS = "RWEMA JACKSON, HASHIMWE EL Able & NISHIMWE ELLA NADEGE"

TRANSLATIONS = {
    "Kinyarwanda": {
        "title": "SewageLens AI",
        "subtitle": "Gupima ingano y'amazi, gutahura udukoko n'imyanda, igishushanyo cyo kuyungurura, n'ikiganiro cy'indimi 4.",
        "upload_label": "Shyiramo ifoto y'amazi (JPG, PNG)",
        "analyze_btn": "Suzuma ifoto y'amazi",
        "no_image": "Banza ushyiremo ifoto y'amazi mbere yo gusuzuma.",
        "vol_header": "1. Gupima no kugereranya ingano y'amazi",
        "est_vol": "Ingano y'amazi yagereranyijwe",
        "vol_method": "Uko yabipimye",
        "contam_header": "2. Urwego rw'umwanda, udukoko n'imyanda ishobora kuboneka",
        "risk_label": "Urwego rw'umwanda",
        "microbes_label": "Udukoko n'imyanda ishobora kuba irimo",
        "diagram_header": "3. Igishushanyo n'ibisobanuro by'intambwe zo kuyungurura",
        "diagram_caption": "Igishushanyo cy'intambwe zo kuyungurura amazi ku murongo",
        "steps_header": "Ibisobanuro by'intambwe bikurikije urwego rw'umwanda",
        "chat_header": "4. Ikiganiro na SewageLens AI (Kinyarwanda / English / Français / Kiswahili)",
        "chat_placeholder": "Baza ikibazo cyose (n'iyo amagambo yaba agoramye)...",
        "new_chat": "Chat Nshya",
        "team_label": "Abateguye umushinga",
    },
    "English": {
        "title": "SewageLens AI",
        "subtitle": "Automatic water volume estimation, microbes & contaminants detection, filtration diagram, and 4-language chat.",
        "upload_label": "Upload a water image (JPG, PNG)",
        "analyze_btn": "Analyze Water Image",
        "no_image": "Please upload a water image first.",
        "vol_header": "1. Automatic Water Volume Estimation",
        "est_vol": "Estimated Water Volume",
        "vol_method": "How Volume Was Estimated",
        "contam_header": "2. Contamination Level, Microbes & Contaminants",
        "risk_label": "Contamination Level",
        "microbes_label": "Potential Microbes & Contaminants",
        "diagram_header": "3. Filtration Diagram & Ordered Purification Steps",
        "diagram_caption": "Ordered water filtration flow diagram",
        "steps_header": "Step-by-Step Explanations Based on Contamination Level",
        "chat_header": "4. Human-like Multilingual Chat (Kinyarwanda / English / Français / Kiswahili)",
        "chat_placeholder": "Ask any question (even with typos or informal phrasing)...",
        "new_chat": "New Chat",
        "team_label": "Project Contributors",
    },
    "Français": {
        "title": "SewageLens AI",
        "subtitle": "Estimation automatique du volume d'eau, détection des microbes et polluants, schéma de filtration et chat multilingue.",
        "upload_label": "Téléversez une image d'eau (JPG, PNG)",
        "analyze_btn": "Analyser l'image d'eau",
        "no_image": "Veuillez d'abord téléverser une image d'eau.",
        "vol_header": "1. Estimation automatique du volume d'eau",
        "est_vol": "Volume d'eau estimé",
        "vol_method": "Comment le volume a été estimé",
        "contam_header": "2. Niveau de pollution, microbes et contaminants",
        "risk_label": "Niveau de pollution",
        "microbes_label": "Microbes et contaminants potentiels",
        "diagram_header": "3. Schéma de filtration et étapes ordonnées",
        "diagram_caption": "Schéma des étapes de filtration de l'eau",
        "steps_header": "Explications selon le niveau de pollution",
        "chat_header": "4. Chat multilingue naturel (Kinyarwanda / English / Français / Kiswahili)",
        "chat_placeholder": "Posez n'importe quelle question (même avec fautes ou tournures informelles)...",
        "new_chat": "Nouveau Chat",
        "team_label": "Contributeurs du projet",
    },
    "Kiswahili": {
        "title": "SewageLens AI",
        "subtitle": "Makadirio ya ujazo wa maji, utambuzi wa vijidudu na uchafu, mchoro wa kuchuja maji, na mazungumzo ya lugha 4.",
        "upload_label": "Pakia picha ya maji (JPG, PNG)",
        "analyze_btn": "Chambua Picha ya Maji",
        "no_image": "Tafadhali pakia picha ya maji kwanza.",
        "vol_header": "1. Makadirio ya Ujazo wa Maji",
        "est_vol": "Ujazo wa Maji Uliokadiriwa",
        "vol_method": "Jinsi Ujazo Ulivyokadiriwa",
        "contam_header": "2. Kiwango cha Uchafu, Vijidudu na Vichafuzi",
        "risk_label": "Kiwango cha Uchafu",
        "microbes_label": "Vijidudu na Vichafuzi Vinavyoweza Kuwepo",
        "diagram_header": "3. Mchoro na Hatua za Kuchuja Maji",
        "diagram_caption": "Mchoro wa hatua za kuchuja maji kwa mpangilio",
        "steps_header": "Maelezo ya Hatua Kulingana na Kiwango cha Uchafu",
        "chat_header": "4. Mazungumzo ya Lugha Nyingi (Kinyarwanda / English / Français / Kiswahili)",
        "chat_placeholder": "Uliza swali lolote (hata lenye makosa ya uandishi)...",
        "new_chat": "Chat Nshya",
        "team_label": "Walioandaa Mradi",
    },
}


def estimate_water_metrics(image: Image.Image) -> dict:
    rgb = image.convert("RGB").resize((256, 256))
    arr = np.asarray(rgb, dtype=np.float32)

    brightness = np.mean(arr, axis=2) / 255.0
    water_mask = (brightness > 0.08) & (brightness < 0.96)
    water_coverage = float(np.mean(water_mask))

    darkness = 1.0 - np.clip(
        np.mean(brightness[water_mask]) if np.any(water_mask) else np.mean(brightness),
        0.0,
        1.0,
    )
    color_spread = float(np.std(arr, axis=2).mean() / 128.0)

    estimated_liters = round(
        float(np.clip(5.0 + water_coverage * 180.0 + darkness * 120.0, 5.0, 500.0)),
        1,
    )
    contamination_score = round(
        float(np.clip((darkness * 0.72 + color_spread * 0.28) * 100.0, 2.0, 99.0)),
        1,
    )

    if contamination_score >= 65.0:
        tier = "High"
        risk_display = "High / Byinshi cyane (High) / Élevé / Juu"
        microbes = [
            "Escherichia coli (E. coli)",
            "Vibrio cholerae",
            "Salmonella spp.",
            "Giardia lamblia",
            "Cryptosporidium parvum",
            "Organic sludge, grease, heavy suspended solids & domestic/industrial sewage debris",
        ]
        steps = [
            "1. Coarse Screening & Grit Removal: Remove large debris, plastics, sand, and heavy grit first because high solid loads clog downstream units.",
            "2. Coagulation, Flocculation & Primary Sedimentation: Dose coagulants/flocculants to bind fine suspended particles and sludge so they settle out.",
            "3. Intensive Biological Aeration: Supply oxygen to drive microbial breakdown of heavy organic waste and ammonia.",
            "4. Multi-Media & Activated Carbon Filtration: Pass water through gravel, sand, and activated carbon to trap remaining microbes, odor, and chemical residues.",
            "5. Disinfection & Safety Verification: Disinfect (e.g., chlorination or UV) and test before safe reuse or discharge.",
        ]
    elif contamination_score >= 35.0:
        tier = "Moderate"
        risk_display = "Moderate / Hagati (Moderate) / Modéré / Wastani"
        microbes = [
            "Escherichia coli (E. coli)",
            "Salmonella spp.",
            "Giardia lamblia",
            "Moderate turbidity, suspended organic matter & soap/runoff residues",
        ]
        steps = [
            "1. Pre-Screening & Settling: Clear floating debris and allow moderate suspended solids to settle.",
            "2. Biological / Biofilm Treatment: Use aerobic/biofilm filtration to reduce organic load and nutrients.",
            "3. Sand & Activated Carbon Filtration: Filter out fine particles, color, and organic compounds.",
            "4. Disinfection: Apply controlled disinfection (chlorine/UV/boiling for drinking safety) to neutralize pathogens.",
        ]
    else:
        tier = "Low"
        risk_display = "Low / Gake (Low) / Faible / Chini"
        microbes = [
            "Trace Escherichia coli (E. coli) or environmental coliforms",
            "Low-level Giardia / Cryptosporidium risk in untreated surface water",
            "Fine suspended silt or minor dissolved minerals",
        ]
        steps = [
            "1. Fine Straining / Sediment Check: Remove any minor floating particles or light sediment.",
            "2. Sand / Ceramic / Carbon Polishing: Pass through a clean filter media bed to improve clarity and taste/odor.",
            "3. Final Disinfection / Boiling (if for drinking): Disinfect or boil to ensure microbiological safety before consumption.",
        ]

    method_note = (
        f"Estimated from visible water-frame coverage ({water_coverage * 100:.1f}%) and tonal depth "
        f"across a normalized 256x256 sample (~{estimated_liters} L indicative volume; image-only estimates are approximate without a physical scale/tank dimension)."
    )

    return {
        "estimated_liters": estimated_liters,
        "method_note": method_note,
        "contamination_score": contamination_score,
        "tier": tier,
        "risk_display": risk_display,
        "microbes": microbes,
        "steps": steps,
    }


def build_filtration_diagram(steps: list[str], tier: str) -> Image.Image:
    n = len(steps)
    width = 1100
    box_h = 68
    gap = 22
    top_pad = 65
    height = top_pad + n * (box_h + gap) + 30

    img = Image.new("RGB", (width, height), (248, 250, 252))
    draw = ImageDraw.Draw(img)

    header_colors = {
        "High": (185, 28, 28),
        "Moderate": (180, 83, 9),
        "Low": (21, 128, 61),
    }
    accent = header_colors.get(tier, (29, 78, 216))

    draw.text((30, 20), f"SewageLens AI — Filtration Sequence ({tier} Contamination)", fill=accent)

    for idx, step_text in enumerate(steps):
        y0 = top_pad + idx * (box_h + gap)
        y1 = y0 + box_h
        x0, x1 = 30, width - 30

        draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=(255, 255, 255), outline=accent, width=2)
        short_label = step_text if len(step_text) <= 115 else step_text[:112] + "..."
        draw.text((x0 + 16, y0 + 24), short_label, fill=(15, 23, 42))

        if idx < n - 1:
            mid_x = width // 2
            arrow_top = y1 + 4
            arrow_bot = y1 + gap - 4
            draw.line([(mid_x, arrow_top), (mid_x, arrow_bot)], fill=accent, width=3)
            draw.polygon(
                [(mid_x - 7, arrow_bot - 6), (mid_x + 7, arrow_bot - 6), (mid_x, arrow_bot + 2)],
                fill=accent,
            )

    return img


def normalize_informal_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def fallback_multilingual_reply(prompt: str, language: str, context_summary: str) -> str:
    low = prompt.lower().strip()
    cleaned = normalize_informal_text(prompt)
    is_greeting = any(
        w in low for w in ["amakuru", "muraho", "bite", "hi", "hello", "bonjour", "mambo", "habari", "salam"]
    )

    if language == "Kinyarwanda":
        if is_greeting:
            return (
                f"Amakuru ni meza cyane! Ndi **SewageLens AI**, nakozwe na **{CONTRIBUTORS}**. "
                f"Nshobora kugufasha gupima ingano y'amazi (~L), kureba udukoko n'imyanda dushobora kuba turimo (*E. coli*, *Vibrio cholerae*, *Salmonella*, *Giardia*, *Cryptosporidium*), "
                f"kwerekana intambwe zo kuyungurura, no kugusubiza ikibazo cyose wambaza n'iyo amagambo yaba agoramye."
            )
        return (
            f"Narabyumvise neza nubwo ubutumwa bwawe bwanditse mu buryo bwihuse (`\"{cleaned}\"`). "
            f"Baza ikibazo cyose kijyanye n'amazi, kuyungurura, udukoko, isuku, cyangwa umushinga wacu ({CONTRIBUTORS}), cyangwa shyiramo ifoto y'amazi tuyisuzume. "
            f"*(Isesengura rihari: {context_summary})*"
        )
    if language == "Français":
        if is_greeting:
            return (
                f"Bonjour ! Je suis **SewageLens AI**, créé par **{CONTRIBUTORS}**. "
                f"Je peux estimer le volume d'eau (~L), identifier les microbes et polluants potentiels, afficher les étapes de filtration et répondre à vos questions."
            )
        return (
            f"J'ai bien compris votre message (\"{cleaned}\"). "
            f"Posez votre question sur le traitement de l'eau, les microbes ou notre projet ({CONTRIBUTORS}), ou téléversez une image d'eau. "
            f"*(Contexte : {context_summary})*"
        )
    if language == "Kiswahili":
        if is_greeting:
            return (
                f"Habari! Mimi ni **SewageLens AI**, iliyoundwa na **{CONTRIBUTORS}**. "
                f"Ninaweza kukadiria ujazo wa maji (~L), kutambua vijidudu na uchafu, kuonyesha hatua za kuchuja maji, na kujibu maswali yako."
            )
        return (
            f"Nimeelewa ujumbe wako (\"{cleaned}\"). "
            f"Uliza swali lolote kuhusu usafi wa maji, vijidudu, au mradi wetu ({CONTRIBUTORS}), au pakia picha ya maji. "
            f"*(Muktadha: {context_summary})*"
        )
    if is_greeting:
        return (
            f"Hello! I am **SewageLens AI**, built by **{CONTRIBUTORS}**. "
            f"I can estimate water volume (~L), identify potential microbes and contaminants, show ordered filtration steps, and answer questions across four languages."
        )
    return (
        f"I understood your message (\"{cleaned}\"). "
        f"Feel free to ask about water purification, microbes, our team ({CONTRIBUTORS}), or upload a water photo for analysis. "
        f"*(Context: {context_summary})*"
    )


def ask_gemini(prompt: str, language: str, context_summary: str) -> str:
    api_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    if not api_key or not api_key.startswith("AIza"):
        return fallback_multilingual_reply(prompt, language, context_summary)

    system_instruction = (
        f"You are SewageLens AI, a warm, clear, human-like assistant created by {CONTRIBUTORS}. "
        f"Always reply naturally in {language} (supporting Kinyarwanda, English, Français, and Kiswahili). "
        f"Understand informal phrasing, typos, or scrambled words gracefully without refusing or lecturing. "
        f"Answer any question helpfully—whether about water purification, microbes/contaminants, volume estimation, or general topics. "
        f"Current water analysis context: {context_summary}"
    )

    payload = {
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"role": "user", "parts": [{"text": normalize_informal_text(prompt)}]}],
    }

    for model_name in ("gemini-2.5-flash", "gemini-2.0-flash"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        try:
            resp = requests.post(url, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                texts = [p.get("text", "") for p in parts if "text" in p]
                if texts:
                    return "\n".join(texts).strip()
        except Exception:
            continue

    return fallback_multilingual_reply(prompt, language, context_summary)


if "messages" not in st.session_state:
    st.session_state.messages = []
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

with st.sidebar:
    lang = st.selectbox(
        "Language / Ururimi / Langue / Lugha",
        ["Kinyarwanda", "English", "Français", "Kiswahili"],
    )
    t = TRANSLATIONS[lang]
    st.markdown("---")
    st.caption(t["team_label"])
    st.write(CONTRIBUTORS)
    st.markdown("---")
    if st.button(t["new_chat"], width="stretch"):
        st.session_state.messages = []
        st.rerun()

t = TRANSLATIONS[lang]
st.title(f"💧 {t['title']}")
st.write(t["subtitle"])

left_col, right_col = st.columns([1.1, 1.1])

with left_col:
    uploaded_file = st.file_uploader(t["upload_label"], type=["jpg", "jpeg", "png"])
    if st.button(t["analyze_btn"], type="primary"):
        if uploaded_file is None:
            st.warning(t["no_image"])
        else:
            img = Image.open(io.BytesIO(uploaded_file.getvalue()))
            metrics = estimate_water_metrics(img)
            diagram = build_filtration_diagram(metrics["steps"], metrics["tier"])
            st.session_state.analysis_result = {
                "filename": uploaded_file.name,
                "image": img,
                "metrics": metrics,
                "diagram": diagram,
            }

    res = st.session_state.analysis_result
    if res is not None:
        st.image(res["image"], caption=res["filename"], width="stretch")
        m = res["metrics"]

        st.subheader(t["vol_header"])
        st.metric(t["est_vol"], f"~{m['estimated_liters']} L")
        st.caption(f"{t['vol_method']}: {m['method_note']}")

        st.subheader(t["contam_header"])
        st.metric(t["risk_label"], f"{m['risk_display']} ({m['contamination_score']}/100)")
        st.write(f"**{t['microbes_label']}:**")
        for item in m["microbes"]:
            st.write(f"- {item}")

        st.subheader(t["diagram_header"])
        st.image(res["diagram"], caption=t["diagram_caption"], width="stretch")

        st.subheader(t["steps_header"])
        for step in m["steps"]:
            st.write(step)

with right_col:
    st.subheader(t["chat_header"])
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_prompt = st.chat_input(t["chat_placeholder"])
    if user_prompt:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.write(user_prompt)

        if st.session_state.analysis_result is not None:
            m = st.session_state.analysis_result["metrics"]
            ctx = (
                f"File={st.session_state.analysis_result['filename']}, "
                f"EstimatedVolume={m['estimated_liters']}L, "
                f"Score={m['contamination_score']}/100, Tier={m['tier']}, "
                f"Microbes={', '.join(m['microbes'])}"
            )
        else:
            ctx = "No water image analyzed yet."

        reply = ask_gemini(user_prompt, lang, ctx)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.write(reply)
