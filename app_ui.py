import base64
import hashlib
import io
import json
import os
import re
import uuid
from datetime import datetime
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
DATA_DIR = "sewagelens_data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
CHATS_FILE = os.path.join(DATA_DIR, "chats.json")

TRANSLATIONS = {
    "Kinyarwanda": {
        "title": "SewageLens AI",
        "subtitle": "Gupima ingano y'amazi, gutahura udukoko n'imyanda, igishushanyo cyo kuyungurura, n'ikiganiro cy'indimi 4.",
        "intro_badge": "INTANGIRIRO YA SEWAGELENS AI",
        "intro_heading": "Icyo SewageLens AI igufasha gukora",
        "intro_desc": (
            "SewageLens AI ni urubuga rw'ubwenge bw'ubukorikori (AI) rwagenewe gufasha abaturage, "
            "abashakashatsi, n'inzego z'ibidukikije gusuzuma amazi hakoreshejwe ifoto no kubaza ibibazo "
            "mu Kinyarwanda, Icyongereza, Igifaransa, n'Igiswahili."
        ),
        "feat_1": "Gupima no kugereranya ingano y'amazi (~L) hakoreshejwe ifoto.",
        "feat_2": "Gutahura udukoko n'imyanda ishobora kuba irimo (urugero: E. coli, Vibrio cholerae, Salmonella, Giardia, Cryptosporidium).",
        "feat_3": "Kwerekana igishushanyo n'intambwe zikurikirana zo kuyungurura amazi no kugushushanyiriza ifoto y'uko bafiltaringa muri chat.",
        "feat_4": "Kubika ibiganiro wagiranye ejo n'uyu munsi kuri konti yawe nk'uko bikora kuri ChatGPT.",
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
        "chat_placeholder": "Baza ikibazo cyose cyangwa saba ifoto y'uko bafiltaringa amazi...",
        "new_chat": "Chat Nshya",
        "team_label": "Abateguye umushinga",
        "auth_title": "Dashboard ya Log in na Sign in",
        "auth_sub": "Injira muri konti yawe cyangwa ufungure nshya kugira ngo ukomeze ku isesengura ry'amazi n'ibiganiro byawe bibitswe.",
        "login_tab": "Injira (Log in)",
        "signup_tab": "Fungura Konti (Sign in / Sign up)",
        "email_label": "Imeli (Email)",
        "name_label": "Amazina yawe",
        "pass_label": "Ijambo banga (Password)",
        "login_btn": "Injira",
        "signup_btn": "Fungura Konti",
        "logout_btn": "Sohoka (Log out)",
        "history_header": "Ibiganiro byabitswe (Chat History)",
        "today_label": "Uyu munsi / Vuba",
        "yesterday_label": "Ejo / Ibyashize",
        "chat_img_caption": "Ifoto yakozwe na SewageLens AI — Uburyo bwo gufiltratinga amazi",
    },
    "English": {
        "title": "SewageLens AI",
        "subtitle": "Automatic water volume estimation, microbes & contaminants detection, filtration diagram, and 4-language chat.",
        "intro_badge": "SEWAGELENS AI INTRODUCTION",
        "intro_heading": "What SewageLens AI Helps You Do",
        "intro_desc": (
            "SewageLens AI is an intelligent water quality assistant designed to help analyze water images, "
            "estimate water volume, identify potential pathogens and contaminants, visualize purification steps, "
            "and chat naturally across Kinyarwanda, English, Français, and Kiswahili."
        ),
        "feat_1": "Estimate approximate water volume (~L) from an uploaded image.",
        "feat_2": "Identify potential microbes and contaminants (e.g., E. coli, Vibrio cholerae, Salmonella, Giardia, Cryptosporidium).",
        "feat_3": "Display ordered purification steps and generate a filtration diagram image directly inside chat when requested.",
        "feat_4": "Keep your saved chats from yesterday and today under your account just like ChatGPT.",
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
        "chat_placeholder": "Ask any question or ask for an image of how to filter water...",
        "new_chat": "New Chat",
        "team_label": "Project Contributors",
        "auth_title": "Log in & Sign in Dashboard",
        "auth_sub": "Log in or create an account to unlock the water analyzer and your persistent chat history.",
        "login_tab": "Log in",
        "signup_tab": "Sign up / Create Account",
        "email_label": "Email",
        "name_label": "Full Name",
        "pass_label": "Password",
        "login_btn": "Log in",
        "signup_btn": "Create Account",
        "logout_btn": "Log out",
        "history_header": "Saved Chats (History)",
        "today_label": "Today / Recent",
        "yesterday_label": "Yesterday / Earlier",
        "chat_img_caption": "Generated by SewageLens AI — Water Filtration Diagram",
    },
    "Français": {
        "title": "SewageLens AI",
        "subtitle": "Estimation automatique du volume d'eau, détection des microbes et polluants, schéma de filtration et chat multilingue.",
        "intro_badge": "PRÉSENTATION DE SEWAGELENS AI",
        "intro_heading": "Ce que SewageLens AI vous permet de faire",
        "intro_desc": (
            "SewageLens AI est un assistant intelligent dédié à l'analyse de la qualité de l'eau par image, "
            "à l'estimation du volume, à l'identification des microbes et polluants potentiels, et au dialogue "
            "en Kinyarwanda, English, Français et Kiswahili."
        ),
        "feat_1": "Estimer le volume d'eau approximatif (~L) à partir d'une image.",
        "feat_2": "Identifier les microbes et contaminants potentiels (E. coli, Vibrio cholerae, Salmonella, Giardia, Cryptosporidium).",
        "feat_3": "Afficher les étapes de filtration et générer une image de filtration directement dans le chat.",
        "feat_4": "Conserver vos conversations d'hier et d'aujourd'hui dans votre compte comme sur ChatGPT.",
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
        "chat_placeholder": "Posez une question ou demandez une image des étapes de filtration...",
        "new_chat": "Nouveau Chat",
        "team_label": "Contributeurs du projet",
        "auth_title": "Tableau de Connexion et Inscription",
        "auth_sub": "Connectez-vous ou créez un compte pour accéder à l'analyse d'eau et à l'historique de vos chats.",
        "login_tab": "Se connecter",
        "signup_tab": "Créer un compte",
        "email_label": "E-mail",
        "name_label": "Nom complet",
        "pass_label": "Mot de passe",
        "login_btn": "Connexion",
        "signup_btn": "S'inscrire",
        "logout_btn": "Déconnexion",
        "history_header": "Historique des chats",
        "today_label": "Aujourd'hui / Récent",
        "yesterday_label": "Hier / Plus ancien",
        "chat_img_caption": "Généré par SewageLens AI — Schéma de filtration de l'eau",
    },
    "Kiswahili": {
        "title": "SewageLens AI",
        "subtitle": "Makadirio ya ujazo wa maji, utambuzi wa vijidudu na uchafu, mchoro wa kuchuja maji, na mazungumzo ya lugha 4.",
        "intro_badge": "UTANGULIZI WA SEWAGELENS AI",
        "intro_heading": "Mambo Unayoweza Kufanya na SewageLens AI",
        "intro_desc": (
            "SewageLens AI ni mfumo mahiri wa kuchambua ubora wa maji kupitia picha, kukadiria ujazo, "
            "kutambua vijidudu na vichafuzi vinavyoweza kuwepo, kuonyesha hatua za kuchuja, na kuzungumza "
            "kwa Kinyarwanda, English, Français, na Kiswahili."
        ),
        "feat_1": "Kukadiria ujazo wa maji (~L) kutokana na picha iliyopakiwa.",
        "feat_2": "Kutambua vijidudu na uchafu unaoweza kuwepo (kama E. coli, Vibrio cholerae, Salmonella, Giardia, Cryptosporidium).",
        "feat_3": "Kuonyesha hatua za kuchuja maji na kutengeneza picha ya uchujaji moja kwa moja kwenye chat.",
        "feat_4": "Kuhifadhi mazungumzo ya jana na leo kwenye akaunti yako kama ChatGPT.",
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
        "chat_placeholder": "Uliza swali au omba picha ya jinsi ya kuchuja maji...",
        "new_chat": "Chat Nshya",
        "team_label": "Walioandaa Mradi",
        "auth_title": "Dashibodi ya Log in na Sign in",
        "auth_sub": "Ingia au fungua akaunti ili kufungua uchambuzi wa maji na historia ya mazungumzo yako.",
        "login_tab": "Ingia (Log in)",
        "signup_tab": "Fungua Akaunti",
        "email_label": "Barua pepe (Email)",
        "name_label": "Jina kamili",
        "pass_label": "Nenosiri (Password)",
        "login_btn": "Ingia",
        "signup_btn": "Fungua Akaunti",
        "logout_btn": "Toka (Log out)",
        "history_header": "Historia ya Mazungumzo",
        "today_label": "Leo / Hivi karibuni",
        "yesterday_label": "Jana / Zamani",
        "chat_img_caption": "Imetengenezwa na SewageLens AI — Picha ya Uchujaji wa Maji",
    },
}

DEFAULT_FILTRATION_STEPS = [
    "1. Coarse Screening & Grit Removal: Remove large debris, plastics, sand, and heavy grit first.",
    "2. Sedimentation / Settling: Allow suspended particles and sludge to settle out.",
    "3. Sand & Activated Carbon Filtration: Pass water through sand and activated carbon to trap microbes, odor, and residues.",
    "4. Disinfection & Safety Check: Disinfect (chlorination, UV, or boiling) before safe reuse or drinking.",
]


def ensure_storage():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)
    if not os.path.exists(CHATS_FILE):
        with open(CHATS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def load_users() -> dict:
    ensure_storage()
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_users(users: dict):
    ensure_storage()
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def load_all_chats() -> dict:
    ensure_storage()
    try:
        with open(CHATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_all_chats(all_chats: dict):
    ensure_storage()
    with open(CHATS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_chats, f, indent=2, ensure_ascii=False)


def get_user_sessions(user_key: str) -> list:
    all_chats = load_all_chats()
    return all_chats.get(user_key, [])


def save_user_sessions(user_key: str, sessions: list):
    all_chats = load_all_chats()
    all_chats[user_key] = sessions
    save_all_chats(all_chats)


def create_new_session(title: str = "Ikiganiro gishya") -> dict:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    return {
        "id": str(uuid.uuid4())[:8],
        "title": title,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "updated_at": now_str,
        "messages": [],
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


def image_to_base64(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def base64_to_image(b64_str: str) -> Image.Image:
    raw = base64.b64decode(b64_str.encode("utf-8"))
    return Image.open(io.BytesIO(raw))


def wants_filtration_image(prompt: str) -> bool:
    low = prompt.lower()
    image_words = [
        "ifoto", "amafoto", "foto", "shushanya", "gushushanya", "igishushanyo",
        "image", "photo", "picture", "draw", "diagram", "visual", "show me",
        "picha", "chora", "mchoro", "schéma", "dessine", "montre",
    ]
    filter_words = [
        "filt", "yungurur", "filter", "filtration", "purif", "isuku",
        "amazi", "water", "maji", "eau", "sewage",
    ]
    has_img_req = any(w in low for w in image_words)
    has_filter_ctx = any(w in low for w in filter_words)
    return has_img_req and (has_filter_ctx or "filt" in low or "yungurur" in low or "filter" in low)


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
                f"kwerekana intambwe zo kuyungurura, no kugushushanyiriza ifoto y'uko bafiltaringa amazi igihe ubinsabye."
            )
        return (
            f"Narabyumvise neza nubwo ubutumwa bwawe bwanditse mu buryo bwihuse (`\"{cleaned}\"`). "
            f"Baza ikibazo cyose kijyanye n'amazi, kuyungurura, udukoko, isuku, cyangwa nsaba **ifoto y'uko bafiltaringa amazi** tuyigushushanyirize. "
            f"*(Isesengura rihari: {context_summary})*"
        )
    if language == "Français":
        if is_greeting:
            return (
                f"Bonjour ! Je suis **SewageLens AI**, créé par **{CONTRIBUTORS}**. "
                f"Je peux estimer le volume d'eau (~L), identifier les microbes et polluants potentiels, afficher les étapes de filtration et générer une image de filtration dans le chat."
            )
        return (
            f"J'ai bien compris votre message (\"{cleaned}\"). "
            f"Posez votre question sur le traitement de l'eau ou demandez une **image des étapes de filtration**. "
            f"*(Contexte : {context_summary})*"
        )
    if language == "Kiswahili":
        if is_greeting:
            return (
                f"Habari! Mimi ni **SewageLens AI**, iliyoundwa na **{CONTRIBUTORS}**. "
                f"Ninaweza kukadiria ujazo wa maji (~L), kutambua vijidudu na uchafu, na kukutengenezea picha ya hatua za kuchuja maji kwenye chat."
            )
        return (
            f"Nimeelewa ujumbe wako (\"{cleaned}\"). "
            f"Uliza swali lolote kuhusu usafi wa maji au omba **picha ya jinsi ya kuchuja maji**. "
            f"*(Muktadha: {context_summary})*"
        )
    if is_greeting:
        return (
            f"Hello! I am **SewageLens AI**, built by **{CONTRIBUTORS}**. "
            f"I can estimate water volume (~L), identify potential microbes and contaminants, and generate a water filtration diagram image right in chat."
        )
    return (
        f"I understood your message (\"{cleaned}\"). "
        f"Feel free to ask about water purification or ask for an **image of how to filter water**. "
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


# --- Session & Auth State ---
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "active_session_id" not in st.session_state:
    st.session_state.active_session_id = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

with st.sidebar:
    lang = st.selectbox(
        "Language / Ururimi / Langue / Lugha",
        ["Kinyarwanda", "English", "Français", "Kiswahili"],
    )
    t = TRANSLATIONS[lang]

    user = st.session_state.current_user
    if user:
        st.success(f"👤 {user['name']} ({user['email']})")
        if st.button(t["new_chat"], width="stretch"):
            sessions = get_user_sessions(user["email"])
            new_s = create_new_session()
            sessions.insert(0, new_s)
            save_user_sessions(user["email"], sessions)
            st.session_state.active_session_id = new_s["id"]
            st.rerun()

        st.markdown("---")
        st.subheader(t["history_header"])
        sessions = get_user_sessions(user["email"])
        today_str = datetime.now().strftime("%Y-%m-%d")

        today_items = [s for s in sessions if s.get("date") == today_str]
        older_items = [s for s in sessions if s.get("date") != today_str]

        if today_items:
            st.caption(t["today_label"])
            for s in today_items:
                label = f"💬 {s['title']}"
                if st.button(label, key=f"hist_{s['id']}", width="stretch"):
                    st.session_state.active_session_id = s["id"]
                    st.rerun()

        if older_items:
            st.caption(t["yesterday_label"])
            for s in older_items:
                label = f"🕒 {s['title']} ({s.get('date', '')})"
                if st.button(label, key=f"hist_{s['id']}", width="stretch"):
                    st.session_state.active_session_id = s["id"]
                    st.rerun()

        st.markdown("---")
        if st.button(t["logout_btn"], width="stretch"):
            st.session_state.current_user = None
            st.session_state.active_session_id = None
            st.rerun()

    st.markdown("---")
    st.caption(t["team_label"])
    st.write(CONTRIBUTORS)


# --- Urupapuro rwa mbere: Introduction + Dashboard ya Log in na Sign in ---
if st.session_state.current_user is None:
    st.title(f"💧 {t['title']}")
    st.caption(t["intro_badge"])

    intro_col, auth_col = st.columns([1.15, 1.0])

    with intro_col:
        st.subheader(t["intro_heading"])
        st.write(t["intro_desc"])
        st.markdown(
            f"""
            - **1.** {t['feat_1']}
            - **2.** {t['feat_2']}
            - **3.** {t['feat_3']}
            - **4.** {t['feat_4']}
            """
        )
        st.info(f"**{t['team_label']}:** {CONTRIBUTORS}")

    with auth_col:
        st.subheader(t["auth_title"])
        st.write(t["auth_sub"])

        tab_login, tab_signup = st.tabs([t["login_tab"], t["signup_tab"]])
        users_db = load_users()

        with tab_login:
            with st.form("login_form"):
                l_email = st.text_input(t["email_label"], key="login_email")
                l_pass = st.text_input(t["pass_label"], type="password", key="login_pass")
                submitted_login = st.form_submit_button(t["login_btn"], type="primary")
                if submitted_login:
                    em = l_email.strip().lower()
                    if em in users_db and users_db[em]["password_hash"] == hash_password(l_pass):
                        st.session_state.current_user = {"email": em, "name": users_db[em]["name"]}
                        sessions = get_user_sessions(em)
                        if not sessions:
                            s0 = create_new_session()
                            sessions = [s0]
                            save_user_sessions(em, sessions)
                        st.session_state.active_session_id = sessions[0]["id"]
                        st.rerun()
                    else:
                        st.error("Imeli cyangwa ijambo banga si byo. Gerageza nanone cyangwa ufungure konti.")

        with tab_signup:
            with st.form("signup_form"):
                s_name = st.text_input(t["name_label"], key="signup_name")
                s_email = st.text_input(t["email_label"], key="signup_email")
                s_pass = st.text_input(t["pass_label"], type="password", key="signup_pass")
                submitted_signup = st.form_submit_button(t["signup_btn"], type="primary")
                if submitted_signup:
                    em = s_email.strip().lower()
                    nm = s_name.strip() or em.split("@")[0]
                    if not em or "@" not in em or len(s_pass) < 4:
                        st.warning("Andika imeli nziza n'ijambo banga rifite nibura inyuguti 4.")
                    elif em in users_db:
                        st.warning("Iyi konti isanzwe ihari. Kanda ku tab ya Injira (Log in).")
                    else:
                        users_db[em] = {"name": nm, "password_hash": hash_password(s_pass)}
                        save_users(users_db)
                        s0 = create_new_session()
                        save_user_sessions(em, [s0])
                        st.session_state.current_user = {"email": em, "name": nm}
                        st.session_state.active_session_id = s0["id"]
                        st.success("Konti yafunguwe neza!")
                        st.rerun()
    st.stop()


# --- Ibindi bice bya app biza nyuma yo kwinjira ---
user_email = st.session_state.current_user["email"]
user_sessions = get_user_sessions(user_email)
if not user_sessions:
    s0 = create_new_session()
    user_sessions = [s0]
    save_user_sessions(user_email, user_sessions)

active_session = next(
    (s for s in user_sessions if s["id"] == st.session_state.active_session_id),
    user_sessions[0],
)
st.session_state.active_session_id = active_session["id"]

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
    for msg in active_session.get("messages", []):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg.get("image_b64"):
                st.image(base64_to_image(msg["image_b64"]), caption=t["chat_img_caption"], width="stretch")

    user_prompt = st.chat_input(t["chat_placeholder"])
    if user_prompt:
        clean_p = normalize_informal_text(user_prompt)
        active_session.setdefault("messages", []).append({"role": "user", "content": user_prompt})
        if active_session["title"] == "Ikiganiro gishya" or active_session["title"] == "New Chat":
            active_session["title"] = clean_p[:32] + ("..." if len(clean_p) > 32 else "")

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
            steps_for_img = m["steps"]
            tier_for_img = m["tier"]
        else:
            ctx = "No water image analyzed yet."
            steps_for_img = DEFAULT_FILTRATION_STEPS
            tier_for_img = "Moderate"

        reply = ask_gemini(user_prompt, lang, ctx)
        generated_b64 = None
        if wants_filtration_image(user_prompt):
            generated_img = build_filtration_diagram(steps_for_img, tier_for_img)
            generated_b64 = image_to_base64(generated_img)

        assistant_msg = {"role": "assistant", "content": reply}
        if generated_b64:
            assistant_msg["image_b64"] = generated_b64

        active_session["messages"].append(assistant_msg)
        active_session["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")

        for idx, s_item in enumerate(user_sessions):
            if s_item["id"] == active_session["id"]:
                user_sessions[idx] = active_session
                break
        save_user_sessions(user_email, user_sessions)

        with st.chat_message("assistant"):
            st.write(reply)
            if generated_b64:
                st.image(base64_to_image(generated_b64), caption=t["chat_img_caption"], width="stretch")
