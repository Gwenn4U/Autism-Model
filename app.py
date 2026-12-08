import base64
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

APP_DIR = Path(__file__).parent
LOGO_PATH = APP_DIR / "assets" / "logo.png"

# ----------------------------------------------------------------------------
# Session State & Callback Handlers
# ----------------------------------------------------------------------------

if "lang_choice" not in st.session_state:
    st.session_state.lang_choice = "English"
if "theme_choice" not in st.session_state:
    st.session_state.theme_choice = "Light"
if "age" not in st.session_state:
    st.session_state.age = 25

def on_lang_change():
    sel = st.session_state.get("lang_segmented_widget")
    if sel == "EN":
        st.session_state.lang_choice = "English"
    elif sel == "မြန်မာ":
        st.session_state.lang_choice = "မြန်မာ"
        
def step_age(delta):
    current = st.session_state.get("age", 25)
    if current is None or isinstance(current, bool):
        current = 25
    st.session_state.age = min(100, max(1, int(current) + delta))

def on_theme_change():
    is_dark = st.session_state.get("theme_toggle_switch", False)
    st.session_state.theme_choice = "Dark" if is_dark else "Light"

LANG = "en" if st.session_state.lang_choice == "English" else "my"
THEME = "light" if st.session_state.theme_choice == "Light" else "dark"

PAGE_TITLE = {
    "en": "The Horizon AQ-10 Screening",
    "my": "The Horizon - AQ-10 စစ်ဆေးခြင်း",
}

st.set_page_config(
    page_title=PAGE_TITLE[LANG],
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📋",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------------
# Data / Model Loading
# ----------------------------------------------------------------------------

@st.cache_resource
def load_model():
    return joblib.load("asd_screening_model.joblib")


@st.cache_data
def load_metadata():
    with open("model_metadata.json") as f:
        return json.load(f)


@st.cache_data
def load_logo_b64():
    if LOGO_PATH.exists():
        return base64.b64encode(LOGO_PATH.read_bytes()).decode()
    return ""


model = load_model()
meta = load_metadata()
opts = meta["categorical_options"]
LOGO_B64 = load_logo_b64()

# ----------------------------------------------------------------------------
# Content & Translations
# ----------------------------------------------------------------------------

AQ10_QUESTIONS = {
    "en": [
        ("I often notice small sounds when others do not.", "agree"),
        ("I usually concentrate more on the whole picture, rather than the small details.", "disagree"),
        ("I find it easy to do more than one thing at once.", "disagree"),
        ("If there is an interruption, I can switch back to what I was doing very quickly.", "disagree"),
        ("I find it easy to 'read between the lines' when someone is talking to me.", "disagree"),
        ("I know how to tell if someone listening to me is getting bored.", "disagree"),
        ("When I'm reading a story, I find it difficult to work out the characters' intentions.", "agree"),
        ("I like to collect information about categories of things (e.g. types of car, types of bird, types of train, types of plant, etc).", "agree"),
        ("I find it easy to work out what someone is thinking or feeling just by looking at their face.", "disagree"),
        ("I find it difficult to work out people's intentions.", "agree"),
    ],
    "my": [
        ("အခြားသူတွေ သတိမထားမိတဲ့ သေးငယ်တဲ့ အသံတွေကို ကိုယ် မကြာခဏ သတိပြုမိတတ်တယ်။", "agree"),
        ("သေးငယ်တဲ့ အသေးစိတ်အချက်အလက်တွေထက် ခြုံငုံသုံးသပ်ချက် အနေအထားကိုပဲ ပိုပြီး အာရုံစိုက်လေ့ရှိတယ်။", "disagree"),
        ("အလုပ်တစ်ခုထက်မက အပြိုင် လုပ်ဆောင်ရတာ ကိုယ့်အတွက် လွယ်ကူတယ်။", "disagree"),
        ("တစ်ခုခုကြောင့် အနှောင့်အယှက်ဖြစ်သွားရင်တောင် လုပ်လက်စအလုပ်ကို ချက်ချင်း ပြန်ဆက်လုပ်နိုင်တယ်။", "disagree"),
        ("တစ်ယောက်ယောက်နဲ့ စကားပြောတဲ့အခါ စကားရဲ့ သွယ်ဝိုက်တဲ့ အဓိပ္ပာယ်ကို နားလည်ရတာ လွယ်ကူတယ်။", "disagree"),
        ("ကိုယ့်စကားကို နားထောင်နေတဲ့သူ ပျင်းရိ ငြီးငွေ့နေပြီလား ဆိုတာ ခန့်မှန်းရတာ လွယ်ကူတယ်။", "disagree"),
        ("ပုံပြင် သို့မဟုတ် ဝတ္ထုဖတ်တဲ့အခါ ဇာတ်ကောင်တွေရဲ့ ရည်ရွယ်ချက်ကို ခန့်မှန်းရတာ ခက်ခဲတယ်။", "agree"),
        ("အမျိုးအစားတူ အရာဝတ္ထုတွေအကြောင်း အချက်အလက် စုဆောင်းရတာ သဘောကျတယ် (ဥပမာ- ကားအမျိုးအစား၊ ငှက်အမျိုးအစား၊ ရထား သို့မဟုတ် အပင် အမျိုးအစား စသည်ဖြင့်)။", "agree"),
        ("သူတစ်ပါးရဲ့ မျက်နှာမူရာကို ကြည့်ရုံနဲ့ ဘာတွေးနေလဲ၊ ဘာခံစားနေရလဲဆိုတာ ရိပ်မိရတာ လွယ်ကူတယ်။", "disagree"),
        ("လူတွေရဲ့ ရည်ရွယ်ချက်ကို ရိပ်မိနားလည်ရတာ ခက်ခဲတယ်။", "agree"),
    ],
}

LIKERT_KEYS = ["definitely_agree", "slightly_agree", "slightly_disagree", "definitely_disagree"]
LIKERT_LABELS = {
    "en": {
        "definitely_agree": "Definitely Agree",
        "slightly_agree": "Slightly Agree",
        "slightly_disagree": "Slightly Disagree",
        "definitely_disagree": "Definitely Disagree",
    },
    "my": {
        "definitely_agree": "လုံးဝ လက်ခံ",
        "slightly_agree": "လက်ခံ",
        "slightly_disagree": "လက်မခံ",
        "definitely_disagree": "လုံးဝ လက်မခံ",
    },
}

BADGE = {
    "en": {i: str(i) for i in range(1, 9)},
    "my": {1: "၁", 2: "၂", 3: "၃", 4: "၄", 5: "၅", 6: "၆", 7: "၇", 8: "၈"},
}

QNUM = {
    "en": {i: str(i) for i in range(1, 11)},
    "my": {1: "၁", 2: "၂", 3: "၃", 4: "၄", 5: "၅", 6: "၆", 7: "၇", 8: "၈", 9: "၉", 10: "၁၀"},
}

GENDER_LABELS = {
    "en": {"f": "Female", "m": "Male"},
    "my": {"f": "အမျိုးသမီး (Female)", "m": "အမျိုးသား (Male)"},
}
JAUNDICE_LABELS = {
    "en": {"no": "No", "yes": "Yes"},
    "my": {"no": "မဟုတ်ပါ", "yes": "ဟုတ်ပါတယ်"},
}
AUSTIM_LABELS = {
    "en": {"no": "No", "yes": "Yes"},
    "my": {"no": "မရှိပါ", "yes": "ရှိပါတယ်"},
}
USED_APP_LABELS = {
    "en": {"no": "No", "yes": "Yes"},
    "my": {"no": "မသုံးဖူးပါ", "yes": "သုံးဖူးပါတယ်"},
}

BG_FIELD_NAMES = {
    "en": {
        "gender": "Gender",
        "jaundice": "Jaundice",
        "austim": "Family autism",
        "used_app_before": "Prior app use",
    },
    "my": {
        "gender": "ကျား/မ",
        "jaundice": "အသားဝါ",
        "austim": "မိသားစု အော်တစ်ဇမ် ရာဇဝင်",
        "used_app_before": "အက်ပ် သုံးဖူးခြင်း",
    },
}

TXT = {
    "en": {
        "brand_name": "The Horizon",
        "brand_tag": "AQ-10 self screening",
        "intro_eyebrow": "Before you begin",
        "intro_title": "AQ-10 Autism Spectrum Screening",
        "intro_body": "Complete the 10 statements and background details below to get your screening estimate.",
        "part1_header": "### Part 1 Questionnaire",
        "part1_note": "Choose the option that best describes you for each statement.",
        "q_eyebrow": "Part 1 Question {idx} of 10",
        "part2_header": "### Part 2 Background Information",
        "bg_eyebrow": "Background Details",
        "bg_title": "A little about you",
        "bg_help": "These details help the model give a better estimate. Please complete all fields below.",
        "field_age": "Age",
        "field_gender": "Gender",
        "field_ethnicity": "Ethnicity",
        "field_jaundice": "Born with jaundice?",
        "field_austim": "Immediate family member with autism?",
        "field_used_app": "Used a screening app before?",
        "field_relation": "Who is completing this test?",
        "field_country": "Country of residence",
        "submit_btn": "Calculate Result →",
        "err_question_group": "question(s) {nums}",
        "err_bg_group": "background field(s): {names}",
        "err_prefix": "Please complete all sections before submitting. Missing: ",
        "err_joiner": " and ",
        "err_suffix": ".",
        "result_eyebrow": "Your result",
        "result_title_pos": "Elevated likelihood",
        "result_title_neg": "Low likelihood on this screening",
        "result_sub_pos": "Consider a specialist assessment - this is not a diagnosis.",
        "result_sub_neg": "This is a statistical estimate, not a diagnosis.",
        "stat_aq10_total": "AQ-10 total",
        "stat_cutoff": "Clinical cutoff",
        "stat_probability": "Model Estimate",
        "about_eyebrow": "About this estimate",
        "about_body": (
            "A {model_name} classifier was trained on "
            "{n_train_rows} labeled records using the 10 questionnaire answers, "
            "age, and background fields."
        ),
        "stat_accuracy": "Holdout accuracy",
        "stat_rocauc": "Holdout ROC-AUC",
        "stat_recall": "Holdout recall",
        "footer": (
            "AQ-10 items Cambridge University / Autism Research Centre "
            "used here for educational, non-commercial screening purposes only."
        ),
        "edu_notice": (
            "⚠️ Educational purposes only — this tool is a student project, not a medical device. "
            "It is not intended for clinical diagnosis of autism and "
            "should never replace a professional medical evaluation."
        ),
        "age_error": "Please enter a valid age between 1 and 100.",
    },
    "my": {
        "brand_name": "The Horizon",
        "brand_tag": "AQ-10 ကိုယ်တိုင်စစ်ဆေးမှု",
        "intro_eyebrow": "မစတင်မီ သိရှိရန်",
        "intro_title": "AQ-10 အော်တစ်ဇမ် လက္ခဏာစစ်ဆေးမှု",
        "intro_body": "စစ်ဆေးမှု ရလဒ် ခန့်မှန်းချက် ရယူရန် မေးခွန်း ၁၀ ခုနှင့် နောက်ခံ အချက်အလက်များကို ဖြည့်စွက်ပါ။",
        "part1_header": "### အပိုင်း ၁ · မေးခွန်းများ",
        "part1_note": "ဖော်ပြချက်တစ်ခုစီအတွက် ကိုယ်နဲ့ အကိုက်ညီဆုံး အဖြေကို ရွေးချယ်ပါ။",
        "q_eyebrow": "အပိုင်း ၁ · မေးခွန်း {idx} / ၁၀",
        "part2_header": "### အပိုင်း ၂ · နောက်ခံ အချက်အလက်များ",
        "bg_eyebrow": "နောက်ခံ အသေးစိတ်",
        "bg_title": "ကိုယ့်အကြောင်း နည်းနည်း ပြောပြပေးပါ",
        "bg_help": "ဒီအချက်အလက်တွေက မော်ဒယ်ကို ပိုမိုတိကျတဲ့ ခန့်မှန်းချက် ပေးနိုင်အောင် ကူညီပေးပါတယ်။ အောက်ပါ အချက်များအားလုံးကို ဖြည့်စွက်ပေးပါ။",
        "field_age": "အသက်",
        "field_gender": "ကျား/မ သတ်မှတ်ချက်",
        "field_ethnicity": "လူမျိုး / မျိုးနွယ်",
        "field_jaundice": "မွေးစက အသားဝါတာမျိုး ရှိခဲ့ပါသလား။",
        "field_austim": "မိသားစု အသိုင်းအဝိုင်းထဲမှာ အော်တစ်ဇမ် ရှိသူ ပါဝင်ပါသလား။",
        "field_used_app": "ယခင်က စစ်ဆေးမှု အက်ပ် သုံးဖူးပါသလား။",
        "field_relation": "ဒီစစ်ဆေးမှုကို မည်သူက ဖြည့်သွင်းနေခြင်း ဖြစ်သနည်း။",
        "field_country": "လက်ရှိ နေထိုင်သည့် နိုင်ငံ",
        "submit_btn": "ရလဒ် တွက်ချက်မည် →",
        "err_question_group": "မေးခွန်း နံပါတ် ({nums})",
        "err_bg_group": "နောက်ခံ အချက်အလက် ({names})",
        "err_prefix": "ကျေးဇူးပြု၍ မေးခွန်းအားလုံးကို ဖြည့်စွက်ပေးပါ။ လိုအပ်နေသည်များ - ",
        "err_joiner": " နှင့် ",
        "err_suffix": " ဖြစ်ပါတယ်။",
        "result_eyebrow": "သင့်စစ်ဆေးမှု ရလဒ်",
        "result_title_pos": "အော်တစ်ဇမ် လက္ခဏာ ပိုမိုတွေ့ရှိရပါသည်",
        "result_title_neg": "လက္ခဏာတွေ့ရှိမှု နည်းပါးပါသည်",
        "result_sub_pos": "ကျွမ်းကျင်သူ ဆရာဝန်များနှင့် ဆွေးနွေးတိုင်ပင်ရန် အကြံပြုပါသည် (ဒီစစ်ဆေးမှုသည် ဆေးဘက်ဆိုင်ရာ အတည်ပြုချက် မဟုတ်ပါ)။",
        "result_sub_neg": "ဒါဟာ စာရင်းအင်းဆိုင်ရာ ခန့်မှန်းချက်သာဖြစ်ပြီး ဆေးဘက်ဆိုင်ရာ အတည်ပြုချက် မဟုတ်ပါ။",
        "stat_aq10_total": "AQ-10 စုစုပေါင်းရမှတ်",
        "stat_cutoff": "စံ သတ်မှတ်ချက် ရမှတ်",
        "stat_probability": "မော်ဒယ် ခန့်မှန်းခြေ ရာခိုင်နှုန်း",
        "about_eyebrow": "ဒီခန့်မှန်း ချက် အကြောင်း",
        "about_body": (
            "{model_name} မော်ဒယ်ကို မေးခွန်း ၁၀ ခုရဲ့ အဖြေများ၊ အသက်နဲ့ နောက်ခံ အချက်အလက်များပါဝင်တဲ့ "
            "Data {n_train_rows} ခုနဲ့ လေ့ကျင့် (train) ထားတာ ဖြစ်ပါတယ်။"
        ),
        "stat_accuracy": "တိကျမှု (Holdout)",
        "stat_rocauc": "ROC-AUC (Holdout)",
        "stat_recall": "ပြန်လည်မှတ်မိမှု (Holdout)",
        "footer": (
            "AQ-10 မေးခွန်းများ © Cambridge University / Autism Research Centre — ပညာပေးနှင့် "
            "စီးပွားရေးမဟုတ်သော ကိုယ်တိုင်စစ်ဆေးမှု ရည်ရွယ်ချက်အတွက်သာ အသုံးပြုထားခြင်း ဖြစ်သည်။"
        ),
        "edu_notice": (
            "⚠️ ပညာရေးရည်ရွယ်ချက်အတွက်သာ — ဤစနစ်သည် ကျောင်းသား/သူများ၏ ပရောဂျက်တစ်ခုသာ ဖြစ်ပြီး "
            "ဆေးဘက်ဆိုင်ရာ tool တစ်ခုမဟုတ်ပါ။ ဆေးပညာအရ တရားဝင် ရောဂါရှာဖွေသတ်မှတ်ချက် (Clinical Diagnosis) တစ်ခုအဖြစ် အသုံးမပြုနိုင်သလို "
            "ကျွမ်းကျင်ဆရာဝန်များ၏ ဆေးဘက်ဆိုင်ရာ စစ်ဆေးအကဲဖြတ်မှုကိုလည်း အစားထိုးနိုင်မည် မဟုတ်ပါ။"
        ),
        "age_error": "အသက် ၁ မှ ၁၀၀ အတွင်း မှန်ကန်စွာ ထည့်သွင်းပါ။",
    },
}

t = TXT[LANG]


def score_item(answer_key: str, scoring_rule: str) -> int:
    agreed = answer_key in ("definitely_agree", "slightly_agree")
    if scoring_rule == "agree":
        return 1 if agreed else 0
    return 0 if agreed else 1


def clean_options(col, extra=("Other",)):
    seen = set()
    values = []
    for v in opts.get(col, []):
        if v == "Unknown" or v.lower() in seen:
            continue
        seen.add(v.lower())
        values.append(v)
    if not any(v.lower().startswith("other") for v in values):
        values.extend(extra)
    return values


# ----------------------------------------------------------------------------
# Custom CSS Styling
# ----------------------------------------------------------------------------

if THEME == "dark":
    THEME_VARS = """
      --cream: #1B1710;
      --cream-deep: #24201A;
      --orange: #EDAF3C;
      --orange-deep: #D9923C;
      --brown: #F3D9A6;
      --ink: #EDE3CF;
      --muted: #B7A07A;
      --line: #3A3020;
      --border: #5E4C2E;
      --card: #241F17;
      --on-orange: #3E2609;
      --toggle-bg: #241F17;
      --toggle-border: #EDAF3C;
      --toggle-text: #EDAF3C;
      --warn-bg: #2E2210;
      --warn-border: #8A5A1C;
      --warn-text: #F3D9A6;
    """
else:
    THEME_VARS = """
      --cream: #FFFBE6;
      --cream-deep: #FAF6DE;
      --orange: #EDAF3C;
      --orange-deep: #C9861B;
      --brown: #5C3810;
      --ink: #3E2609;
      --muted: #9C7F4F;
      --line: #E7D9A6;
      --border: rgba(92, 56, 16, 0.2);
      --card: #FFFFFF;
      --on-orange: #3E2609;
      --toggle-bg: #FAF6DE;
      --toggle-border: #C9861B;
      --toggle-text: #5C3810;
      --warn-bg: #FFF4DD;
      --warn-border: #E3B25C;
      --warn-text: #5C3810;
    """

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Work+Sans:wght@400;500;600&family=Padauk:wght@400;700&display=swap');

    :root {{
        {THEME_VARS}
    }}

    .stApp {{ background-color: var(--cream) !important; }}
    .block-container {{ max-width: 620px; padding-top: 4rem; padding-bottom: 3.5rem; }}
    html, body, [class*="css"] {{ font-family: 'Work Sans', 'Padauk', sans-serif; color: var(--ink); }}
    /* Streamlit's fixed header spans the full width above the page. Keep it
       transparent and click-through so it never blocks the toggles, but leave
       its real buttons (menu, etc.) clickable. */
    [data-testid="stHeader"] {{ background: transparent !important; pointer-events: none !important; }}
    [data-testid="stHeader"] button,
    [data-testid="stHeader"] a {{ pointer-events: auto !important; }}

    h3 {{
        font-family: 'Fraunces', 'Padauk', serif !important; font-weight: 600 !important;
        color: var(--brown) !important; letter-spacing: .01em;
        margin: 0.8rem 0 0.4rem !important;
    }}

    /* Streamlit's markdown wrapper under-reports this block's height by ~1rem, which made the
       toggle row overlap the brand tag text when the header wraps. Compensate with margin. */
    .brand {{ display: flex; align-items: center; gap: .85rem; margin-bottom: 1rem; }}
    .brand .logo-badge {{
        width: 46px; height: 46px; border-radius: 12px; flex: 0 0 auto;
        background: var(--card); border: 1.5px solid var(--orange);
        display: flex; align-items: center; justify-content: center; overflow: hidden;
        box-shadow: 0 3px 8px rgba(92, 56, 16, 0.08);
    }}
    .brand .logo-badge img {{ width: 80%; height: 80%; object-fit: contain; }}
    .brand .name {{ font-family: 'Fraunces', 'Padauk', serif; font-weight: 600; font-size: 1.15rem; color: var(--brown); }}
    .brand .tag {{ font-size: .76rem; color: var(--muted); margin-top: 1px; }}
    .brand-divider {{ border: none; border-top: 1px solid var(--line); margin: 0.8rem 0 1rem; }}

    .h-edu-notice {{
        display: flex; align-items: flex-start; gap: .6rem;
        background: var(--warn-bg); border: 1.5px solid var(--warn-border);
        color: var(--warn-text); border-radius: 12px;
        padding: .85rem 1rem; margin-bottom: 1rem;
        font-size: .85rem; line-height: 1.5;
    }}

    div[data-testid="stSegmentedControl"] {{
        background: var(--toggle-bg) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 999px !important;
        padding: 3px !important;
    }}
    div[data-testid="stSegmentedControl"] [role="radiogroup"] {{
        gap: 0 !important;
    }}
    div[data-testid="stSegmentedControl"] button {{
        border-radius: 999px !important;
        border: none !important;
        padding: 4px 12px !important;
        margin: 0 !important;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        color: var(--muted) !important;
        background: transparent !important;
        transition: background 0.25s ease, color 0.25s ease, box-shadow 0.25s ease !important;
    }}
    div[data-testid="stSegmentedControl"] button[aria-selected="true"] {{
        background: var(--orange) !important;
        color: var(--on-orange) !important;
        box-shadow: 0 2px 6px rgba(92, 56, 16, 0.18) !important;
    }}

    .st-key-theme-switch {{
        display: inline-flex !important;
        align-items: center !important;
        width: fit-content !important;
    }}
    .st-key-theme-switch [data-testid="stToggle"],
    .st-key-theme-switch [data-testid="stCheckbox"] {{ display: flex !important; align-items: center !important; }}
    /* Put the switch track, the "Light/Dark" label and the (?) icon on one center line so the
       whole toggle lines up with the EN / မြန်မာ control (some versions leave a small top offset). */
    .st-key-theme-switch label {{ display: flex !important; align-items: center !important; }}
    .st-key-theme-switch label > div:not([data-testid="stWidgetLabel"]) {{ margin-top: 0 !important; margin-bottom: 0 !important; }}
    .st-key-theme-switch [data-testid="stWidgetLabel"] {{ display: flex !important; align-items: center !important; margin: 0 !important; }}
    .st-key-theme-switch [data-testid="stWidgetLabel"] p {{ line-height: 1.3 !important; }}
    .st-key-theme-switch [data-testid="stTooltipIcon"],
    .st-key-theme-switch [data-testid="stTooltipHoverTarget"] {{ display: flex !important; align-items: center !important; }}
    .st-key-theme-switch label[data-baseweb="checkbox"] {{ margin: 0 !important; gap: 0.5rem !important; }}
    .st-key-theme-switch p {{
        color: var(--ink) !important;
        font-size: .88rem !important;
        font-weight: 500 !important;
        margin: 0 !important;
        white-space: nowrap !important;
    }}
    .st-key-theme-switch div[role="switch"] {{
        background-color: var(--line) !important;
        transition: background-color 0.25s ease !important;
    }}
    .st-key-theme-switch div[role="switch"][aria-checked="true"] {{
        background-color: var(--orange) !important;
    }}


    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: var(--card) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 18px !important;
        padding: 1.8rem 2rem 1.8rem 2rem !important;
        margin-bottom: 0.6rem !important;
        box-shadow: 0 4px 14px rgba(92, 56, 16, 0.04) !important;
    }}

    .h-eyebrow {{
        font-size: .72rem; color: var(--orange-deep); font-weight: 700; margin-bottom: .6rem;
        text-transform: uppercase; letter-spacing: 0.08em;
    }}
    .h-qtext {{ font-family: 'Fraunces', 'Padauk', serif; font-weight: 600; font-size: 1.18rem; line-height: 1.4; color: var(--brown); margin-bottom: 0.8rem; }}
    .h-help {{ font-size: .85rem; color: var(--muted); margin-bottom: 0.8rem; line-height: 1.5; }}
    
    .h-intro {{ padding-bottom: 0.8rem; }}
    .h-intro p {{ font-size: .95rem; line-height: 1.55; color: var(--ink); margin: 0 !important; }}

    .q-scale div[role="radiogroup"] {{
        display: flex !important;
        flex-wrap: wrap !important;
        justify-content: center !important;
        gap: .5rem !important;
        width: 100% !important;
    }}
    .q-scale div[role="radiogroup"] label {{
        background: var(--cream-deep) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 999px !important;
        padding: .45rem .95rem !important;
        margin: 0 !important;
        cursor: pointer !important;
    }}
    .q-scale div[role="radiogroup"] label:has(input[type="radio"]:checked) {{
        background-color: var(--orange) !important;
        border-color: var(--orange-deep) !important;
    }}
    .q-scale div[role="radiogroup"] label:has(input[type="radio"]:checked) p {{
        color: var(--on-orange) !important;
        font-weight: 600 !important;
    }}

    div[role="radiogroup"] label p {{ color: var(--ink) !important; }}

    /* Newer Streamlit draws container borders on stVerticalBlock (no BorderWrapper), using a
       faint theme color that nearly vanishes in dark mode. Recolor only the border; the
       header/toggle blocks carry an st-key-* class, so :not() leaves them alone. */
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:not([class*="st-key-"]) {{
        border-color: var(--border) !important;
    }}

    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"] {{
        background: var(--cream-deep) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        padding: 1.2rem 1.3rem !important;
        margin-bottom: .6rem !important;
        box-shadow: none !important;
    }}

    .h-fieldlabel {{
        font-size: .9rem; color: var(--brown); margin: 0 0 .5rem; font-weight: 600;
        display: flex; align-items: center; gap: .5rem;
    }}
    .h-fieldlabel .badge {{
        display: inline-flex; align-items: center; justify-content: center;
        width: 20px; height: 20px; border-radius: 50%;
        background: var(--orange); color: var(--on-orange);
        font-family: 'Fraunces', serif; font-weight: 600; font-size: .75rem;
    }}
    .step-val {{ text-align: center; font-weight: 600; font-size: 1.1rem; line-height: 2rem; color: var(--brown); }}

    .st-key-age-stepper [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; align-items: center !important; }}
    .st-key-age-stepper [data-testid="stColumn"] {{ min-width: 0 !important; }}

    .st-key-age-stepper [data-testid="stColumn"]:first-child,
    .st-key-age-stepper [data-testid="stColumn"]:last-child {{
        flex: 0 0 48px !important;
        width: 48px !important;
    }}

    .st-key-age-stepper [data-testid="stColumn"]:nth-child(2) {{
        flex: 1 1 0 !important;
        width: auto !important;
    }}

    .st-key-age-stepper .stButton button {{ width: 48px !important; }}

    .st-key-age-stepper [data-testid="stNumberInput"] button {{ display: none !important; }}

    .st-key-age-stepper [data-testid="stNumberInput"] div {{ background: transparent !important; }}
    .st-key-age-stepper [data-testid="stNumberInputContainer"] {{
        border: 1.5px solid var(--border) !important;
    }}

    .st-key-age-stepper input {{
        text-align: center !important; font-weight: 600; font-size: 1.1rem;
        color: var(--brown) !important; -webkit-text-fill-color: var(--brown);
        background: transparent !important;
    }}

    .stButton button[kind="primary"] {{
        font-family: 'Work Sans', 'Padauk', sans-serif; font-weight: 600; border-radius: 10px; width: 100%;
        background: var(--orange) !important; color: var(--on-orange) !important; border: none !important;
        padding: .75rem 1.2rem !important; font-size: 0.98rem !important;
    }}

    .st-key-age-stepper [data-testid="InputInstructions"] {{ display: none !important; }}

    .h-ring {{
        width: 100px; height: 100px; border-radius: 50%; margin: 0 auto 1.1rem;
        display: flex; align-items: center; justify-content: center;
        background: conic-gradient(var(--orange) calc(var(--pct)*1%), var(--line) 0);
    }}
    .h-ring span {{
        width: 76px; height: 76px; border-radius: 50%; background: var(--card);
        display: flex; align-items: center; justify-content: center;
        font-family: 'Fraunces', serif; font-size: 1.3rem; color: var(--brown); font-weight: 600;
    }}
    .h-restitle {{ text-align: center; font-family: 'Fraunces', 'Padauk', serif; font-size: 1.3rem; color: var(--brown); margin-bottom: .2rem; }}
    .h-ressub {{ text-align: center; font-size: .85rem; color: var(--muted); margin-bottom: 1.4rem; line-height: 1.5; }}
    .h-statline {{
        display: flex; justify-content: space-between; font-size: .88rem; color: var(--ink);
        padding: .5rem 0; border-bottom: 1px solid var(--line);
    }}
    .h-statline b {{ color: var(--brown); font-family: 'Fraunces', 'Padauk', serif; font-weight: 600; }}
    .h-divider {{ border-top: 1px solid var(--line); margin: 1.4rem 0; }}
    .h-about p {{ font-size: .86rem; line-height: 1.55; color: var(--muted); margin-bottom: .8rem; }}
    .h-footer {{
        font-size: .75rem; color: var(--muted); text-align: center; margin-top: 1.5rem;
        line-height: 1.6; border-top: 1px solid var(--line); padding-top: 1rem;
    }}

    .st-key-header-row [data-testid="stHorizontalBlock"] {{ align-items: center !important; }}
    .st-key-header-toggles [data-testid="stHorizontalBlock"] {{
        display: flex !important;
        flex-wrap: nowrap !important;
        justify-content: flex-end !important;
        align-items: center !important;
        gap: 0.5rem !important;
    }}
    .st-key-header-toggles [data-testid="column"],
    .st-key-header-toggles [data-testid="stColumn"] {{
        width: auto !important;
        flex: 0 0 auto !important;
        min-width: 0 !important;
    }}

    @media (max-width: 640px) {{
        .block-container {{ padding-left: 1rem !important; padding-right: 1rem !important; padding-top: 4rem !important; }}
        [data-testid="stVerticalBlockBorderWrapper"] {{ padding: 1.3rem 1.3rem 1.3rem 1.3rem !important; }}
        .st-key-header-row [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap !important; row-gap: 0.6rem !important; }}
        .st-key-header-row [data-testid="column"]:has(.brand),
        .st-key-header-row [data-testid="stColumn"]:has(.brand) {{ flex: 1 1 100% !important; width: 100% !important; }}
        .st-key-header-toggles [data-testid="stHorizontalBlock"] {{ justify-content: flex-start !important; }}
        .brand .logo-badge {{ width: 38px; height: 38px; border-radius: 10px; }}
        .brand .name {{ font-size: 1.02rem; }}
        .brand .tag {{ font-size: .7rem; }}
        div[data-testid="stSegmentedControl"] button {{ padding: 3px 8px !important; font-size: .75rem !important; }}
        .h-ring {{ width: 84px; height: 84px; }}
        .h-ring span {{ width: 62px; height: 62px; font-size: 1.1rem; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Header Bar - Brand and Toggles
# ----------------------------------------------------------------------------

_logo_html = f"<img src='data:image/png;base64,{LOGO_B64}'>" if LOGO_B64 else "📋"

with st.container(key="header-row"):
    col_brand, col_toggles = st.columns([1.3, 1], vertical_alignment="center")

    with col_brand:
        st.markdown(
            f"""
            <div class="brand">
              <div class="logo-badge">{_logo_html}</div>
              <div>
                <div class="name">{t['brand_name']}</div>
                <div class="tag">{t['brand_tag']}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_toggles:
        with st.container(key="header-toggles"):
            ctrl_col1, ctrl_col2 = st.columns([1, 1], vertical_alignment="center")

            with ctrl_col1:
                st.segmented_control(
                    "Language",
                    options=["EN", "မြန်မာ"],
                    selection_mode="single",
                    default="EN" if st.session_state.lang_choice == "English" else "မြန်မာ",
                    label_visibility="collapsed",
                    key="lang_segmented_widget",
                    on_change=on_lang_change,
                )

            with ctrl_col2:
                with st.container(key="theme-switch"):
                    toggle_label = "Light" if st.session_state.theme_choice == "Light" else "Dark"
                    st.toggle(
                        toggle_label,
                        value=(st.session_state.theme_choice == "Dark"),
                        key="theme_toggle_switch",
                        on_change=on_theme_change,
                        help="Switch Light/Dark Mode",
                    )

st.markdown('<hr class="brand-divider">', unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Educational-purposes-only notice (shown on every view, before the intro)
# ----------------------------------------------------------------------------

st.markdown(
    f'<div class="h-edu-notice">{t["edu_notice"]}</div>',
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Section 1: Intro
# ----------------------------------------------------------------------------

with st.container(border=True):
    st.markdown(
        f"""
        <div class="h-eyebrow">{t['intro_eyebrow']}</div>
        <div class="h-qtext">{t['intro_title']}</div>
        <div class="h-intro"><p>{t['intro_body']}</p></div>
        """,
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# Section 2: Questionnaire Items (1–10)
# ----------------------------------------------------------------------------

st.markdown(t["part1_header"])
st.markdown(f'<div class="h-help">{t["part1_note"]}</div>', unsafe_allow_html=True)

for idx, (text, _) in enumerate(AQ10_QUESTIONS[LANG], start=1):
    with st.container(border=True):
        st.markdown(
            f"""
            <div class="h-eyebrow">{t['q_eyebrow'].format(idx=QNUM[LANG][idx])}</div>
            <div class="h-qtext">{text}</div>
            <div class="q-scale">
            """,
            unsafe_allow_html=True,
        )
        st.radio(
            f"q{idx}",
            LIKERT_KEYS,
            index=None,
            horizontal=True,
            label_visibility="collapsed",
            format_func=lambda k: LIKERT_LABELS[LANG][k],
            key=f"q{idx}",
        )
        st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Section 3: Background Information
# ----------------------------------------------------------------------------

st.markdown(t["part2_header"])

with st.container(border=True):
    st.markdown(
        f"""
        <div class="h-eyebrow">{t['bg_eyebrow']}</div>
        <div class="h-qtext">{t['bg_title']}</div>
        <div class="h-help">{t['bg_help']}</div>
        """,
        unsafe_allow_html=True,
    )

    # 1. Age
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][1]}</span>{t["field_age"]}</div>',
            unsafe_allow_html=True,
        )

        raw_age = st.session_state.get("age", 25)
        if raw_age is None or isinstance(raw_age, bool):
            init_age = 25
        elif isinstance(raw_age, (int, float)):
            init_age = int(raw_age)
        elif isinstance(raw_age, str) and raw_age.strip().lstrip("-").isdigit():
            init_age = int(raw_age.strip())
        else:
            init_age = 25

        bg_col = "#241F17" if THEME == "dark" else "#FFFFFF"
        txt_col = "#EDE3CF" if THEME == "dark" else "#3E2609"
        border_col = "#5E4C2E" if THEME == "dark" else "rgba(92, 56, 16, 0.2)"
        warn_bg = "#2E2210" if THEME == "dark" else "#FFF4DD"
        warn_border = "#8A5A1C" if THEME == "dark" else "#E3B25C"
        warn_text = "#F3D9A6" if THEME == "dark" else "#5C3810"
        age_err_escaped = json.dumps(t["age_error"])

        age_component_html = f"""
        <style>
          #ageInput::-webkit-inner-spin-button,
          #ageInput::-webkit-outer-spin-button {{
            -webkit-appearance: none;
            margin: 0;
          }}
          #ageInput {{
            -moz-appearance: textfield;
          }}
        </style>

        <div style="font-family: 'Work Sans', 'Padauk', sans-serif; color: {txt_col};">
          <div style="display: flex; align-items: center; gap: 8px;">
            <button type="button" id="decBtn" style="width: 44px; height: 40px; border-radius: 8px; border: 1.5px solid {border_col}; background: {bg_col}; color: {txt_col}; font-size: 1.1rem; cursor: pointer;">−</button>
            <input
              type="number"
              id="ageInput"
              value="{init_age}"
              step="1"
              style="flex: 1; height: 40px; text-align: center; font-weight: 600; font-size: 1.05rem; border-radius: 8px; border: 1.5px solid {border_col}; background: {bg_col}; color: {txt_col}; outline: none;"
            />
            <button type="button" id="incBtn" style="width: 44px; height: 40px; border-radius: 8px; border: 1.5px solid {border_col}; background: {bg_col}; color: {txt_col}; font-size: 1.1rem; cursor: pointer;">+</button>
          </div>
          <div id="ageErr" style="display: none; margin-top: 8px; padding: 8px 10px; border-radius: 8px; background: {warn_bg}; border: 1.5px solid {warn_border}; color: {warn_text}; font-size: 0.85rem;"></div>
        </div>

        <script>
          const inputEl = document.getElementById("ageInput");
          const errEl = document.getElementById("ageErr");
          const decBtn = document.getElementById("decBtn");
          const incBtn = document.getElementById("incBtn");
          const errText = {age_err_escaped};
          errEl.textContent = errText;

          function sendToStreamlit(val) {{
            window.parent.postMessage({{
              isStreamlitMessage: true,
              type: "streamlit:setComponentValue",
              value: val
            }}, "*");
          }}

          function validateAge() {{
            const raw = inputEl.value.trim();
            const num = Number(raw);
            const valid = raw !== "" && Number.isInteger(num) && num >= 1 && num <= 100;
            errEl.style.display = valid ? "none" : "block";
            inputEl.style.borderColor = valid ? "{border_col}" : "#D9534F";
            sendToStreamlit(valid ? num : null);
          }}

          inputEl.addEventListener("input", validateAge);

          decBtn.addEventListener("click", () => {{
            const cur = Number.isInteger(Number(inputEl.value)) ? Number(inputEl.value) : 25;
            inputEl.value = Math.min(100, Math.max(1, cur - 1));
            validateAge();
          }});

          incBtn.addEventListener("click", () => {{
            const cur = Number.isInteger(Number(inputEl.value)) ? Number(inputEl.value) : 25;
            inputEl.value = Math.min(100, Math.max(1, cur + 1));
            validateAge();
          }});

          validateAge();
        </script>
        """

        comp_val = components.html(age_component_html, height=102)
        if comp_val is not None and not isinstance(comp_val, bool):
            try:
                st.session_state.age = int(comp_val)
            except (ValueError, TypeError):
                pass

        age_value = st.session_state.get("age")
        age_is_valid = (
            isinstance(age_value, int)
            and not isinstance(age_value, bool)
            and 1 <= age_value <= 100
        )

    # 2. Gender
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][2]}</span>{t["field_gender"]}</div>',
            unsafe_allow_html=True,
        )
        st.radio(
            "Gender", ["f", "m"], horizontal=True, index=None, label_visibility="collapsed",
            format_func=lambda x: GENDER_LABELS[LANG][x], key="gender",
        )

    # 3. Ethnicity
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][3]}</span>{t["field_ethnicity"]}</div>',
            unsafe_allow_html=True,
        )
        st.selectbox("Ethnicity", clean_options("ethnicity"), label_visibility="collapsed", key="ethnicity")

    # 4. Jaundice
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][4]}</span>{t["field_jaundice"]}</div>',
            unsafe_allow_html=True,
        )
        st.radio(
            "Jaundice", ["no", "yes"], horizontal=True, index=None, label_visibility="collapsed",
            format_func=lambda x: JAUNDICE_LABELS[LANG][x], key="jaundice",
        )

    # 5. Family Autism
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][5]}</span>{t["field_austim"]}</div>',
            unsafe_allow_html=True,
        )
        st.radio(
            "Family autism", ["no", "yes"], horizontal=True, index=None, label_visibility="collapsed",
            format_func=lambda x: AUSTIM_LABELS[LANG][x], key="austim",
        )

    # 6. Used App Before
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][6]}</span>{t["field_used_app"]}</div>',
            unsafe_allow_html=True,
        )
        st.radio(
            "Used app before", ["no", "yes"], horizontal=True, index=None, label_visibility="collapsed",
            format_func=lambda x: USED_APP_LABELS[LANG][x], key="used_app_before",
        )

    # 7. Relation
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][7]}</span>{t["field_relation"]}</div>',
            unsafe_allow_html=True,
        )
        st.selectbox("Relation", clean_options("relation"), label_visibility="collapsed", key="relation")

    # 8. Country
    with st.container(border=True):
        st.markdown(
            f'<div class="h-fieldlabel"><span class="badge">{BADGE[LANG][8]}</span>{t["field_country"]}</div>',
            unsafe_allow_html=True,
        )
        st.selectbox("Country", clean_options("contry_of_res"), label_visibility="collapsed", key="contry_of_res")

# ----------------------------------------------------------------------------
# Submit & Results Section
# ----------------------------------------------------------------------------

st.markdown("<br>", unsafe_allow_html=True)
submit = st.button(t["submit_btn"], type="primary", key="submit_btn")

if submit:
    missing_q = [i for i in range(1, 11) if st.session_state.get(f"q{i}") is None]
    missing_bg = [
        BG_FIELD_NAMES[LANG][k] for k in ["gender", "jaundice", "austim", "used_app_before"]
        if st.session_state.get(k) is None
    ]

    if not age_is_valid:
        st.session_state.pop("screening_result", None)
        st.warning(t["age_error"])
    elif missing_q or missing_bg:
        st.session_state.pop("screening_result", None)
        err_msg = []
        if missing_q:
            err_msg.append(t["err_question_group"].format(nums=", ".join(map(str, missing_q))))
        if missing_bg:
            err_msg.append(t["err_bg_group"].format(names=", ".join(missing_bg)))
        st.error(t["err_prefix"] + t["err_joiner"].join(err_msg) + t["err_suffix"])
    else:
        answers = [st.session_state[f"q{i}"] for i in range(1, 11)]
        a_scores = [score_item(ans, rule) for ans, (_, rule) in zip(answers, AQ10_QUESTIONS[LANG])]
        aq10_total = sum(a_scores)

        row = {f"A{i+1}_Score": int(a_scores[i]) for i in range(10)}
        row.update({
            "age": int(st.session_state.age),
            "aq10_total": int(aq10_total),
            "gender": str(st.session_state.gender),
            "ethnicity": "Unknown" if (st.session_state.get("ethnicity") in (None, "Other")) else str(st.session_state.ethnicity),
            "jaundice": str(st.session_state.jaundice),
            "austim": str(st.session_state.austim),
            "contry_of_res": "Unknown" if (st.session_state.get("contry_of_res") in (None, "Other")) else str(st.session_state.contry_of_res),
            "used_app_before": str(st.session_state.used_app_before),
            "relation": "Unknown" if (st.session_state.get("relation") in (None, "Other")) else str(st.session_state.relation),
        })
        X = pd.DataFrame([row])

        proba = float(model.predict_proba(X)[0, 1])
        pred = int(proba >= 0.5)
        pct = round(proba * 100)

        res_title = t["result_title_pos"] if pred == 1 else t["result_title_neg"]
        res_sub = t["result_sub_pos"] if pred == 1 else t["result_sub_neg"]

        aq10_total_display = aq10_total
        cutoff_display = "≥ 6" if LANG == "en" else "≥ ၆"
        aq_denominator = "10" if LANG == "en" else "၁၀"

        with st.container(border=True):
            st.markdown(
                f"""
                <div class="h-eyebrow">{t['result_eyebrow']}</div>
                <div class="h-ring" style="--pct:{pct}"><span>{pct}%</span></div>
                <div class="h-restitle">{res_title}</div>
                <div class="h-ressub">{res_sub}</div>
                <div class="h-statline"><span>{t['stat_aq10_total']}</span><b>{aq10_total_display} / {aq_denominator}</b></div>
                <div class="h-statline"><span>{t['stat_cutoff']}</span><b>{cutoff_display}</b></div>
                <div class="h-statline"><span>{t['stat_probability']}</span><b>{pct}%</b></div>

                <div class="h-divider"></div>
                <div class="h-eyebrow">{t['about_eyebrow']}</div>
                <div class="h-about">
                    <p>{t['about_body'].format(model_name=meta['model_name'].replace('_', ' '), n_train_rows=meta['n_train_rows'])}</p>
                </div>
                <div class="h-statline"><span>{t['stat_accuracy']}</span><b>{meta['holdout_metrics']['accuracy']*100:.1f}%</b></div>
                <div class="h-statline"><span>{t['stat_rocauc']}</span><b>{meta['holdout_metrics']['roc_auc']:.2f}</b></div>
                <div class="h-statline"><span>{t['stat_recall']}</span><b>{meta['holdout_metrics']['recall']*100:.1f}%</b></div>
                """,
                unsafe_allow_html=True,
            )

st.markdown(f'<div class="h-footer">{t["footer"]}</div>', unsafe_allow_html=True)
