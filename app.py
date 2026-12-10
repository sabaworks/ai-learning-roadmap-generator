import os
import streamlit as st
from groq import Groq

# Page configuration
st.set_page_config(
    page_title="AI-Powered Learning Roadmap Generator",
    page_icon="🚀",
    layout="wide"
)

# Load API key from Streamlit Secrets or Environment Variables
GROQ_API_KEY = None
if "GROQ_API_KEY" in st.secrets:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
else:
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY not found. Please add it in Streamlit App Settings -> Secrets.")
    st.stop()

# Initialize Groq API client
client = Groq(api_key=GROQ_API_KEY)
MODEL_NAME = "openai/gpt-oss-120b"

# Custom CSS for Midnight Blue & Navy Dark Blue (#0B0B45) Theme
st.markdown(
    """
    <style>
    /* Main App Background - Soft Midnight Blue */
    .stApp {
        background: linear-gradient(135deg, #0B1120 0%, #111D35 100%);
        color: #FFFFFF;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Hide default Streamlit header/footer */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    footer {
        visibility: hidden;
    }

    /* Main Headings */
    h1 {
        color: #FFFFFF !important;
        font-size: 2.2rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.2rem !important;
    }
    .subtitle {
        color: #93C5FD;
        font-size: 1.15rem;
        font-weight: 500;
        margin-bottom: 0.3rem;
    }
    .desc-text {
        color: #CBD5E1;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }

    /* Input Card Containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #162238 !important;
        border: 1px solid #263859 !important;
        border-radius: 10px !important;
        padding: 14px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25) !important;
    }

    /* Navy Dark Blue Badge Labels (#0B0B45) */
    .navy-badge {
        background-color: #0B0B45;
        color: #FFFFFF;
        padding: 5px 12px;
        border-radius: 6px;
        display: inline-block;
        font-size: 0.85rem;
        font-weight: 600;
        border: 1px solid #2E2E8A;
        box-shadow: 0 2px 6px rgba(11, 11, 69, 0.5);
        margin-bottom: 10px;
    }

    /* Input Fields & Selectboxes */
    .stTextInput input,
    .stNumberInput input,
    div[data-baseweb="select"] > div {
        background-color: #1E2E4A !important;
        color: #FFFFFF !important;
        border: 1px solid #334B75 !important;
        border-radius: 6px !important;
    }

    .stTextInput input::placeholder {
        color: #94A3B8 !important;
    }

    /* Dropdown menu list styling */
    ul[role="listbox"] {
        background-color: #1E2E4A !important;
        color: #FFFFFF !important;
    }

    /* Slider text & value */
    .stSlider label, .stSlider div[data-testid="stThumbValue"] {
        color: #FFFFFF !important;
    }

    /* Full-width Navy Dark Blue Generate Button */
    div.stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #0B0B45 0%, #16166B 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #3B3B98 !important;
        border-radius: 8px !important;
        padding: 0.75rem 1.25rem !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.3px !important;
        box-shadow: 0 4px 14px rgba(11, 11, 69, 0.6) !important;
        transition: all 0.25s ease !important;
        margin-top: 0.5rem !important;
    }

    div.stButton > button:hover {
        background: linear-gradient(90deg, #141466 0%, #22228F 100%) !important;
        border-color: #6366F1 !important;
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(34, 34, 143, 0.65) !important;
    }

    /* Output Markdown Box */
    .output-container {
        background-color: #131E33;
        border: 1px solid #263859;
        border-radius: 12px;
        padding: 22px;
        margin-top: 14px;
        color: #E2E8F0;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# Validate user inputs and calculate available study hours
def validate_inputs(skill, current_level, duration_value, duration_unit, daily_hours):
    if not skill or not skill.strip():
        return None, "Please enter a skill name."

    skill = skill.strip()
    if len(skill) > 100:
        return None, "Skill name must be under 100 characters."

    allowed_levels = ["Beginner", "Intermediate", "Good Knowledge"]
    if current_level not in allowed_levels:
        return None, "Please select a valid skill level."

    if duration_value is None or duration_value < 1:
        return None, "Duration must be at least 1."

    duration_value = int(duration_value)

    if duration_unit == "Days":
        duration_days = duration_value
    elif duration_unit == "Weeks":
        duration_days = duration_value * 7
    elif duration_unit == "Months":
        duration_days = duration_value * 30
    else:
        return None, "Please select a valid duration unit."

    if duration_days > 730:
        return None, "Maximum duration is 24 months."

    if daily_hours is None or not 0.25 <= daily_hours <= 12:
        return None, "Study hours must be between 0.25 and 12."

    total_study_hours = duration_days * daily_hours

    return {
        "skill": skill,
        "level": current_level,
        "duration_days": duration_days,
        "duration_weeks": max(1, round(duration_days / 7)),
        "daily_hours": daily_hours,
        "total_study_hours": total_study_hours
    }, None


# AI System Instructions
SYSTEM_PROMPT = """
You are an expert AI Learning Roadmap Generator.

Create realistic, personalized, and practical learning
roadmaps for different skills.

Follow these rules:

1. Start from the user's current skill level.
2. Avoid unnecessary beginner topics for experienced users.
3. Organize learning into logical phases or weeks.
4. Include topics and subtopics for every phase.
5. Estimate study hours for each phase.
6. Include practical exercises and assignments.
7. Include hands-on projects.
8. Recommend relevant official documentation and free resources.
9. Never invent URLs or course names.
10. Include measurable milestones and checkpoints.
11. Include a final project and assessment.
12. Use clear, beginner-friendly English.
13. Avoid unrelated or unnecessary topics.
14. Keep total study hours within the user's available hours.
15. Do not promise mastery or employment within a timeframe.
16. If the duration is too short, explain the limitation.
17. Do not silently extend the requested duration.

The roadmap must be actionable and specific to the requested skill.
"""


# Generate personalized learning roadmap using AI
def generate_roadmap(skill, current_level, duration_value, duration_unit, daily_hours):
    user_data, error = validate_inputs(
        skill, current_level, duration_value, duration_unit, daily_hours
    )

    if error:
        return f"### Input Error\n\n{error}"

    user_prompt = f"""
Create a personalized learning roadmap using these details:

Skill to Learn: {user_data['skill']}
Current Skill Level: {user_data['level']}
Learning Duration: {duration_value} {duration_unit}
Total Duration in Days: {user_data['duration_days']}
Daily Study Hours: {user_data['daily_hours']}
Total Available Study Hours: {user_data['total_study_hours']}

Create a realistic roadmap that fits the available study hours.

Include:
- Learning phases in chronological order
- Topics and subtopics
- Weekly or daily study schedule
- Practical exercises
- Hands-on projects
- Recommended free resources
- Progress checkpoints
- Final project

Use clear headings, bullet points, and tables where useful.
Make the roadmap specific to the requested skill and current level.
"""

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            max_completion_tokens=4000,
            temperature=0.7
        )

        roadmap = response.choices[0].message.content
        if not roadmap:
            return "The AI could not generate a roadmap. Please try again."

        return roadmap

    except Exception as e:
        return f"### Roadmap Generation Failed\n\n**Error Type:** {type(e).__name__}\n\n**Error:** {str(e)}"


# --- UI Layout ---
st.markdown("# AI-Powered Learning Roadmap Generator")
st.markdown('<div class="subtitle">Build your personalized learning journey with AI!</div>', unsafe_allow_html=True)
st.markdown('<div class="desc-text">Enter your learning preferences below and let AI create a step-by-step roadmap for you.</div>', unsafe_allow_html=True)

# Row 1: Skill Name & Current Knowledge Level (2-Column Grid)
col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.markdown('<span class="navy-badge">Skill Name</span>', unsafe_allow_html=True)
        skill_input = st.text_input(
            "Skill Name",
            placeholder="e.g. Python, Data Analysis, Web Development",
            label_visibility="collapsed"
        )

with col2:
    with st.container(border=True):
        st.markdown('<span class="navy-badge">Current Knowledge Level</span>', unsafe_allow_html=True)
        level_input = st.selectbox(
            "Current Knowledge Level",
            options=["Beginner", "Intermediate", "Good Knowledge"],
            index=0,
            label_visibility="collapsed"
        )

# Row 2: Learning Duration & Daily Study Hours (2-Column Grid)
col3, col4 = st.columns(2)

with col3:
    with st.container(border=True):
        sub_col1, sub_col2 = st.columns(2)
        with sub_col1:
            st.markdown('<span class="navy-badge">Learning Duration</span>', unsafe_allow_html=True)
            duration_input = st.number_input(
                "Learning Duration",
                min_value=1,
                value=1,
                step=1,
                label_visibility="collapsed"
            )
        with sub_col2:
            st.markdown('<span class="navy-badge">Duration Unit</span>', unsafe_allow_html=True)
            duration_unit_input = st.selectbox(
                "Duration Unit",
                options=["Days", "Weeks", "Months"],
                index=2,
                label_visibility="collapsed"
            )

with col4:
    with st.container(border=True):
        st.markdown('<span class="navy-badge">Daily Study Hours</span>', unsafe_allow_html=True)
        daily_hours_input = st.slider(
            "Daily Study Hours",
            min_value=0.25,
            max_value=12.0,
            value=2.0,
            step=0.25,
            label_visibility="collapsed"
        )

# Full-Width Generate Roadmap Button
generate_clicked = st.button("Generate My Roadmap")

# Output Area
if "roadmap_result" not in st.session_state:
    st.session_state.roadmap_result = (
        "### Your Personalized Learning Roadmap\n\n"
        "Your AI-generated step-by-step roadmap will appear here after you click **Generate My Roadmap**."
    )

if generate_clicked:
    with st.spinner("Generating your personalized AI roadmap..."):
        st.session_state.roadmap_result = generate_roadmap(
            skill_input,
            level_input,
            duration_input,
            duration_unit_input,
            daily_hours_input
        )

with st.container(border=True):
    st.markdown(st.session_state.roadmap_result)

# Footer
st.markdown("---")
st.markdown("**Powered by AI** • *Note: Roadmaps are AI-generated estimates. Your progress depends on practice and consistency.*")
