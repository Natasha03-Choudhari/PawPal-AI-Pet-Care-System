import streamlit as st
from datetime import date
import pandas as pd
import html
import base64
from pathlib import Path
import mimetypes

from database.database import (
    create_table,
    save_pet,
    load_pet,
    delete_pet_by_id,
    get_all_pets
)



# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="PawPal",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# HTML HELPER
# ============================================================

def render_html(content):
    lines = content.strip("\n").split("\n")
    content = "\n".join(line.strip() for line in lines)
    st.markdown(content, unsafe_allow_html=True)


def safe(value, default="Not available"):
    if value is None:
        return default
    try:
        if pd.isna(value):
            return default
    except Exception:
        pass
    value = str(value).strip()
    if not value or value.lower() == "nan":
        return default
    return html.escape(value)


# ============================================================
# DATASETS
# ============================================================

DATASET_PATH = "data/02_pet_information.xlsx"
CARE_DATASET_PATH = "data/03_pet_care_health.xlsx"

try:
    pet_df = pd.read_excel(DATASET_PATH)
except FileNotFoundError:
    st.error(
        f"Dataset not found: {DATASET_PATH}\n\n"
        "Make sure the Excel file is inside the data folder."
    )
    st.stop()

try:
    care_df = pd.read_excel(CARE_DATASET_PATH)
except FileNotFoundError:
    st.error(
        f"Care dataset not found: {CARE_DATASET_PATH}\n\n"
        "Make sure the Excel file is inside the data folder."
    )
    st.stop()

pet_df.columns = pet_df.columns.str.strip()
care_df.columns = care_df.columns.str.strip()

for df, name in [(pet_df, "pet information"), (care_df, "care")]:
    if "Pet_Type" not in df.columns or "Breed" not in df.columns:
        st.error(
            f"The {name} dataset must contain 'Pet_Type' and 'Breed' columns."
        )
        st.stop()

    df["Pet_Type"] = df["Pet_Type"].astype(str).str.strip()
    df["Breed"] = df["Breed"].astype(str).str.strip()

pet_df = pet_df[
    (pet_df["Pet_Type"] != "") &
    (pet_df["Breed"] != "") &
    (pet_df["Pet_Type"].str.lower() != "nan") &
    (pet_df["Breed"].str.lower() != "nan")
].copy()

care_df = care_df[
    (care_df["Pet_Type"] != "") &
    (care_df["Breed"] != "") &
    (care_df["Pet_Type"].str.lower() != "nan") &
    (care_df["Breed"].str.lower() != "nan")
].copy()


# ============================================================
# PET VISUAL SYSTEM
# ============================================================

PET_ICONS = {
    "Dog": "🐶",
    "Cat": "🐱",
    "Rabbit": "🐰",
    "Hamster": "🐹",
    "Fish": "🐟",
    "Bird": "🐦",
}

PET_COLORS = {
    "Dog": "#DDEEDB",
    "Cat": "#F8DDEB",
    "Rabbit": "#DDD6F3",
    "Hamster": "#FCE4D6",
    "Fish": "#D9EEF7",
    "Bird": "#FFF0C9",
}

DEFAULT_PET_ICON = "🐾"
DEFAULT_PET_COLOR = "#EEE8E2"


def get_pet_icon(pet_type):
    return PET_ICONS.get(str(pet_type), DEFAULT_PET_ICON)


def get_pet_color(pet_type):
    return PET_COLORS.get(str(pet_type), DEFAULT_PET_COLOR)


def get_pet_types():
    return sorted(
        pet_df["Pet_Type"].dropna().astype(str).unique().tolist()
    )


def get_breeds(pet_type):
    return sorted(
        pet_df.loc[
            pet_df["Pet_Type"] == pet_type,
            "Breed"
        ]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )
def get_care_info(pet_type, breed):
    """
    Get personalized care information
    for a specific pet type and breed.
    """

    if not pet_type or not breed:
        return None

    pet_type = str(pet_type).strip().lower()
    breed = str(breed).strip().lower()

    result = care_df[
        (care_df["Pet_Type"].astype(str).str.strip().str.lower() == pet_type) &
        (care_df["Breed"].astype(str).str.strip().str.lower() == breed)
    ]

    if result.empty:
        return None

    return result.iloc[0].to_dict()

def get_pet_info(pet_type, breed):
    rows = pet_df[
        (pet_df["Pet_Type"] == pet_type) &
        (pet_df["Breed"] == breed)
    ]
    if rows.empty:
        return None
    return rows.iloc[0].to_dict()


def get_value(data, *keys, default="Not available"):
    if not data:
        return default

    for key in keys:
        if key in data:
            value = data[key]
            try:
                valid = pd.notna(value)
            except Exception:
                valid = False

            if valid:
                value = str(value).strip()
                if value and value.lower() != "nan":
                    return value

    return default


def care_value(data, key, default="Information not available"):
    if not data:
        return default
    return get_value(data, key, default=default)


# ============================================================
# CONTENT
# ============================================================

TIPS_POOL = [
    "Keep fresh water available throughout the day — hydration is important for every pet.",
    "A mentally stimulated pet is often a happier pet. Try safe enrichment activities.",
    "Regular grooming can help you notice changes in your pet's skin, coat or body early.",
    "Rotate safe toys and activities to keep your pet interested and engaged.",
    "Consistent routines can make feeding and daily care easier for pets.",
    "Regular veterinary check-ups help support long-term wellness.",
    "Always choose food and activities according to your pet's species, age and individual needs.",
]

COMMON_QUESTIONS = [
    "How much should I feed my pet?",
    "How much exercise does my pet need?",
    "How do I know if my pet is dehydrated?",
    "How often should I groom my pet?",
    "What are signs my pet needs a vet visit?",
]

MOODS = {
    "😊 Happy": "Your pet seems happy today! Keep up the positive routine.",
    "🐾 Playful": "Great energy today — a good day for safe play and enrichment!",
    "😴 Sleepy": "Pets need plenty of rest. Let your pet enjoy a comfortable quiet space.",
    "😟 Anxious": "Try providing a calm, familiar environment and monitor whether the behavior continues.",
    "🤒 Not well": "Keep an eye on appetite, energy and behavior. Consider contacting a veterinarian if concerns continue.",
}

TASKS = [
    "Fed",
    "Exercise / Played",
    "Fresh Water",
    "Groomed",
    "Medication (if any)",
]
# ============================================================
# PET RECOMMENDATION ENGINE
# Based on pet_recommendation.py
# ============================================================

def recommend_pets(
    home,
    children,
    beginner,
    activity,
    budget,
    climate,
    exercise
):
    """
    Recommend pets based on the user's lifestyle quiz answers.
    Uses data from 02_pet_information.xlsx.
    """

    recommendations_df = pet_df.copy()

    # --------------------------------------------------------
    # Remove duplicate Pet Type + Breed combinations
    # --------------------------------------------------------

    recommendations_df = recommendations_df.drop_duplicates(
        subset=["Pet_Type", "Breed"],
        keep="first"
    ).copy()

    # --------------------------------------------------------
    # Initialize Score and Reason
    # --------------------------------------------------------

    recommendations_df["Score"] = 0
    recommendations_df["Reason"] = ""

    # --------------------------------------------------------
    # Calculate score for every pet
    # --------------------------------------------------------

    for index, row in recommendations_df.iterrows():

        reasons = []

        # ====================================================
        # 1. HOME TYPE
        # ====================================================

        if home == "apartment":

            if str(row.get("Apartment_Friendly", "")).strip().lower() == "yes":

                recommendations_df.at[index, "Score"] += 1
                reasons.append("Apartment Friendly")

        elif home == "house":

            recommendations_df.at[index, "Score"] += 1
            reasons.append("Suitable for House")

        # ====================================================
        # 2. CHILDREN
        # ====================================================

        if children == "yes":

            if str(row.get("Child_Friendly", "")).strip().lower() == "yes":

                recommendations_df.at[index, "Score"] += 1
                reasons.append("Child Friendly")

        # ====================================================
        # 3. FIRST-TIME PET OWNER
        # ====================================================

        if beginner == "yes":

            if str(row.get("Beginner_Friendly", "")).strip().lower() == "yes":

                recommendations_df.at[index, "Score"] += 1
                reasons.append("Beginner Friendly")

        # ====================================================
        # 4. ACTIVITY / ENERGY LEVEL
        # ====================================================

        pet_energy = str(
            row.get("Energy_Level", "")
        ).strip().lower()

        if activity == pet_energy:

            recommendations_df.at[index, "Score"] += 1
            reasons.append("Matching Energy Level")

        # ====================================================
        # 5. MAINTENANCE BUDGET
        # ====================================================

        pet_cost = str(
            row.get("Maintenance_Cost", "")
        ).strip().lower()

        if budget == pet_cost:

            recommendations_df.at[index, "Score"] += 1
            reasons.append("Budget Matches")

        # ====================================================
        # 6. CLIMATE
        # ====================================================

        pet_climate = str(
            row.get("Climate_Suitability", "")
        ).strip().lower()

        if climate == pet_climate:

            recommendations_df.at[index, "Score"] += 1
            reasons.append("Suitable for Climate")

        # ====================================================
        # 7. EXERCISE REQUIREMENT
        # ====================================================

        pet_exercise = str(
            row.get("Exercise_Need", "")
        ).strip().lower()

        if exercise == pet_exercise:

            recommendations_df.at[index, "Score"] += 1
            reasons.append("Exercise Requirement Matches")

        # ----------------------------------------------------
        # Create readable reason
        # ----------------------------------------------------

        recommendations_df.at[index, "Reason"] = ", ".join(reasons)

    # --------------------------------------------------------
    # Sort highest score first
    # --------------------------------------------------------

    recommendations_df = recommendations_df.sort_values(
        by="Score",
        ascending=False
    ).reset_index(drop=True)

    return recommendations_df

# ============================================================
# RECOMMENDATION LOGIC
# ============================================================

def get_age_group(age):
    if age < 1:
        return "Baby"
    if age < 7:
        return "Adult"
    return "Senior"


def get_recommendations(pet_type, breed, age, requirement):
    data = get_pet_info(pet_type, breed)
    age_group = get_age_group(age)

    if data is None:
        return {
            "age_group": age_group,
            "nutrition": "Provide a balanced diet appropriate for your pet.",
            "exercise": "Provide regular age-appropriate activity.",
            "hydration": "Keep fresh and clean water available.",
            "grooming": "Follow a grooming routine suitable for your pet.",
            "requirement_note": "Maintain regular wellness care.",
            "fact": f"{breed} is a {pet_type.lower()} breed.",
            "size": "Not available",
            "energy": "Not available",
            "exercise_need": "Not available",
            "grooming_level": "Not available",
            "apartment": "Not available",
        }

    energy = get_value(data, "Energy_Level", "Activity_Level", default="Moderate")
    exercise_need = get_value(data, "Exercise_Need", "Exercise", default="Moderate")
    grooming_level = get_value(data, "Grooming_Level", "Grooming", default="Moderate")
    size = get_value(data, "Size", default="Unknown")
    apartment = get_value(data, "Apartment_Friendly", default="Unknown")

    nutrition = (
        f"Provide a balanced diet suitable for a {breed} "
        f"{pet_type.lower()} and adjust portions according to age, size and activity level."
    )

    exercise = (
        f"This pet has a {energy.lower()} energy level and "
        f"{exercise_need.lower()} exercise need. Provide regular age-appropriate "
        "physical and mental activity."
    )

    hydration = (
        "Keep fresh, clean water available throughout the day. "
        "Monitor changes in drinking habits and energy levels."
    )

    grooming = (
        f"This breed has a {grooming_level.lower()} grooming level. "
        "Maintain regular grooming and check the skin, coat, nails and ears."
    )

    requirement_notes = {
        "General Wellness": "Maintain a consistent routine with balanced nutrition, exercise and regular health checks.",
        "Weight Management": "Monitor food portions, treats and activity to help maintain a healthy body condition.",
        "Active / Exercise": "Provide additional physical activity and mental enrichment appropriate for the pet's energy level.",
        "Skin & Coat Care": "Regular grooming can help maintain coat health and make it easier to notice skin changes.",
        "Senior Wellness": "Older pets may benefit from comfortable bedding, appropriate activity and more frequent wellness checks.",
        "Young Pet Care": "Focus on creating a safe routine, appropriate nutrition, socialization and regular veterinary care.",
    }

    return {
        "age_group": age_group,
        "nutrition": nutrition,
        "exercise": exercise,
        "hydration": hydration,
        "grooming": grooming,
        "requirement_note": requirement_notes.get(
            requirement,
            requirement_notes["General Wellness"]
        ),
        "fact": f"{breed} is a {pet_type.lower()} breed with a {energy.lower()} energy level.",
        "size": size,
        "energy": energy,
        "exercise_need": exercise_need,
        "grooming_level": grooming_level,
        "apartment": apartment,
    }


# ============================================================
# AI ASSISTANT LOGIC
# ============================================================

def ask_pawpal(question, profile):
    q = question.lower()

    rec = None
    if profile:
        rec = get_recommendations(
            profile["type"],
            profile["breed"],
            profile["age"],
            profile["requirement"],
        )

    if any(word in q for word in ["feed", "food", "nutrition", "diet"]):
        return (
            rec["nutrition"] if rec else
            "Feeding needs depend on species, age and size. Set up your pet profile for more specific information."
        )

    if any(word in q for word in ["walk", "exercise", "play", "activity"]):
        return (
            rec["exercise"] if rec else
            "Exercise needs vary between different animals and breeds. Set up your pet profile for more information."
        )

    if any(word in q for word in ["dehydrat", "water", "thirst"]):
        return (
            rec["hydration"] if rec else
            "Make sure your pet has access to suitable fresh water and monitor unusual changes in drinking behavior."
        )

    if any(word in q for word in ["groom", "brush", "bath", "coat", "shed"]):
        return (
            rec["grooming"] if rec else
            "Grooming needs depend on your pet's species and breed. Set up your profile for more information."
        )

    if any(word in q for word in ["breed", "type", "size", "energy", "apartment"]):
        if profile:
            pet_info = get_pet_info(profile["type"], profile["breed"])
            if pet_info:
                details = []
                for column in [
                    "Pet_Type",
                    "Breed",
                    "Size",
                    "Energy_Level",
                    "Apartment_Friendly",
                    "Child_Friendly",
                    "Shedding",
                    "Grooming_Level",
                    "Exercise_Need",
                    "Maintenance_Cost",
                    "Climate_Suitability",
                ]:
                    if column in pet_info and pd.notna(pet_info[column]):
                        details.append(
                            f"{column.replace('_', ' ')}: {pet_info[column]}"
                        )

                if details:
                    return (
                        "Here is what PawPal found in the dataset:\n\n" +
                        "\n".join(f"• {item}" for item in details)
                    )

    if any(word in q for word in ["vet", "sick", "ill", "doctor", "hospital"]):
        return (
            "Watch for major changes in appetite, energy, behavior, breathing, "
            "movement or other unusual symptoms. If you are concerned about your "
            "pet's health, contact a qualified veterinarian. 🩺"
        )

    return (
        "That's a great question! 🐾 I can currently help with nutrition, exercise, "
        "hydration, grooming, wellness and information from your pet's PawPal profile."
    )
# ============================================================
# DATABASE INITIALIZATION
# ============================================================

create_table()

# ============================================================
# SESSION STATE
# ============================================================

if "page" not in st.session_state:
    st.session_state.page = "Care Guide"

if "profile" not in st.session_state:
    st.session_state.profile = load_pet()

if "mood" not in st.session_state:
    st.session_state.mood = None

if "tasks_done" not in st.session_state:
    st.session_state.tasks_done = {task: False for task in TASKS}

if "chat_answer" not in st.session_state:
    st.session_state.chat_answer = None

if "chat_question" not in st.session_state:
    st.session_state.chat_question = None

if "care_pet_type" not in st.session_state:
    st.session_state.care_pet_type = (
        get_pet_types()[0] if get_pet_types() else ""
    )

if "care_breed" not in st.session_state:
    default_type = st.session_state.care_pet_type
    breeds = get_breeds(default_type)
    st.session_state.care_breed = breeds[0] if breeds else ""

if "recommendation_results" not in st.session_state:
    st.session_state.recommendation_results = None

if "recommendation_answers" not in st.session_state:
    st.session_state.recommendation_answers = None

if "selected_recommendation" not in st.session_state:
    st.session_state.selected_recommendation = None


def go_to(page_name, **kwargs):
    st.session_state.page = page_name
    for key, value in kwargs.items():
        st.session_state[key] = value


# ============================================================
# GLOBAL CSS — PAWPAL / REFERENCE IMAGE STYLE
# ============================================================

st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&family=Caveat:wght@500;600;700&display=swap');


/* ============================================================
   PAWPAL COLOR SYSTEM
   ============================================================ */

:root {
    --cream: #FDF9F2;
    --cream-light: #FFFDF8;

    --lavender: #E9E0F8;
    --lavender-dark: #6B4A73;

    --pink: #F8DDEB;
    --pink-dark: #C96B91;

    --blue: #D9EEF7;
    --blue-dark: #3C91B5;

    --sage: #DDEEDB;
    --sage-dark: #61985B;

    --peach: #FCE4D6;

    --yellow: #FFF0C9;
    --yellow-dark: #C99420;

    --brown: #5B4A52;
    --text: #655B60;
    --muted: #8B8083;

    --border: #EEE5DE;

    --white: #FFFFFF;
}


/* ============================================================
   GLOBAL
   ============================================================ */

html,
body,
[class*="css"] {
    font-family: 'Quicksand', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at 5% 8%,
            rgba(221,214,243,.28),
            transparent 22%
        ),
        radial-gradient(
            circle at 95% 30%,
            rgba(217,238,247,.25),
            transparent 24%
        ),
        linear-gradient(
            180deg,
            var(--cream) 0%,
            var(--cream-light) 100%
        );

    color: var(--brown);
}


/* Remove Streamlit default elements */

#MainMenu,
footer,
header[data-testid="stHeader"],
[data-testid="stDecoration"] {
    display: none !important;
}


/* Main width */

.block-container {
    max-width: 1180px;

    padding:
        .65rem
        1.15rem
        2.5rem
        1.15rem;
}


/* Headings */

h1,
h2,
h3,
h4,
h5 {
    font-family: 'Poppins', sans-serif !important;
    color: #5B3D60 !important;
}


/* ============================================================
   TOP HERO
   ============================================================ */

.pet-hero {
    position: relative;

    min-height: 145px;

    overflow: hidden;

    border-radius: 22px;

    margin-bottom: 1rem;

    padding:
        .75rem
        2.2rem
        .75rem
        1.5rem;

    display: flex;

    align-items: center;

    gap: 1.35rem;

    background:
        radial-gradient(
            circle at 15% 80%,
            rgba(181,226,169,.48) 0 35px,
            transparent 36px
        ),
        linear-gradient(
            105deg,
            #EEE9FA 0%,
            #FFF0F1 48%,
            #E2F2FA 100%
        );

    border:
        1px solid
        rgba(255,255,255,.8);

    box-shadow:
        0 8px 25px
        rgba(91,74,82,.08);
}


.pet-hero::before {
    content: "☘";

    position: absolute;

    left: 18px;
    top: 7px;

    color: rgba(116,100,176,.25);

    font-size: 3rem;

    transform: rotate(-18deg);
}


.pet-hero::after {
    content: "♡";

    position: absolute;

    right: 70px;
    bottom: 12px;

    color: rgba(103,61,105,.65);

    font-size: 2rem;
}


.pet-hero-avatar {
    width: 118px;
    height: 118px;

    flex: 0 0 118px;

    border-radius: 50%;

    display: flex;

    align-items: center;
    justify-content: center;

    font-size: 4rem;

    background:
        radial-gradient(
            circle at 50% 40%,
            #FFFDF6 0 47%,
            #F5EBCB 48% 100%
        );

    border:
        4px solid
        rgba(255,255,255,.85);

    box-shadow:
        0 6px 18px
        rgba(91,74,82,.13);

    overflow: hidden;

    z-index: 2;
}


.pet-hero-copy {
    position: relative;

    z-index: 3;

    min-width: 300px;
}


.pet-hero-badge {
    display: inline-block;

    background: #DDF4D8;

    color: #4D7B48;

    border:
        1px solid
        #C7E8C1;

    padding:
        .27rem
        .72rem;

    border-radius: 999px;

    font-size: .72rem;

    font-weight: 700;

    margin-bottom: .35rem;
}


.pet-hero-name {
    font-family: 'Poppins', sans-serif;

    font-size: 2rem;

    line-height: 1;

    font-weight: 800;

    color: #5B3D60;

    margin:
        .15rem 0
        .3rem;
}


.pet-hero-meta {
    color: #655C62;

    font-size: .88rem;

    font-weight: 600;
}


.pet-hero-pill {
    display: inline-block;

    margin-top: .55rem;

    padding:
        .36rem
        .85rem;

    border-radius: 999px;

    background: #E7DFFC;

    color: #7650A6;

    font-size: .72rem;

    font-weight: 700;
}


.pet-hero-note {
    margin-left: auto;

    margin-right: 3rem;

    max-width: 200px;

    text-align: center;

    color: #6C4A70;

    font-family: 'Caveat', cursive;

    font-size: 1.4rem;

    line-height: 1.05;

    transform: rotate(-3deg);
}


/* ============================================================
   NAVIGATION
   ============================================================ */

.st-key-pawpal_navbar {
    background:
        rgba(255,255,255,.78);

    border:
        1px solid
        rgba(238,230,222,.95);

    border-radius: 999px;

    padding:
        .28rem
        .55rem;

    box-shadow:
        0 5px 16px
        rgba(91,74,82,.06);

    margin-bottom: 1.1rem;
}


.st-key-pawpal_navbar .stButton > button {
    min-height: 2.15rem !important;

    padding:
        .28rem
        .8rem !important;

    border-radius: 999px !important;

    font-size: .75rem !important;

    font-weight: 700 !important;

    background:
        transparent !important;

    color:
        #776B70 !important;

    border:
        0 !important;

    box-shadow:
        none !important;
}


.st-key-pawpal_navbar .stButton > button:hover {
    background:
        #F1ECFA !important;

    color:
        #68486D !important;

    transform:
        none !important;
}


.st-key-pawpal_navbar
.stButton > button[kind="primary"] {
    background:
        #E8DFFC !important;

    color:
        #68486D !important;
}


/* ============================================================
   PAGE HEADING
   ============================================================ */

.page-heading {
    display: flex;

    align-items: center;

    gap: .65rem;

    margin:
        .5rem 0
        .1rem;
}


.page-heading-icon {
    width: 43px;
    height: 43px;

    display: flex;

    align-items: center;
    justify-content: center;

    border-radius: 50%;

    background: #EBDDFB;

    color: #734A88;

    font-size: 1.4rem;

    box-shadow:
        0 4px 10px
        rgba(91,74,82,.07);
}


.page-heading-title {
    font-family: 'Poppins', sans-serif;

    font-size: 1.9rem;

    font-weight: 800;

    color: #5B3D60;

    line-height: 1;
}


.page-heading-underline {
    width: 45px;

    height: 3px;

    margin:
        .35rem 0
        .25rem;

    border-radius: 10px;

    background:
        linear-gradient(
            90deg,
            #F2A6C9,
            #E1D4F5,
            #9EDBB2
        );
}


.section-sub {
    color: #81777A;

    font-size: .77rem;

    margin:
        0 0
        .9rem
        3.05rem;
}


/* ============================================================
   SECTION HEADINGS
   ============================================================ */

.section-heading {
    display: flex;

    align-items: center;

    gap: .5rem;

    margin:
        1rem 0
        .6rem;

    color: #5B3D60;

    font-family: 'Poppins', sans-serif;

    font-size: 1.05rem;

    font-weight: 800;
}


.section-heading .mini-icon {
    color: #704B87;

    font-size: 1.15rem;
}


.section-heading::after {
    content: "";

    width: 34px;

    height: 3px;

    margin-left: 2px;

    border-radius: 8px;

    background:
        linear-gradient(
            90deg,
            #E8B1CE,
            #B9DCC2
        );
}


/* ============================================================
   SELECT BOXES
   ============================================================ */

label[data-testid="stWidgetLabel"] p {
    color: #655A60 !important;

    font-family:
        'Poppins',
        sans-serif !important;

    font-size: .72rem !important;

    font-weight: 700 !important;
}


div[data-baseweb="select"] > div {
    min-height: 2.55rem !important;

    border-radius: 12px !important;

    background:
        #FFFFFF !important;

    border-color:
        #ECE4DD !important;

    box-shadow:
        0 4px 13px
        rgba(91,74,82,.05) !important;
}


div[data-baseweb="select"] span {
    font-family:
        'Quicksand',
        sans-serif !important;

    font-size: .78rem !important;

    color:
        #5F565A !important;
}


/* ============================================================
   PERFECT PET QUIZ — MODERN QUESTION CARDS
   ============================================================ */

/* ------------------------------------------------------------
   QUIZ INTRO TEXT
   ------------------------------------------------------------ */

.quiz-subtitle {
    color: #6F6269;
    font-family: 'Quicksand', sans-serif;
    font-size: 0.92rem;
    font-weight: 600;
    line-height: 1.55;

    background:
        linear-gradient(
            120deg,
            #F4EEF9,
            #FDF3F6,
            #EEF8F2
        );

    border: 1.5px solid #E5DCE9;
    border-radius: 16px;

    padding: 0.85rem 1.15rem;
    margin: 0.25rem 0 1.35rem;

    box-shadow:
        0 4px 14px rgba(91,74,82,.055);
}
/* =========================================================
   PAWPAL RECOMMENDATION CARDS
   ========================================================= */

.recommendation-intro {
    text-align: center;
    color: #6F6570;
    font-size: 1rem;
    margin: -0.4rem 0 1.5rem 0;
}


/* Main recommendation card */

.recommendation-card {
    display: flex;
    align-items: center;
    gap: 1.5rem;

    background: linear-gradient(
        135deg,
        #FFFFFF,
        #FBF7FF
    );

    border: 1px solid #E8DFF1;
    border-radius: 24px;

    padding: 1.4rem 1.6rem;
    margin: 1rem auto;

    max-width: 900px;

    box-shadow:
        0 8px 25px rgba(91, 74, 82, 0.08);

    transition: all 0.25s ease;
}


/* Hover effect */

.recommendation-card:hover {
    transform: translateY(-3px);

    box-shadow:
        0 12px 30px rgba(91, 74, 82, 0.13);
}


/* Pet emoji */

.recommendation-icon {
    width: 85px;
    height: 85px;

    min-width: 85px;

    display: flex;
    align-items: center;
    justify-content: center;

    background: #F3EAFB;

    border-radius: 22px;

    font-size: 3.2rem;
}


/* Content */

.recommendation-content {
    flex: 1;
}


/* Pet type */

.recommendation-type {
    font-size: 0.8rem;
    font-weight: 700;

    text-transform: uppercase;

    letter-spacing: 0.08em;

    color: #9A7BB0;

    margin-bottom: 0.15rem;
}


/* Breed */

.recommendation-breed {
    font-size: 1.45rem;
    font-weight: 800;

    color: #514451;

    margin-bottom: 0.5rem;
}


/* Match */

.recommendation-match {
    display: flex;
    align-items: center;
    gap: 0.65rem;

    margin-bottom: 0.35rem;
}


/* Percentage */

.match-percentage {
    font-size: 1.15rem;
    font-weight: 800;

    color: #6E4E91;
}


/* Match label */

.match-label {
    background: #E5F3E9;

    color: #47785B;

    padding: 0.25rem 0.7rem;

    border-radius: 999px;

    font-size: 0.75rem;
    font-weight: 700;
}


/* Score */

.recommendation-score {
    font-size: 0.85rem;
    font-weight: 700;

    color: #777079;

    margin-bottom: 0.5rem;
}


/* Reasons */

.recommendation-reasons {
    font-size: 0.88rem;

    color: #6D646C;

    line-height: 1.5;
}


/* Mobile */

@media (max-width: 700px) {

    .recommendation-card {
        padding: 1.1rem;
        gap: 1rem;
    }

    .recommendation-icon {
        width: 65px;
        height: 65px;
        min-width: 65px;
        font-size: 2.4rem;
    }

    .recommendation-breed {
        font-size: 1.15rem;
    }

}

/* ============================================================
   INDIVIDUAL QUIZ CARDS
   ============================================================ */

/* Home card */
.st-key-quiz_home_card,
.st-key-quiz_children_card,
.st-key-quiz_beginner_card,
.st-key-quiz_climate_card,
.st-key-quiz_budget_card,
.st-key-quiz_activity_card,
.st-key-quiz_exercise_card {

    background:
        linear-gradient(
            145deg,
            rgba(255,255,255,.98),
            rgba(252,249,255,.96)
        ) !important;

    border: 1.5px solid #E5DCE9 !important;

    border-radius: 20px !important;

    padding:
        1.15rem 1.25rem 1.05rem !important;

    margin-bottom: 1rem !important;

    min-height: 115px;

    box-shadow:
        0 6px 18px
        rgba(91,74,82,.075) !important;

    transition:
        transform .2s ease,
        box-shadow .2s ease,
        border-color .2s ease;

    position: relative;
}


/* Small colored top accent */

.st-key-quiz_home_card::before,
.st-key-quiz_children_card::before,
.st-key-quiz_beginner_card::before,
.st-key-quiz_climate_card::before,
.st-key-quiz_budget_card::before,
.st-key-quiz_activity_card::before,
.st-key-quiz_exercise_card::before {

    content: "";

    position: absolute;

    top: 0;
    left: 22px;

    width: 58px;
    height: 4px;

    border-radius: 0 0 8px 8px;

    background:
        linear-gradient(
            90deg,
            #E7B4D0,
            #BBDDBF
        );
}


/* Hover effect */

.st-key-quiz_home_card:hover,
.st-key-quiz_children_card:hover,
.st-key-quiz_beginner_card:hover,
.st-key-quiz_climate_card:hover,
.st-key-quiz_budget_card:hover,
.st-key-quiz_activity_card:hover,
.st-key-quiz_exercise_card:hover {

    transform: translateY(-3px);

    border-color: #D3C1E2 !important;

    box-shadow:
        0 11px 25px
        rgba(91,74,82,.11) !important;
}


/* ============================================================
   QUESTION TITLES
   ============================================================ */

.quiz-card-title {

    color: #5B3D60 !important;

    font-family:
        'Poppins',
        sans-serif !important;

    font-size: 1.05rem !important;

    font-weight: 800 !important;

    line-height: 1.3;

    margin-bottom: 0.85rem;

    letter-spacing: 0.005em;
}


/* ============================================================
   RADIO OPTION AREA
   ============================================================ */

.st-key-quiz_home_card div[data-testid="stRadio"] > div[role="radiogroup"],
.st-key-quiz_children_card div[data-testid="stRadio"] > div[role="radiogroup"],
.st-key-quiz_beginner_card div[data-testid="stRadio"] > div[role="radiogroup"],
.st-key-quiz_climate_card div[data-testid="stRadio"] > div[role="radiogroup"] {

    display: flex !important;

    flex-direction: row !important;

    flex-wrap: wrap !important;

    gap: 0.65rem !important;

    align-items: center;
}


/* ============================================================
   RADIO OPTION — BIGGER + BOLDER
   ============================================================ */

.st-key-quiz_home_card div[data-testid="stRadio"] label,
.st-key-quiz_children_card div[data-testid="stRadio"] label,
.st-key-quiz_beginner_card div[data-testid="stRadio"] label,
.st-key-quiz_climate_card div[data-testid="stRadio"] label {

    background: #FCFAFF !important;

    border: 1.5px solid #DED4E8 !important;

    border-radius: 14px !important;

    padding:
        0.58rem 0.95rem !important;

    margin: 0 !important;

    min-height: 38px;

    cursor: pointer;

    transition:
        all .18s ease;

    box-shadow:
        0 2px 8px
        rgba(91,74,82,.045);
}


/* Hover */

.st-key-quiz_home_card div[data-testid="stRadio"] label:hover,
.st-key-quiz_children_card div[data-testid="stRadio"] label:hover,
.st-key-quiz_beginner_card div[data-testid="stRadio"] label:hover,
.st-key-quiz_climate_card div[data-testid="stRadio"] label:hover {

    background: #F6F0FB !important;

    border-color: #CDB9E2 !important;

    transform: translateY(-2px);
}


/* Radio text */

.st-key-quiz_home_card div[data-testid="stRadio"] label p,
.st-key-quiz_children_card div[data-testid="stRadio"] label p,
.st-key-quiz_beginner_card div[data-testid="stRadio"] label p,
.st-key-quiz_climate_card div[data-testid="stRadio"] label p {

    color: #5D5359 !important;

    font-family:
        'Quicksand',
        sans-serif !important;

    font-size: 0.88rem !important;

    font-weight: 750 !important;

    line-height: 1.2 !important;
}


/* Selected option */

.st-key-quiz_home_card div[data-testid="stRadio"]
label:has(input:checked),
.st-key-quiz_children_card div[data-testid="stRadio"]
label:has(input:checked),
.st-key-quiz_beginner_card div[data-testid="stRadio"]
label:has(input:checked),
.st-key-quiz_climate_card div[data-testid="stRadio"]
label:has(input:checked) {

    background:
        linear-gradient(
            120deg,
            #E5D8F8,
            #D9F0E0
        ) !important;

    border-color: #BDA4D4 !important;

    box-shadow:
        0 5px 14px
        rgba(118,80,166,.15);

    transform: translateY(-2px);
}


/* Selected text */

.st-key-quiz_home_card div[data-testid="stRadio"]
label:has(input:checked) p,
.st-key-quiz_children_card div[data-testid="stRadio"]
label:has(input:checked) p,
.st-key-quiz_beginner_card div[data-testid="stRadio"]
label:has(input:checked) p,
.st-key-quiz_climate_card div[data-testid="stRadio"]
label:has(input:checked) p {

    color: #573960 !important;

    font-weight: 800 !important;
}


/* Hide native radio circle */

.st-key-quiz_home_card div[data-testid="stRadio"]
label > div:first-child,
.st-key-quiz_children_card div[data-testid="stRadio"]
label > div:first-child,
.st-key-quiz_beginner_card div[data-testid="stRadio"]
label > div:first-child,
.st-key-quiz_climate_card div[data-testid="stRadio"]
label > div:first-child {

    display: none !important;
}


/* ============================================================
   SLIDER CARDS
   ============================================================ */

.st-key-quiz_budget_card,
.st-key-quiz_activity_card,
.st-key-quiz_exercise_card {

    min-height: 120px;
}


/* Slider itself */

.st-key-quiz_budget_card div[data-testid="stSlider"],
.st-key-quiz_activity_card div[data-testid="stSlider"],
.st-key-quiz_exercise_card div[data-testid="stSlider"] {

    padding-top: 0.2rem;
}


/* Slider track */

.st-key-quiz_budget_card div[data-testid="stSlider"]
[data-baseweb="slider"] > div > div,

.st-key-quiz_activity_card div[data-testid="stSlider"]
[data-baseweb="slider"] > div > div,

.st-key-quiz_exercise_card div[data-testid="stSlider"]
[data-baseweb="slider"] > div > div {

    background:
        linear-gradient(
            90deg,
            #DCCCF1,
            #BFE4CB
        ) !important;

    height: 7px !important;

    border-radius: 10px !important;
}


/* Slider handle */

.st-key-quiz_budget_card div[data-testid="stSlider"]
[role="slider"],

.st-key-quiz_activity_card div[data-testid="stSlider"]
[role="slider"],

.st-key-quiz_exercise_card div[data-testid="stSlider"]
[role="slider"] {

    background: #FFFFFF !important;

    border:
        3px solid #8A5FB0 !important;

    box-shadow:
        0 4px 10px
        rgba(91,74,82,.2) !important;

    width: 20px !important;

    height: 20px !important;
}


/* Slider value text */

.st-key-quiz_budget_card div[data-testid="stSlider"] p,
.st-key-quiz_activity_card div[data-testid="stSlider"] p,
.st-key-quiz_exercise_card div[data-testid="stSlider"] p {

    font-family:
        'Poppins',
        sans-serif !important;

    font-size: 0.88rem !important;

    font-weight: 800 !important;

    color: #76506F !important;
}


/* Hide tick bar */

.st-key-quiz_budget_card div[data-testid="stSlider"]
[data-testid="stTickBar"],

.st-key-quiz_activity_card div[data-testid="stSlider"]
[data-testid="stTickBar"],

.st-key-quiz_exercise_card div[data-testid="stSlider"]
[data-testid="stTickBar"] {

    display: none !important;
}


/* ============================================================
   QUIZ SECTION HEADING — BIGGER
   ============================================================ */

.section-heading {

    font-size: 1.35rem !important;

    font-weight: 850 !important;

    color: #573960 !important;

    margin-top: 1.4rem !important;

    margin-bottom: 1rem !important;
}


/* ============================================================
   LIVE MATCH COUNTER
   ============================================================ */

.match-counter {

    display: flex;

    align-items: center;

    justify-content: center;

    gap: .55rem;

    margin:
        1.1rem auto .8rem;

    padding:
        .65rem 1.15rem;

    border-radius: 999px;

    background:
        linear-gradient(
            120deg,
            #FFFFFF,
            #F8F3FD
        );

    border:
        1.5px solid #E1D7E9;

    box-shadow:
        0 5px 16px
        rgba(91,74,82,.08);

    font-family:
        'Poppins',
        sans-serif;

    font-size: .84rem;

    font-weight: 800;

    color: #5B3D60;

    width: fit-content;
}


.match-counter .match-paw {

    font-size: 1.05rem;
}


.match-counter .count {

    background:
        linear-gradient(
            120deg,
            #B98CE0,
            #7FCBA8
        );

    color: #FFFFFF;

    border-radius: 999px;

    padding:
        .16rem .62rem;

    font-size: .88rem;

    font-weight: 800;
}


/* ============================================================
   FIND MY PERFECT PET BUTTON
   ============================================================ */

.st-key-find_pet_btn .stButton > button {

    min-height:
        3rem !important;

    border-radius:
        16px !important;

    background:
        linear-gradient(
            120deg,
            #B98CE0,
            #7FCBA8
        ) !important;

    color:
        #FFFFFF !important;

    border:
        none !important;

    font-family:
        'Poppins',
        sans-serif !important;

    font-size:
        .95rem !important;

    font-weight:
        800 !important;

    letter-spacing:
        .01em;

    box-shadow:
        0 8px 22px
        rgba(118,80,166,.25) !important;

    transition:
        all .2s ease !important;
}


.st-key-find_pet_btn .stButton > button:hover {

    transform:
        translateY(-3px)
        scale(1.01) !important;

    box-shadow:
        0 12px 28px
        rgba(118,80,166,.34) !important;

    filter:
        brightness(1.04);
}


/* ============================================================
   MOBILE
   ============================================================ */

@media (max-width: 760px) {

    .quiz-subtitle {

        font-size:
            .82rem;

        padding:
            .75rem .9rem;
    }


    .st-key-quiz_home_card,
    .st-key-quiz_children_card,
    .st-key-quiz_beginner_card,
    .st-key-quiz_climate_card,
    .st-key-quiz_budget_card,
    .st-key-quiz_activity_card,
    .st-key-quiz_exercise_card {

        padding:
            1rem !important;

        border-radius:
            17px !important;

        min-height:
            105px;
    }


    .quiz-card-title {

        font-size:
            .98rem !important;
    }


    .st-key-quiz_home_card div[data-testid="stRadio"] label p,
    .st-key-quiz_children_card div[data-testid="stRadio"] label p,
    .st-key-quiz_beginner_card div[data-testid="stRadio"] label p,
    .st-key-quiz_climate_card div[data-testid="stRadio"] label p {

        font-size:
            .82rem !important;
    }


    .section-heading {

        font-size:
            1.15rem !important;
    }
}

/* ============================================================
   GENERIC PAWPAL CARD
   ============================================================ */

.pawpal-card {
    background:
        #FFFFFF;

    border:
        1px solid
        var(--border);

    border-radius:
        16px;

    padding:
        1rem;

    box-shadow:
        0 5px 16px
        rgba(91,74,82,.055);

    transition:
        transform .18s ease,
        box-shadow .18s ease;
}


.pawpal-card:hover {
    transform:
        translateY(-3px);

    box-shadow:
        0 10px 22px
        rgba(91,74,82,.09);
}


.pawpal-card h4 {
    font-size:
        .9rem !important;

    margin:
        .3rem 0
        .3rem;
}


.pawpal-card p {
    color:
        #7D7376;

    font-size:
        .72rem;

    line-height:
        1.45;
}


/* ============================================================
   ICON BADGES
   ============================================================ */

.icon-badge {
    width: 44px;
    height: 44px;

    border-radius: 14px;

    display: flex;

    align-items: center;
    justify-content: center;

    font-size: 1.3rem;
}


/* ============================================================
   HOME CARDS
   ============================================================ */

.home-card {
    min-height: 158px;

    height: 158px;

    box-sizing: border-box;
}


/* ============================================================
   CARE GUIDE
   ============================================================ */

.care-info-card {
    min-height: 94px;

    height: 94px;

    box-sizing: border-box;

    padding:
        .75rem
        .85rem;

    display: flex;

    align-items: center;

    gap: .7rem;

    border-radius:
        16px;

    background:
        #FFFFFF;

    border:
        1px solid
        rgba(224,214,207,.85);

    box-shadow:
        0 4px 13px
        rgba(91,74,82,.06);

    transition:
        transform .18s ease,
        box-shadow .18s ease;
}


.care-info-card:hover {
    transform:
        translateY(-4px);

    box-shadow:
        0 9px 20px
        rgba(91,74,82,.11);
}


.care-icon {
    width: 46px;
    height: 46px;

    flex:
        0 0 46px;

    border-radius:
        14px;

    display: flex;

    align-items: center;
    justify-content: center;

    font-size:
        1.45rem;
}


.care-text {
    min-width: 0;
}


.care-label {
    color:
        #5D5358;

    font-family:
        'Poppins',
        sans-serif;

    font-size:
        .7rem;

    font-weight:
        800;

    margin-bottom:
        .1rem;
}


.care-value {
    color:
        #82777A;

    font-size:
        .69rem;

    line-height:
        1.25;

    white-space:
        normal;
}


/* ============================================================
   HEALTH CARDS
   ============================================================ */

.health-mini-card {
    height:
        92px;

    padding:
        .7rem;

    box-sizing:
        border-box;

    border-radius:
        16px;

    background:
        #FFFFFF;

    border:
        1px solid
        rgba(224,214,207,.85);

    box-shadow:
        0 4px 13px
        rgba(91,74,82,.055);

    transition:
        transform .18s ease;
}


.health-mini-card:hover {
    transform:
        translateY(-3px);
}


.health-mini-card .top {
    display:
        flex;

    align-items:
        center;

    gap:
        .5rem;

    color:
        #5D5358;

    font-family:
        'Poppins',
        sans-serif;

    font-size:
        .68rem;

    font-weight:
        800;
}


.health-mini-card .detail {
    color:
        #82777A;

    font-size:
        .66rem;

    margin-left:
        2.05rem;

    margin-top:
        .2rem;
}


.health-watch {
    border-radius:
        16px;

    background:
        linear-gradient(
            135deg,
            #FFF0F1,
            #FFF8F8
        );

    border:
        1px solid
        #F4CDD3;

    box-shadow:
        0 4px 13px
        rgba(229,72,93,.06);

    padding:
        .7rem
        .8rem;

    min-height:
        92px;

    box-sizing:
        border-box;
}


.health-watch-title {
    color:
        #D82E55;

    font-family:
        'Poppins',
        sans-serif;

    font-size:
        .73rem;

    font-weight:
        800;

    margin-bottom:
        .25rem;
}


.health-watch-row {
    display:
        flex;

    align-items:
        flex-start;

    gap:
        .45rem;

    padding:
        .25rem 0;

    color:
        #655A60;

    font-size:
        .66rem;
}


.health-watch-row + .health-watch-row {
    border-top:
        1px solid
        #F2DDE0;
}


.health-watch-row b {
    font-family:
        'Poppins',
        sans-serif;

    font-size:
        .66rem;

    color:
        #655A60;
}


.health-watch-row span {
    color:
        #82777A;

    display:
        block;
}


/* ============================================================
   CARE TIP
   ============================================================ */

.care-tip-card {
    position:
        relative;

    overflow:
        hidden;

    border-radius:
        16px;

    padding:
        .9rem
        1.05rem;

    min-height:
        65px;

    background:
        linear-gradient(
            105deg,
            #EEF8E9,
            #F3F9E9 55%,
            #EAF5F4
        );

    border:
        1px solid
        #D8EACF;

    box-shadow:
        0 4px 13px
        rgba(91,74,82,.05);
}


.care-tip-title {
    color:
        #197B8A;

    font-family:
        'Poppins',
        sans-serif;

    font-size:
        .72rem;

    font-weight:
        800;

    margin-bottom:
        .18rem;
}


.care-tip-text {
    color:
        #6E6A68;

    font-size:
        .69rem;

    line-height:
        1.4;
}


/* ============================================================
   DASHBOARD CARDS
   ============================================================ */

.dash-card {
    min-height:
        80px;

    padding:
        .8rem
        .9rem;

    border-radius:
        14px;

    box-shadow:
        0 4px 13px
        rgba(91,74,82,.055);

    border:
        1px solid
        rgba(255,255,255,.65);
}


.dash-card .label {
    font-family:
        'Poppins',
        sans-serif;

    font-size:
        .63rem;

    color:
        #7B7074;

    font-weight:
        800;

    text-transform:
        uppercase;

    letter-spacing:
        .04em;
}


.dash-card .value {
    margin-top:
        .15rem;

    color:
        #5D5358;

    font-size:
        .75rem;

    font-weight:
        700;
}


/* ============================================================
   BUTTONS
   ============================================================ */

.stButton > button {
    min-height:
        2.4rem !important;

    border-radius:
        11px !important;

    border:
        1px solid
        #E8DED7 !important;

    background:
        #FFFFFF !important;

    color:
        #654F68 !important;

    font-family:
        'Quicksand',
        sans-serif !important;

    font-size:
        .76rem !important;

    font-weight:
        700 !important;

    box-shadow:
        0 3px 10px
        rgba(91,74,82,.045) !important;

    transition:
        all .18s ease !important;
}


.stButton > button:hover {
    border-color:
        #D9CBEA !important;

    background:
        #F7F2FC !important;

    color:
        #62466A !important;

    transform:
        translateY(-1px) !important;
}


.stButton > button[kind="primary"] {
    background:
        #E8DFFC !important;

    color:
        #62466A !important;

    border-color:
        #DCCAF0 !important;
}


/* ============================================================
   INPUTS
   ============================================================ */

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    border-radius:
        11px !important;

    border-color:
        #E8DED7 !important;

    font-family:
        'Quicksand',
        sans-serif !important;

    font-size:
        .78rem !important;
}


div[data-testid="stRadio"] label p,
div[data-testid="stCheckbox"] label p {
    font-size:
        .73rem !important;

    color:
        #6C6267 !important;
}


.stProgress > div > div > div > div {
    background:
        #A9D5B0 !important;
}


.stAlert {
    border-radius:
        12px !important;
}


/* ============================================================
   AI ASSISTANT
   ============================================================ */

.chat-answer {
    background:
        #FFFFFF;

    border:
        1px solid
        #E8DED7;

    border-radius:
        16px;

    padding:
        1rem;

    box-shadow:
        0 5px 16px
        rgba(91,74,82,.055);

    color:
        #62585C;

    font-size:
        .78rem;

    line-height:
        1.55;
}


.chat-chip {
    display:
        inline-block;

    background:
        #E8DFFC;

    color:
        #7650A6;

    border-radius:
        999px;

    padding:
        .25rem
        .65rem;

    font-size:
        .66rem;

    font-weight:
        700;

    margin-bottom:
        .55rem;
}


/* ============================================================
   FOOTER
   ============================================================ */

.pawpal-footer {
    text-align:
        center;

    padding:
        1.3rem 0 .2rem;

    color:
        #978B8D;

    font-size:
        .68rem;
}


/* ============================================================
   MOBILE
   ============================================================ */

@media (max-width: 760px) {

    .block-container {
        padding-left:
            .7rem;

        padding-right:
            .7rem;
    }


    .pet-hero {
        min-height:
            125px;

        padding:
            .7rem;
    }


    .pet-hero-avatar {
        width:
            82px;

        height:
            82px;

        flex-basis:
            82px;

        font-size:
            2.8rem;
    }


    .pet-hero-name {
        font-size:
            1.45rem;
    }


    .pet-hero-note {
        display:
            none;
    }


    .pet-hero-copy {
        min-width:
            0;
    }


    .page-heading-title {
        font-size:
            1.55rem;
    }


    .care-info-card {
        min-height:
            88px;

        height:
            88px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# TOP HERO
# ============================================================


def get_pet_image_html(pet_type, breed):
    """
    Loads the correct pet breed image from the assets folder.
    Falls back to the pet emoji if no image is found.
    """

    # Map each pet breed to its image filename
    PET_IMAGES = {
        "labrador": "labrador.jpg",
        "beagle": "beagle.jpg",
        "german shepherd": "german sephard.jpg",

        "ragdoll": "ragdolll.jpg",
        "persian": "persian.jpg",
        "maine coon": "mainecoon.jpg",

        "budgie": "budgie.jpg",
        "betta": "betta.jpg",
        "gold fish": "gold fish.jpg",

        "syrian": "syrian.jpg",
        "holland lop": "holland lop.jpg",
    }

    # Normalize the breed name from the dataset
    breed_key = str(breed).strip().lower()

    filename = PET_IMAGES.get(breed_key)

    if filename:
        image_path = Path("assets") / filename

        if image_path.exists():
            try:
                encoded = base64.b64encode(
                    image_path.read_bytes()
                ).decode("utf-8")

                mime_type = (
                    mimetypes.guess_type(str(image_path))[0]
                    or "image/jpeg"
                )

                return (
                    f'<img src="data:{mime_type};base64,'
                    + encoded
                    + '" style="width:100%;height:100%;'
                      'object-fit:cover;border-radius:50%;" />'
                )

            except Exception:
                pass

    # Fallback if the breed image is missing
    return get_pet_icon(pet_type)



def get_animals_image_html():
    """
    Always loads animals.jpg for the top PawPal header.
    """

    image_path = Path("assets/animals.jpg")

    if image_path.exists():
        try:
            encoded = base64.b64encode(
                image_path.read_bytes()
            ).decode("utf-8")

            return (
                '<img src="data:image/jpeg;base64,'
                + encoded
                + '" style="width:100%;height:100%;'
                'object-fit:contain;border-radius:50%;" />'
            )

        except Exception:
            pass

    return "🐾"
 

def render_pet_hero():

    profile = st.session_state.get("profile")

    if profile:

        pet_name = profile.get("name", "Your Pet")
        pet_type = profile.get("type", "Pet")
        pet_breed = profile.get("breed", "")
        pet_age = profile.get("age", "")
        pet_requirement = profile.get(
            "requirement",
            "Personalized Care"
        )

        pet_icon = get_pet_icon(pet_type)
        badge = "✦ Personalized Pet Care"

    else:

        pet_name = "Your Pet"
        pet_type = "Pet"
        pet_breed = ""
        pet_age = ""
        pet_requirement = "Personalized Care"
        pet_icon = "🐾"
        badge = "✦ Personalized Pet Care"

    hero_visual = get_animals_image_html()

    render_html(
        f"""
        <div class="pet-hero">

            <div class="pet-hero-avatar">
                {hero_visual}
            </div>

            <div class="pet-hero-copy">

                <div class="pet-hero-badge">
                    {badge}
                </div>

                <div class="pet-hero-name">
                    Pawpal
                </div>

                <div class="pet-hero-meta">
                    {pet_icon} {safe(pet_name)}
                    • {safe(pet_breed)}
                    • {safe(pet_type)}
                </div>

                <div style="
                    font-size:.68rem;
                    color:#776D72;
                    margin-top:.15rem;
                ">
                    Personalized Care Guide
                </div>

                <div class="pet-hero-pill">
                    ✨ {safe(pet_requirement)}
                </div>

            </div>

            <div class="pet-hero-note">
                Happy Pets<br>
                Make Happy Homes ♡
            </div>

        </div>
        """
    )


# ============================================================
# NAVBAR
# ============================================================

def render_navbar():
    with st.container(key="pawpal_navbar"):
        cols = st.columns([1.0, 0.9, 0.9, 1.0, 1.15, 0.75])

        with cols[0]:
            render_html(
                '<div style="font-family:Poppins,sans-serif;font-weight:800;color:#68486D;font-size:.82rem;padding:.35rem .2rem;">🐾 PawPal</div>'
            )

        labels = ["Home", "My Pet", "Care Guide", "AI Assistant", "About"]

        for col, label in zip(cols[1:], labels):
            with col:
                if st.button(
                    label,
                    key=f"nav_{label}",
                    type="primary" if st.session_state.page == label else "secondary",
                    use_container_width=True,
                ):
                    go_to(label)
                    st.rerun()


# ============================================================
# PAGE HEADINGS
# ============================================================

def render_page_heading(icon, title, subtitle):
    render_html(
        f"""
        <div class="page-heading">
            <div class="page-heading-icon">{icon}</div>
            <div class="page-heading-title">{title}</div>
        </div>

        <div class="page-heading-underline"></div>

        <div class="section-sub">
            {subtitle}
        </div>
        """
    )


def render_section_heading(icon, title):
    render_html(
        f"""
        <div class="section-heading">
            <span class="mini-icon">{icon}</span>
            <span>{title}</span>
        </div>
        """
    )


# ============================================================

# ============================================================
# HOME — PET RECOMMENDATION
# ============================================================

def render_home():

    render_page_heading(
        "🐾",
        "Find Your Perfect Pet",
        ""
    )

    st.write("")

    # ========================================================
    # LIFESTYLE QUIZ
    # ========================================================

    render_section_heading(
        "🏠",
        "Tell Us About Your Lifestyle"
    )

    col1, col2 = st.columns(2, gap="large")

    # ========================================================
    # LEFT COLUMN
    # ========================================================

    with col1:

        with st.container(
            border=True,
            key="quiz_home_card"
        ):
            st.markdown(
                '<div class="quiz-card-title">🏠 Home Type</div>',
                unsafe_allow_html=True
            )

            home = st.radio(
                "Home Type",
                ["Apartment", "House"],
                horizontal=True,
                label_visibility="collapsed",
                key="q_home"
            )

        with st.container(
            border=True,
            key="quiz_children_card"
        ):
            st.markdown(
                '<div class="quiz-card-title">👶 Do you have children?</div>',
                unsafe_allow_html=True
            )

            children = st.radio(
                "Children",
                ["Yes", "No"],
                horizontal=True,
                label_visibility="collapsed",
                key="q_children"
            )

        with st.container(
            border=True,
            key="quiz_beginner_card"
        ):
            st.markdown(
                '<div class="quiz-card-title">🌱 First-time pet owner?</div>',
                unsafe_allow_html=True
            )

            beginner = st.radio(
                "Beginner",
                ["Yes", "No"],
                horizontal=True,
                label_visibility="collapsed",
                key="q_beginner"
            )

    # ========================================================
    # RIGHT COLUMN
    # ========================================================

    with col2:

        with st.container(
            border=True,
            key="quiz_climate_card"
        ):
            st.markdown(
                '<div class="quiz-card-title">🌤️ Climate</div>',
                unsafe_allow_html=True
            )

            climate = st.radio(
                "Climate",
                ["Hot", "Cold", "Moderate"],
                horizontal=True,
                label_visibility="collapsed",
                key="q_climate"
            )

        with st.container(
            border=True,
            key="quiz_budget_card"
        ):
            st.markdown(
                '<div class="quiz-card-title">💰 Maintenance Budget</div>',
                unsafe_allow_html=True
            )

            budget = st.select_slider(
                "Maintenance Budget",
                options=["Low", "Medium", "High"],
                value="Low",
                label_visibility="collapsed",
                key="q_budget"
            )

        with st.container(
            border=True,
            key="quiz_activity_card"
        ):
            st.markdown(
                '<div class="quiz-card-title">⚡ Activity Level</div>',
                unsafe_allow_html=True
            )

            activity = st.select_slider(
                "Activity Level",
                options=["Low", "Medium", "High"],
                value="Low",
                label_visibility="collapsed",
                key="q_activity"
            )

        with st.container(
            border=True,
            key="quiz_exercise_card"
        ):
            st.markdown(
                '<div class="quiz-card-title">🏃 Exercise Time</div>',
                unsafe_allow_html=True
            )

            exercise = st.select_slider(
                "Exercise Time",
                options=["Low", "Medium", "High"],
                value="Low",
                label_visibility="collapsed",
                key="q_exercise"
            )

    # ========================================================
    # CALCULATE LIVE MATCHES
    # ========================================================

    live_results = recommend_pets(
        home=home.lower(),
        children=children.lower(),
        beginner=beginner.lower(),
        activity=activity.lower(),
        budget=budget.lower(),
        climate=climate.lower(),
        exercise=exercise.lower()
    )

    strong_matches = int(
        (live_results["Score"] >= 4).sum()
    )

    render_html(
        f"""
        <div class="match-counter">
            <span class="match-paw">🐾</span>
            <span class="count">{strong_matches}</span>
            <span class="match-text">
                {"breed" if strong_matches == 1 else "breeds"}
                look like a strong match so far
            </span>
        </div>
        """
    )

    st.write("")

    # ========================================================
    # FIND MY PERFECT PET
    # ========================================================

    with st.container(key="find_pet_btn"):

        clicked = st.button(
            "🐾 Find My Perfect Pet",
            type="primary",
            use_container_width=True
        )

    if clicked:

        st.session_state.recommendation_results = live_results

        st.session_state.recommendation_answers = {
            "home": home,
            "children": children,
            "beginner": beginner,
            "activity": activity,
            "budget": budget,
            "climate": climate,
            "exercise": exercise,
        }

        st.session_state.selected_recommendation = None

        st.rerun()

    # ========================================================
    # SHOW SAVED RESULTS
    # ========================================================

    results = st.session_state.recommendation_results

    if results is None:
        return

    render_section_heading(
        "🐾",
        "Your PawPal Recommendations"
    )

    render_html(
        """
        <div class="care-tip-card">
            <div class="care-tip-title">
                🎯 Matched to your lifestyle
            </div>

            <div class="care-tip-text">
                These pets received the highest scores
                based on the answers you provided.
            </div>
        </div>
        """
    )

    st.write("")

    # ========================================================
    # TOP 5 RESULTS
    # ========================================================

    top_results = results.head(5)

    for index, row in top_results.iterrows():

        pet_type = str(
            row.get("Pet_Type", "Pet")
        )

        breed = str(
            row.get("Breed", "Unknown Breed")
        )

        score = int(
            row.get("Score", 0)
        )

        reason_text = str(
            row.get("Reason", "")
        ).strip()

        reasons = [
            reason.strip()
            for reason in reason_text.split(",")
            if reason.strip()
        ]

        icon = get_pet_icon(pet_type)
        color = get_pet_color(pet_type)

        # ----------------------------------------------------
        # RECOMMENDATION CARD
        # ----------------------------------------------------

        render_html(
            f"""
            <div
                class="pawpal-card"
                style="
                    background:
                        linear-gradient(
                            135deg,
                            {color},
                            #FFFFFF
                        );
                    margin-bottom:.8rem;
                "
            >

                <div style="
                    display:flex;
                    align-items:center;
                    gap:.8rem;
                ">

                    <div
                        class="icon-badge"
                        style="
                            background:#FFFFFF;
                            font-size:1.6rem;
                        "
                    >
                        {icon}
                    </div>

                    <div style="flex:1;">

                        <div style="
                            font-family:Poppins,sans-serif;
                            font-size:1rem;
                            font-weight:800;
                            color:#5B3D60;
                        ">
                            {safe(breed)}
                        </div>

                        <div style="
                            color:#776D72;
                            font-size:.72rem;
                            font-weight:600;
                        ">
                            {safe(pet_type)}
                        </div>

                    </div>

                    <div style="
                        background:#FFFFFF;
                        padding:.4rem .75rem;
                        border-radius:999px;
                        color:#68486D;
                        font-size:.7rem;
                        font-weight:800;
                    ">
                        ⭐ {score}/7 Match
                    </div>

                </div>

            </div>
            """
        )

        # ----------------------------------------------------
        # WHY THIS PET?
        # ----------------------------------------------------

        if reasons:

            reason_html = "".join(
                f"<span style='margin-right:.5rem;'>✔ {safe(reason)}</span>"
                for reason in reasons
            )

            render_html(
                f"""
                <div style="
                    margin-top:-.55rem;
                    margin-bottom:.65rem;
                    padding:.6rem .8rem;
                    color:#766B70;
                    font-size:.68rem;
                ">
                    <b>Why this pet?</b><br>
                    {reason_html}
                </div>
                """
            )

        # ----------------------------------------------------
        # CARE GUIDE BUTTON
        # ----------------------------------------------------

        if st.button(
            f"📖 View {breed} Care Guide",
            key=f"recommendation_{index}",
            use_container_width=True
        ):

            st.session_state.selected_recommendation = {
                "Pet_Type": pet_type,
                "Breed": breed,
            }

            st.session_state.care_pet_type = pet_type
            st.session_state.care_breed = breed

            go_to("Care Guide")
            st.rerun()

    # ========================================================
    # TOP MATCHING PET
    # ========================================================

    if not results.empty:

        best = results.iloc[0]

        best_type = str(
            best.get("Pet_Type", "Pet")
        )

        best_breed = str(
            best.get("Breed", "Unknown Breed")
        )

        best_score = int(
            best.get("Score", 0)
        )

        best_icon = get_pet_icon(best_type)

        best_description = best.get(
            "Description",
            "No description available."
        )

        render_section_heading(
            "✨",
            "Top Matching Pet"
        )

        render_html(
            f"""
            <div class="care-tip-card">

                <div class="care-tip-title">
                    {best_icon} {safe(best_breed)}
                </div>

                <div class="care-tip-text">

                    <b>Pet Type:</b>
                    {safe(best_type)}

                    <br>

                    <b>Match Score:</b>
                    {best_score}/7

                    <br><br>

                    {safe(best_description)}

                </div>

            </div>
            """
        )



# MY PET
# ============================================================
# ============================================================
# PERSONALIZED PET REQUIREMENT
# ============================================================

def render_pet_requirement(profile):
    """
    Show personalized care guidance based on the
    requirement saved for the selected pet.
    """

    if not profile:
        return

    pet_name = profile.get("name", "Your Pet")
    pet_type = profile.get("type", "")
    breed = profile.get("breed", "")
    age = profile.get("age", 0)
    requirement = profile.get(
        "requirement",
        "General Wellness"
    )

    rec = get_recommendations(
        pet_type,
        breed,
        age,
        requirement
    )

    requirement_tips = {
        "General Wellness": [
            "Maintain a consistent daily routine.",
            "Provide balanced nutrition appropriate for the pet's age and size.",
            "Keep fresh water available and monitor changes in appetite or behavior.",
            "Schedule regular wellness checks with a veterinarian.",
        ],

        "Weight Management": [
            "Monitor your pet's food portions rather than feeding freely.",
            "Keep treats controlled and include them when considering the day's total food.",
            "Encourage regular age-appropriate physical activity.",
            "Monitor your pet's body condition and weight over time.",
            "If you are concerned about your pet's weight, discuss an appropriate feeding plan with a veterinarian.",
        ],

        "Active / Exercise": [
            "Provide regular physical activity suitable for the pet's energy level.",
            "Combine physical activity with safe mental enrichment.",
            "Keep exercise age-appropriate.",
            "Watch for unusual tiredness or changes in activity.",
        ],

        "Skin & Coat Care": [
            "Maintain a regular grooming routine.",
            "Check the skin and coat regularly for changes.",
            "Keep nails and ears appropriately maintained.",
            "Monitor unusual scratching, irritation or coat changes.",
        ],

        "Senior Wellness": [
            "Provide comfortable resting areas.",
            "Keep activity gentle and appropriate for the pet's age.",
            "Monitor changes in appetite, movement and behavior.",
            "Maintain regular wellness checks.",
        ],

        "Young Pet Care": [
            "Maintain a consistent daily routine.",
            "Provide age-appropriate nutrition.",
            "Give safe opportunities for activity and socialization.",
            "Keep regular veterinary care up to date.",
        ],
    }

    tips = requirement_tips.get(
        requirement,
        requirement_tips["General Wellness"]
    )

    render_section_heading(
        "💡",
        f"{pet_name}'s {requirement}"
    )

    # Main requirement card
    render_html(
        f"""
        <div class="pawpal-card" style="
            background:linear-gradient(
                135deg,
                #F3ECFC,
                #FFFFFF
            );
            border:1px solid #DDD0EE;
            margin-bottom:.8rem;
        ">

            <div style="
                display:flex;
                align-items:center;
                gap:.8rem;
                margin-bottom:.7rem;
            ">

                <div class="icon-badge"
                     style="
                        background:#DDD6F3;
                        font-size:1.35rem;
                     ">
                    💡
                </div>

                <div>
                    <div style="
                        font-family:Poppins,sans-serif;
                        font-size:1rem;
                        font-weight:800;
                        color:#5B3D60;
                    ">
                        {safe(requirement)}
                    </div>

                    <div style="
                        color:#776D72;
                        font-size:.7rem;
                        font-weight:600;
                    ">
                        Personalized for
                        {safe(pet_name)}
                        · {safe(breed)}
                    </div>
                </div>

            </div>

            <div style="
                color:#665C61;
                font-size:.75rem;
                line-height:1.6;
                margin-bottom:.8rem;
            ">
                {safe(rec["requirement_note"])}
            </div>

        </div>
        """
    )

    # Individual tips
    for tip in tips:

        render_html(
            f"""
            <div style="
                background:#FFFFFF;
                border:1px solid #ECE4DD;
                border-radius:14px;
                padding:.65rem .85rem;
                margin-bottom:.45rem;
                color:#665C61;
                font-size:.72rem;
                line-height:1.5;
            ">
                <span style="
                    color:#7650A6;
                    font-weight:800;
                    margin-right:.4rem;
                ">
                    ✓
                </span>
                {safe(tip)}
            </div>
            """
        )
def render_my_pet():
    render_page_heading(
        "🐾",
        "My Pet",
        "Create a profile to make PawPal's care guidance more personal."
    )

    pet_types = get_pet_types()
    if not pet_types:
        st.error("No pet types were found in your dataset.")
        return

    profile = st.session_state.profile or {}

    c1, c2, c3, c4 = st.columns([1.1, 1, .7, 1.25])

    with c1:
        pet_name = st.text_input(
            "Pet Name",
            value=profile.get("name", "Buddy")
        )

    with c2:
        current_type = profile.get("type", pet_types[0])
        if current_type not in pet_types:
            current_type = pet_types[0]

        pet_type = st.selectbox(
            "Pet Type",
            pet_types,
            index=pet_types.index(current_type),
            format_func=lambda x: f"{get_pet_icon(x)}  {x}",
        )

    with c3:
        age = st.number_input(
            "Age (years)",
            min_value=0.0,
            max_value=25.0,
            value=float(profile.get("age", 2.0)),
            step=.5,
        )

    with c4:
        breeds = get_breeds(pet_type)
        current_breed = profile.get("breed", breeds[0] if breeds else "")

        if current_breed not in breeds and breeds:
            current_breed = breeds[0]

        breed = st.selectbox(
            "Breed",
            breeds if breeds else [""],
            index=(
                breeds.index(current_breed)
                if breeds and current_breed in breeds
                else 0
            ),
        )

    requirements = [
        "General Wellness",
        "Weight Management",
        "Active / Exercise",
        "Skin & Coat Care",
        "Senior Wellness",
        "Young Pet Care",
    ]

    requirement = st.selectbox(
        "Care Requirement",
        requirements,
        index=requirements.index(
            profile.get("requirement", requirements[0])
        ),
    )

    render_html(
        f"""
        <div class="care-tip-card" style="margin-top:.7rem;">
            <div class="care-tip-title">✨ Profile Preview</div>
            <div class="care-tip-text">
                {get_pet_icon(pet_type)} You're creating a profile for
                <b>{safe(pet_type)} — {safe(breed)}</b>.
            </div>
        </div>
        """
    )

    st.write("")

    if st.button("🐾 Save Pet Profile", use_container_width=True):

        pet_name = pet_name.strip() or "Your pet"

        profile = {
            "name": pet_name,
            "type": pet_type,
            "breed": breed,
            "age": age,
            "requirement": requirement,
        }

        # Save to SQLite and get the unique database ID
        saved_pet_id = save_pet(
            pet_name,
            pet_type,
            breed,
            age,
            requirement
        )

        # Keep the saved pet (including its unique ID) as the active profile
        profile["id"] = saved_pet_id
        st.session_state.profile = profile

        st.success(
            f"{pet_name}'s profile has been saved successfully! 🎉"
        )

        st.rerun()

    # ============================================================
    # STORED PET INFORMATION
    # ============================================================

    st.divider()

    render_section_heading(
        "📖",
        "Your Pets"
    )

    pets = get_all_pets()

    if "show_all_pets" not in st.session_state:
        st.session_state.show_all_pets = False

    if "delete_pet_id" not in st.session_state:
        st.session_state.delete_pet_id = None

    if pets:

        st.caption(
            "Your 3 most recent pets are shown here. Use View All Pets to see the complete list. 🐾"
        )

        st.write("")

        active_profile = st.session_state.get("profile") or {}

        def render_saved_pet_cards(pet_rows):

            for start_index in range(0, len(pet_rows), 3):

                cols = st.columns(3, gap="medium")

                for i, pet in enumerate(pet_rows[start_index:start_index + 3]):

                    pet_id = pet[0]
                    pet_name = pet[1]
                    pet_type = pet[2]
                    pet_breed = pet[3]
                    pet_age = pet[4]
                    pet_requirement = pet[5]

                    if active_profile.get("id") is not None:
                        is_active = active_profile.get("id") == pet_id
                    else:
                        is_active = (
                            active_profile.get("name") == pet_name
                            and active_profile.get("breed") == pet_breed
                            and active_profile.get("type") == pet_type
                            and str(active_profile.get("age")) == str(pet_age)
                            and active_profile.get("requirement") == pet_requirement
                        )

                    icon = get_pet_icon(pet_type)
                    color = get_pet_color(pet_type)

                    active_badge = ""
                    if is_active:
                        active_badge = """
                        <div style="
                            position:absolute;
                            top:.6rem;
                            right:.65rem;
                            background:linear-gradient(120deg,#B98CE0,#7FCBA8);
                            color:#FFFFFF;
                            font-size:.55rem;
                            font-weight:800;
                            letter-spacing:.04em;
                            padding:.18rem .5rem;
                            border-radius:999px;
                        ">
                            ✦ ACTIVE
                        </div>
                        """

                    with cols[i]:

                        render_html(
                            f"""
                            <div class="pawpal-card" style="
                                background:linear-gradient(135deg,{color},#FFFFFF);
                                border:{"2px solid #8A5FB0" if is_active else "1px solid var(--border)"};
                                position:relative;
                                margin-bottom:.45rem;
                            ">

                                {active_badge}

                                <div style="display:flex;align-items:center;gap:.75rem;">

                                    <div class="icon-badge" style="
                                        background:#FFFFFF;
                                        font-size:1.6rem;
                                        flex:0 0 44px;
                                    ">
                                        {icon}
                                    </div>

                                    <div style="min-width:0;padding-right:3.3rem;">

                                        <div style="
                                            font-family:Poppins,sans-serif;
                                            font-size:.95rem;
                                            font-weight:800;
                                            color:#5B3D60;
                                            white-space:nowrap;
                                            overflow:hidden;
                                            text-overflow:ellipsis;
                                        ">
                                            {safe(pet_name)}
                                        </div>

                                        <div style="color:#776D72;font-size:.7rem;font-weight:600;">
                                            {safe(pet_breed)} • {safe(pet_type)}
                                        </div>

                                    </div>

                                </div>

                                <div style="
                                    margin-top:.6rem;
                                    display:flex;
                                    align-items:center;
                                    justify-content:space-between;
                                    gap:.5rem;
                                ">

                                    <span style="
                                        background:#FFFFFF;
                                        color:#68486D;
                                        font-size:.64rem;
                                        font-weight:700;
                                        padding:.22rem .6rem;
                                        border-radius:999px;
                                    ">
                                        {pet_age} yrs
                                    </span>

                                    <span style="color:#8B8083;font-size:.66rem;text-align:right;">
                                        {safe(pet_requirement)}
                                    </span>

                                </div>

                            </div>
                            """
                        )

                        if st.session_state.delete_pet_id == pet_id:

                            st.warning(
                                f"Delete {pet_name}'s profile? This cannot be undone."
                            )

                            confirm_col, cancel_col = st.columns(2)

                            with confirm_col:
                                if st.button(
                                    "🗑 Yes, Delete",
                                    key=f"confirm_delete_{pet_id}",
                                    use_container_width=True,
                                ):
                                    delete_pet_by_id(pet_id)

                                    current_profile = st.session_state.get("profile") or {}

                                    if current_profile.get("id") == pet_id:
                                        remaining = get_all_pets()

                                        if remaining:
                                            latest = remaining[0]
                                            st.session_state.profile = {
                                                "id": latest[0],
                                                "name": latest[1],
                                                "type": latest[2],
                                                "breed": latest[3],
                                                "age": latest[4],
                                                "requirement": latest[5],
                                            }
                                            st.session_state.care_pet_type = latest[2]
                                            st.session_state.care_breed = latest[3]
                                        else:
                                            st.session_state.profile = None

                                    st.session_state.delete_pet_id = None
                                    st.rerun()

                            with cancel_col:
                                if st.button(
                                    "Cancel",
                                    key=f"cancel_delete_{pet_id}",
                                    use_container_width=True,
                                ):
                                    st.session_state.delete_pet_id = None
                                    st.rerun()

                        else:

                            action_col, delete_col = st.columns([1.65, 1], gap="small")

                            with action_col:
                                if st.button(
                                    "✓ Active Pet" if is_active else f"🐾 Select {pet_name}",
                                    key=f"select_saved_pet_{pet_id}",
                                    use_container_width=True,
                                    type="primary" if is_active else "secondary",
                                    disabled=is_active,
                                ):
                                    st.session_state.profile = {
                                        "id": pet_id,
                                        "name": pet_name,
                                        "type": pet_type,
                                        "breed": pet_breed,
                                        "age": pet_age,
                                        "requirement": pet_requirement,
                                    }

                                    st.session_state.care_pet_type = pet_type
                                    st.session_state.care_breed = pet_breed
                                    st.session_state.selected_recommendation = None
                                    st.rerun()

                            with delete_col:
                                if st.button(
                                    "🗑 Delete",
                                    key=f"delete_saved_pet_{pet_id}",
                                    use_container_width=True,
                                ):
                                    st.session_state.delete_pet_id = pet_id
                                    st.rerun()

                        st.write("")

        if st.session_state.show_all_pets:
            visible_pets = pets
        else:
            visible_pets = pets[:3]

        render_saved_pet_cards(visible_pets)
        # ============================================================
# PERSONALIZED REQUIREMENT FOR ACTIVE PET
# ============================================================

        active_profile = st.session_state.get("profile")

        if active_profile:
            render_pet_requirement(active_profile)

        if len(pets) > 3:

            st.write("")

            if st.session_state.show_all_pets:
                if st.button(
                    "↑ Show Less Pets",
                    key="show_less_pets",
                    use_container_width=True,
                ):
                    st.session_state.show_all_pets = False
                    st.session_state.delete_pet_id = None
                    st.rerun()
            else:
                remaining_count = len(pets) - 3
                if st.button(
                    f"↓ View All Pets ({remaining_count} more)",
                    key="view_all_pets",
                    use_container_width=True,
                ):
                    st.session_state.show_all_pets = True
                    st.rerun()

        st.caption(
            "📁 Your pet profiles are stored locally in database/pawpal.db"
        )

    else:
        st.info(
            "No pet profiles are currently stored. Create your first profile above! 🐾"
        )

    if not st.session_state.profile:
        st.info(
            "Save your pet profile above to see personalized information. 🐾"
        )
        return

    profile = st.session_state.profile
    rec = get_recommendations(
        profile["type"],
        profile["breed"],
        profile["age"],
        profile["requirement"],
    )
    pet_info = get_pet_info(profile["type"], profile["breed"])

    render_section_heading("📋", f"{profile['name']}'s Dashboard")

    pet_color = get_pet_color(profile["type"])
    dashboard = [
        ("PET", f"{profile['name']} · {profile['breed']}", pet_color),
        ("TYPE", profile["type"], "#DDD6F3"),
        ("AGE", f"{profile['age']} yrs · {rec['age_group']}", "#F8DDEB"),
        ("ENERGY", get_value(pet_info or {}, "Energy_Level", "Activity_Level"), "#D9EEF7"),
        ("GROOMING", get_value(pet_info or {}, "Grooming_Level", "Grooming"), "#DDEEDB"),
        ("MAINTENANCE", get_value(pet_info or {}, "Maintenance_Cost"), "#FCE4D6"),
    ]

    cols = st.columns(3, gap="medium")
    for i, (label, value, color) in enumerate(dashboard):
        with cols[i % 3]:
            render_html(
                f"""
                <div class="dash-card" style="background:{color};">
                    <div class="label">{safe(label)}</div>
                    <div class="value">{safe(value)}</div>
                </div>
                """
            )
        if i % 3 == 2:
            st.write("")

    render_section_heading("📊", "About Your Pet")

    info_items = [
        ("🏠 Apartment Friendly", get_value(pet_info or {}, "Apartment_Friendly")),
        ("👶 Child Friendly", get_value(pet_info or {}, "Child_Friendly")),
        ("🧠 Intelligence", get_value(pet_info or {}, "Intelligence")),
        ("🪮 Shedding", get_value(pet_info or {}, "Shedding")),
        ("🏃 Exercise Need", get_value(pet_info or {}, "Exercise_Need", "Exercise")),
        ("🌤️ Climate", get_value(pet_info or {}, "Climate_Suitability")),
    ]

    cols = st.columns(3, gap="medium")
    for i, (label, value) in enumerate(info_items):
        with cols[i % 3]:
            render_html(
                f"""
                <div class="dash-card" style="background:{pet_color};">
                    <div class="label">{safe(label)}</div>
                    <div class="value">{safe(value)}</div>
                </div>
                """
            )
        if i % 3 == 2:
            st.write("")

    render_section_heading("✨", "Recommended for Your Pet")

    rec_cards = [
        ("🥗", "Nutrition", rec["nutrition"], "#FCE4D6"),
        ("🏃", "Exercise", rec["exercise"], "#DDEEDB"),
        ("💧", "Hydration", rec["hydration"], "#D9EEF7"),
        ("✂️", "Grooming", rec["grooming"], "#F8DDEB"),
        ("💡", profile["requirement"], rec["requirement_note"], "#DDD6F3"),
        ("🐾", "About This Breed", rec["fact"], "#FFF0C9"),
    ]

    for start in range(0, len(rec_cards), 3):
        cols = st.columns(3, gap="medium")
        for i, (icon, title, text, color) in enumerate(rec_cards[start:start + 3]):
            with cols[i]:
                render_html(
                    f"""
                    <div class="pawpal-card home-card">
                        <div class="icon-badge" style="background:{color};">{icon}</div>
                        <h4>{safe(title)}</h4>
                        <p>{safe(text)}</p>
                    </div>
                    """
                )

    render_section_heading("💚", "PawPal Tip of the Day")
    tip = TIPS_POOL[date.today().toordinal() % len(TIPS_POOL)]

    render_html(
        f"""
        <div class="care-tip-card">
            <div class="care-tip-title">💡 PawPal Care Tip</div>
            <div class="care-tip-text">{safe(tip)}</div>
        </div>
        """
    )

    render_section_heading("😊", "Pet Mood Check-In")

    mood = st.radio(
        "How's your pet feeling today?",
        list(MOODS.keys()),
        index=(
            list(MOODS.keys()).index(st.session_state.mood)
            if st.session_state.mood in MOODS else 0
        ),
        horizontal=True,
    )
    st.session_state.mood = mood

    render_html(
        f"""
        <div class="pawpal-card">
            <p style="margin:0;">{safe(MOODS[mood])}</p>
        </div>
        """
    )

    render_section_heading("✓", "Today's Care Checklist")

    for task in TASKS:
        st.session_state.tasks_done[task] = st.checkbox(
            task,
            value=st.session_state.tasks_done.get(task, False),
            key=f"task_{task}",
        )

    done_count = sum(st.session_state.tasks_done.values())
    st.progress(done_count / len(TASKS))
    st.caption(f"{done_count}/{len(TASKS)} tasks completed today")


# ============================================================
# CARE GUIDE
# ============================================================

def render_care_guide():


    selected_recommendation = st.session_state.get(
        "selected_recommendation"
    )

    if selected_recommendation:

        selected_pet = selected_recommendation.get(
            "Pet_Type",
            ""
        )

        selected_breed = selected_recommendation.get(
            "Breed",
            ""
        )

        pet_name = selected_breed
        age = ""
        requirement = ""

        guide_mode = "general"

    # ============================================================
    # CASE 2: PERSONALIZED CARE GUIDE FROM MY PET
    # ============================================================

    else:

        profile = st.session_state.get("profile")

        if not profile:
            st.info(
                "🐾 Please create or select a pet profile first."
            )
            return

        pet_name = profile.get(
            "name",
            "Your Pet"
        )

        pet_type = profile.get(
            "type",
            ""
        )

        breed = profile.get(
            "breed",
            ""
        )

        age = profile.get(
            "age",
            ""
        )

        requirement = profile.get(
            "requirement",
            ""
        )

        selected_pet = pet_type
        selected_breed = breed

        guide_mode = "personalized"

    # ============================================================
    # GET CARE INFORMATION
    # ============================================================

    care_info = get_care_info(
        selected_pet,
        selected_breed
    )

    if care_info is None:

        st.warning(
            f"🐾 Care information for {selected_pet} - "
            f"{selected_breed} is not available in the care dataset."
        )

        return

    # Use the matched care record
    pet = care_info
    # ============================================================
    # PERSONALIZED CARE BANNER
    # ============================================================

    # ============================================================
# CARE GUIDE BANNER
# ============================================================

def render_care_guide():

    selected_recommendation = st.session_state.get(
        "selected_recommendation"
    )

    # ============================================================
    # GENERAL GUIDE FROM HOME
    # ============================================================

    if selected_recommendation:

        selected_pet = selected_recommendation.get(
            "Pet_Type",
            ""
        )

        selected_breed = selected_recommendation.get(
            "Breed",
            ""
        )

        pet_name = selected_breed
        age = ""
        requirement = ""

        guide_mode = "general"

    # ============================================================
    # PERSONALIZED GUIDE FROM MY PET
    # ============================================================

    else:

        profile = st.session_state.get("profile")

        if not profile:
            st.info("🐾 Please create or select a pet profile first.")
            return

        pet_name = profile.get("name", "Your Pet")
        pet_type = profile.get("type", "")
        breed = profile.get("breed", "")
        age = profile.get("age", "")
        requirement = profile.get("requirement", "")

        selected_pet = pet_type
        selected_breed = breed

        guide_mode = "personalized"

    # ============================================================
    # GET CARE INFORMATION
    # ============================================================

    care_info = get_care_info(
        selected_pet,
        selected_breed
    )

    if care_info is None:

        st.warning(
            f"🐾 Care information for {selected_pet} - "
            f"{selected_breed} is not available in the care dataset."
        )

        return

    pet = care_info

    # ============================================================
    # CARE GUIDE BANNER
    # ============================================================

    if guide_mode == "general":

        st.markdown(
            f"""
            <div class="care-personalized-banner">
                📖 <strong>{html.escape(selected_breed)}</strong> Care Guide
                <br>
                <span>
                    {html.escape(selected_pet)} • General Breed Care
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
            <div class="care-personalized-banner">
                🐾 <strong>{html.escape(pet_name)}</strong>'s Personalized Care Guide
                <br>
                <span>
                    {html.escape(selected_pet)} •
                    {html.escape(selected_breed)} •
                    Age: {html.escape(str(age))}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    # ============================================================
    # YOUR EXISTING CARE GUIDE CONTENT CONTINUES HERE
    # ============================================================

    # ============================================================
    # PAGE HEADING
    # ============================================================

    render_page_heading(
        "📖",
        "Care Guide",
        "Personalized care information for your pet's everyday needs."
    )

    # ============================================================
    # PET PROFILE BANNER
    # ============================================================

    pet_image = get_pet_image_html(
        selected_pet,
        selected_breed
    )

    render_html(
        f"""
        <div style="
            position:relative;
            overflow:hidden;
            margin:.3rem 0 1rem;
            padding:1rem 1.25rem;
            border-radius:18px;
            background:
                linear-gradient(
                    105deg,
                    #EEE9FA,
                    #FFF0F1 50%,
                    #E2F2FA
                );
            border:1px solid rgba(255,255,255,.8);
            box-shadow:
                0 6px 18px
                rgba(91,74,82,.07);
            display:flex;
            align-items:center;
            gap:.85rem;
        ">

            <div style="
                width:54px;
                height:54px;
                flex:0 0 54px;
                border-radius:50%;
                display:flex;
                align-items:center;
                justify-content:center;
                background:#FFFDF6;
                box-shadow:
                    0 4px 10px
                    rgba(91,74,82,.08);
                overflow:hidden;
            ">
                {pet_image}
            </div>

            <div>

                <div style="
                    color:#5B3D60;
                    font-family:Poppins,sans-serif;
                    font-size:1.05rem;
                    font-weight:800;
                ">
                    {safe(selected_breed)}
                </div>

                <div style="
                    color:#70666A;
                    font-size:.72rem;
                    font-weight:600;
                ">
                    {safe(selected_pet)}
                    · Personalized PawPal Care Guide 🐾
                </div>

            </div>

            <div style="
                margin-left:auto;
                background:#E7DFFC;
                color:#7650A6;
                border-radius:999px;
                padding:.35rem .75rem;
                font-size:.64rem;
                font-weight:700;
            ">
                ✨ Complete Care
            </div>

        </div>
        """
    )

    # ============================================================
    # QUICK CARE
    # ============================================================

    render_section_heading(
        "🐾",
        "Quick Care"
    )

    quick_care = [

        (
            "🍖",
            "Food",
            care_value(
                pet,
                "Food_Type"
            ),
            "#FCE4D6"
        ),

        (
            "🍴",
            "Feeding",
            care_value(
                pet,
                "Feeding_Frequency"
            ),
            "#E8DDFC"
        ),

        (
            "💧",
            "Daily Water",
            care_value(
                pet,
                "Daily_Water"
            ),
            "#D9EEF7"
        ),

        (
            "🏃",
            "Exercise",
            care_value(
                pet,
                "Exercise"
            ),
            "#DDEEDB"
        ),

        (
            "✂️",
            "Grooming",
            care_value(
                pet,
                "Grooming"
            ),
            "#F8DDEB"
        ),

        (
            "💰",
            "Monthly Cost",
            care_value(
                pet,
                "Average_Monthly_Cost"
            ),
            "#FFF0C9"
        ),
    ]

    for start in range(
        0,
        len(quick_care),
        3
    ):

        cols = st.columns(
            3,
            gap="medium"
        )

        for i, (
            item_icon,
            label,
            value,
            color
        ) in enumerate(
            quick_care[
                start:start + 3
            ]
        ):

            with cols[i]:

                render_html(
                    f"""
                    <div class="care-info-card">

                        <div
                            class="care-icon"
                            style="
                                background:{color};
                            "
                        >
                            {item_icon}
                        </div>

                        <div class="care-text">

                            <div class="care-label">
                                {safe(label)}
                            </div>

                            <div class="care-value">
                                {safe(value)}
                            </div>

                        </div>

                    </div>
                    """
                )

        st.write("")

    # ============================================================
    # HEALTH & PREVENTION
    # ============================================================

    render_section_heading(
        "🩺",
        "Health & Prevention"
    )

    health_cols = st.columns(
        4,
        gap="medium"
    )

    health_items = [

        (
            "💉",
            "Vaccination",
            care_value(
                pet,
                "Vaccination"
            ),
            "#DDEEDB"
        ),

        (
            "💊",
            "Deworming",
            care_value(
                pet,
                "Deworming"
            ),
            "#F8DDEB"
        ),

        (
            "🩺",
            "Vet Visit",
            care_value(
                pet,
                "Vet_Visit"
            ),
            "#D9EEF7"
        ),
    ]

    for i, (
        item_icon,
        label,
        value,
        color
    ) in enumerate(health_items):

        with health_cols[i]:

            render_html(
                f"""
                <div
                    class="health-mini-card"
                    style="
                        background:
                            linear-gradient(
                                135deg,
                                {color},
                                #FFFFFF
                            );
                    "
                >

                    <div class="top">

                        <span style="
                            width:34px;
                            height:34px;
                            border-radius:12px;
                            background:{color};
                            display:flex;
                            align-items:center;
                            justify-content:center;
                            font-size:1rem;
                        ">
                            {item_icon}
                        </span>

                        {safe(label)}

                    </div>

                    <div class="detail">
                        {safe(value)}
                    </div>

                </div>
                """
            )

    # ============================================================
    # HEALTH WATCH
    # ============================================================

    with health_cols[3]:

        render_html(
            f"""
            <div class="health-watch">

                <div class="health-watch-title">
                    ⚠ Health Watch
                </div>

                <div class="health-watch-row">

                    <b>⚠</b>

                    <div>

                        <b>
                            Common Diseases
                        </b>

                        <span>
                            {safe(
                                care_value(
                                    pet,
                                    "Common_Diseases"
                                )
                            )}
                        </span>

                    </div>

                </div>

                <div class="health-watch-row">

                    <b>ⓘ</b>

                    <div>

                        <b>
                            Warning Signs
                        </b>

                        <span>
                            {safe(
                                care_value(
                                    pet,
                                    "Warning_Signs"
                                )
                            )}
                        </span>

                    </div>

                </div>

            </div>
            """
        )

    # ============================================================
    # CARE TIPS
    # ============================================================

    render_section_heading(
        "💚",
        "Care Tips"
    )

    tip = care_value(
        pet,
        "Care_Tips",
        default=(
            "Keep your pet's daily routine consistent "
            "and monitor changes in appetite, energy "
            "and behavior."
        )
    )

    render_html(
        f"""
        <div class="care-tip-card">

            <div class="care-tip-title">
                💡 PawPal Care Tip
            </div>

            <div class="care-tip-text">
                {safe(tip)}
            </div>

        </div>
        """
    )

    # ============================================================
    # DATASET NOTE
    # ============================================================

    render_html(
        f"""
        <div style="
            text-align:center;
            color:#A19698;
            font-size:.62rem;
            margin-top:.7rem;
        ">

            🐾 PawPal care information for

            <b>
                {safe(selected_pet)}
                —
                {safe(selected_breed)}
            </b>

            is based on the structured pet-care dataset.

        </div>
        """
    )

# ============================================================
# AI ASSISTANT
# ============================================================

def render_ai_assistant():
    render_page_heading(
        "🤖",
        "Ask PawPal",
        "Ask simple pet-care questions and get profile-aware guidance."
    )

    profile = st.session_state.profile

    if profile:
        render_html(
            f"""
            <div class="care-tip-card">
                <div class="care-tip-title">🐾 Personalized for {safe(profile['name'])}</div>
                <div class="care-tip-text">
                    {safe(profile['type'])} · {safe(profile['breed'])} · {profile['age']} years
                </div>
            </div>
            """
        )
    else:
        st.info("Set up a pet profile in My Pet for more personalized answers.")

    render_section_heading("💬", "Common Questions")

    for start in range(0, len(COMMON_QUESTIONS), 2):
        cols = st.columns(2, gap="medium")

        for i, question in enumerate(COMMON_QUESTIONS[start:start + 2]):
            with cols[i]:
                if st.button(
                    question,
                    key=f"cq_{start}_{i}",
                    use_container_width=True,
                ):
                    st.session_state.chat_question = question
                    st.session_state.chat_answer = ask_pawpal(
                        question,
                        profile
                    )

    render_section_heading("✏️", "Ask Your Own Question")

    user_q = st.text_input(
        "Question",
        placeholder="e.g. What grooming does my pet need?",
        label_visibility="collapsed",
    )

    if st.button("💬 Ask PawPal", use_container_width=True):
        if user_q.strip():
            st.session_state.chat_question = user_q
            st.session_state.chat_answer = ask_pawpal(
                user_q,
                profile
            )

    if st.session_state.chat_answer:
        answer = safe(st.session_state.chat_answer).replace("\n", "<br>")

        render_html(
            f"""
            <div class="chat-answer">
                <div class="chat-chip">You asked</div>

                <div style="font-weight:700;color:#5B5358;">
                    {safe(st.session_state.chat_question)}
                </div>

                <hr style="
                    border:0;
                    border-top:1px solid #EEE6DE;
                    margin:.7rem 0;
                ">

                <b style="color:#68486D;">🐾 PawPal:</b>
                <br><br>
                {answer}
            </div>
            """
        )


# ============================================================
# ABOUT
# ============================================================

def render_about():
    render_page_heading(
        "💕",
        "About PawPal",
        "A friendly pet-care experience built around structured pet information."
    )

    render_html(
        """
        <div class="pawpal-card">
            <h4>🐾 What is PawPal?</h4>

            <p>
                PawPal helps pet owners understand day-to-day needs such as
                nutrition, exercise, grooming and general wellness.
            </p>

            <p>
                The app uses structured pet-care information and creates a
                personalized experience from pet type, breed and age.
            </p>

            <p>
                PawPal is informational and does not replace advice from a
                licensed veterinarian.
            </p>
        </div>
        """
    )

    render_section_heading("📊", "PawPal Dataset")

    cols = st.columns(3, gap="medium")

    summary = [
        ("PET TYPES", len(get_pet_types()), "#DDEEDB"),
        ("BREEDS", pet_df["Breed"].nunique(), "#F8DDEB"),
        ("DATA RECORDS", len(pet_df), "#D9EEF7"),
    ]

    for i, (label, value, color) in enumerate(summary):
        with cols[i]:
            render_html(
                f"""
                <div class="dash-card" style="background:{color};">
                    <div class="label">{label}</div>
                    <div class="value" style="font-size:1.15rem;">{value}</div>
                </div>
                """
            )

    render_section_heading("🐾", "Supported Pet Types")

    pet_types = get_pet_types()
    cols = st.columns(min(3, max(1, len(pet_types))), gap="medium")

    for i, pet_type in enumerate(pet_types):
        with cols[i % len(cols)]:
            breeds = get_breeds(pet_type)
            color = get_pet_color(pet_type)

            render_html(
                f"""
                <div class="pawpal-card" style="background:{color};">
                    <h4>{get_pet_icon(pet_type)} {safe(pet_type)}</h4>
                    <p>{len(breeds)} breed(s)</p>
                </div>
                """
            )

    render_section_heading("🧠", "Intelligence Behind PawPal")

    stages = [
        "Pet Profile",
        "NLP Processing",
        "Pet Data Analysis",
        "Recommendation Engine",
        "Personalized Advice",
    ]

    for i, stage in enumerate(stages):
        render_html(
            f"""
            <div style="
                width:min(520px,100%);
                margin:.35rem auto;
                padding:.55rem 1rem;
                text-align:center;
                border-radius:999px;
                background:linear-gradient(100deg,#EEE7FA,#E9F5FA);
                color:#5B4A52;
                font-family:Poppins,sans-serif;
                font-size:.72rem;
                font-weight:800;
                box-shadow:0 3px 10px rgba(91,74,82,.04);
            ">
                {safe(stage)}
            </div>
            """
        )

        if i < len(stages) - 1:
            render_html(
                '<div style="text-align:center;color:#8A6E63;font-size:.9rem;">↓</div>'
            )


# ============================================================
# ROUTER
# ============================================================

render_pet_hero()
render_navbar()

if st.session_state.page == "Home":
    render_home()
elif st.session_state.page == "My Pet":
    render_my_pet()
elif st.session_state.page == "Care Guide":
    render_care_guide()
elif st.session_state.page == "AI Assistant":
    render_ai_assistant()
elif st.session_state.page == "About":
    render_about()