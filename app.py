import os
import gradio as gr
from groq import Groq

# Load API key from Hugging Face Secrets
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. "
        "Please add it in Hugging Face Space Settings -> Secrets."
    )

# Initialize Groq API client
client = Groq(api_key=GROQ_API_KEY)

# Select GPT model hosted by Groq
MODEL_NAME = "openai/gpt-oss-120b"


# Validate user inputs and calculate available study hours
def validate_inputs(
    skill,
    current_level,
    duration_value,
    duration_unit,
    daily_hours
):
    if not skill or not skill.strip():
        return None, "Please enter a skill name."

    skill = skill.strip()

    if len(skill) > 100:
        return None, "Skill name must be under 100 characters."

    allowed_levels = [
        "Beginner",
        "Intermediate",
        "Good Knowledge"
    ]

    if current_level not in allowed_levels:
        return None, "Please select a valid skill level."

    if duration_value is None or duration_value < 1:
        return None, "Duration must be at least 1."

    if not float(duration_value).is_integer():
        return None, "Duration must be a whole number."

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

    user_data = {
        "skill": skill,
        "level": current_level,
        "duration_days": duration_days,
        "duration_weeks": max(1, round(duration_days / 7)),
        "daily_hours": daily_hours,
        "total_study_hours": total_study_hours
    }

    return user_data, None


# Define the AI's role and instructions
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
def generate_roadmap(
    skill,
    current_level,
    duration_value,
    duration_unit,
    daily_hours
):
    # Step 1: Validate user inputs
    user_data, error = validate_inputs(
        skill,
        current_level,
        duration_value,
        duration_unit,
        daily_hours
    )

    if error:
        return f"### Input Error\n\n{error}"

    # Step 2: Prepare user information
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

    # Step 3: Send request to AI model
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            max_completion_tokens=4000,
            temperature=0.7
        )

        # Step 4: Extract AI response
        roadmap = response.choices[0].message.content

        if not roadmap:
            return "The AI could not generate a roadmap. Please try again."

        return roadmap

    except Exception as e:
        return f"""
### Roadmap Generation Failed

Error Type: {type(e).__name__}

Error: {str(e)}

Please check your API connection and model name.
"""


# Custom CSS for Midnight Blue & Navy Dark Blue Theme
custom_css = """
/* Main application background - Soft Midnight Blue */
body,
.gradio-container {
    background: linear-gradient(135deg, #0B1120 0%, #111D35 100%) !important;
    color: #FFFFFF !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Main application headings */
.gradio-container h1 {
    color: #FFFFFF !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px !important;
    margin-bottom: 4px !important;
}

.gradio-container h3 {
    color: #93C5FD !important;
    font-weight: 500 !important;
    margin-top: 0 !important;
}

/* Input Cards (Containers) - Soft Midnight Card */
.gradio-container .custom-card {
    background-color: #162238 !important;
    border: 1px solid #263859 !important;
    border-radius: 10px !important;
    padding: 14px !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25) !important;
}

/* Reset outer label wrapper so it doesn't turn the whole box dark blue */
.gradio-container .custom-card label {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    margin: 0 !important;
    display: block !important;
}

/* Target ONLY the label title badge */
.gradio-container .custom-card label > span:first-child,
.gradio-container .custom-card span[data-testid="block-info"] {
    background-color: #0B0B45 !important;
    color: #FFFFFF !important;
    padding: 5px 12px !important;
    border-radius: 6px !important;
    display: inline-block !important;
    width: fit-content !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    border: 1px solid #2E2E8A !important;
    box-shadow: 0 2px 6px rgba(11, 11, 69, 0.5) !important;
    margin-bottom: 10px !important;
}

/* Input fields & Dropdowns inside cards */
.gradio-container .custom-card input,
.gradio-container .custom-card textarea,
.gradio-container .custom-card select,
.gradio-container .custom-card .wrap,
.gradio-container .custom-card [role="combobox"] {
    background-color: #1E2E4A !important;
    color: #FFFFFF !important;
    border: 1px solid #334B75 !important;
    border-radius: 6px !important;
}

/* Input focus glow */
.gradio-container .custom-card input:focus,
.gradio-container .custom-card .wrap:focus-within {
    border-color: #4F46E5 !important;
    box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.25) !important;
}

/* Input placeholder text */
.gradio-container input::placeholder {
    color: #94A3B8 !important;
}

/* Full-width Generate Button - Navy Dark Blue */
button.custom-button,
.custom-button button {
    background: linear-gradient(90deg, #0B0B45 0%, #16166B 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid #3B3B98 !important;
    border-radius: 8px !important;
    padding: 12px 20px !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px !important;
    box-shadow: 0 4px 14px rgba(11, 11, 69, 0.6) !important;
    transition: all 0.25s ease !important;
    margin-top: 6px !important;
}

/* Generate Button Hover Effect */
button.custom-button:hover,
.custom-button button:hover {
    background: linear-gradient(90deg, #141466 0%, #22228F 100%) !important;
    border-color: #6366F1 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 18px rgba(34, 34, 143, 0.65) !important;
}

/* Roadmap Output Box */
.gradio-container .output-box {
    background-color: #131E33 !important;
    border: 1px solid #263859 !important;
    border-radius: 12px !important;
    padding: 20px !important;
    margin-top: 12px !important;
    color: #FFFFFF !important;
}

.gradio-container .markdown,
.gradio-container .markdown p,
.gradio-container .markdown li {
    color: #E2E8F0 !important;
}
"""


# Build Gradio Interface
with gr.Blocks(
    title="AI-Powered Learning Roadmap Generator",
    theme=gr.themes.Base(
        primary_hue="blue",
        secondary_hue="slate",
        neutral_hue="slate"
    ),
    css=custom_css
) as demo:

    # Application Header
    gr.Markdown(
        """
        # AI-Powered Learning Roadmap Generator
        ### Build your personalized learning journey with AI!
        Enter your learning preferences and let AI create a step-by-step roadmap for you.
        """
    )

    # Row 1: Skill Name & Current Knowledge Level (2-Column Grid)
    with gr.Row():
        skill_input = gr.Textbox(
            label="Skill Name",
            placeholder="e.g. Python, Data Analysis, Web Development",
            elem_classes=["custom-card"]
        )

        level_input = gr.Dropdown(
            choices=[
                "Beginner",
                "Intermediate",
                "Good Knowledge"
            ],
            label="Current Knowledge Level",
            value="Beginner",
            elem_classes=["custom-card"]
        )

    # Row 2: Learning Duration & Daily Study Hours (2-Column Grid)
    with gr.Row():
        with gr.Row(elem_classes=["custom-card"]):
            duration_input = gr.Number(
                label="Learning Duration",
                value=1,
                minimum=1,
                precision=0
            )
            duration_unit_input = gr.Dropdown(
                choices=[
                    "Days",
                    "Weeks",
                    "Months"
                ],
                label="Duration Unit",
                value="Months"
            )

        daily_hours_input = gr.Slider(
            minimum=0.25,
            maximum=12,
            value=2,
            step=0.25,
            label="Daily Study Hours",
            elem_classes=["custom-card"]
        )

    # Full-Width Generate Roadmap Button
    generate_button = gr.Button(
        "Generate My Roadmap",
        variant="primary",
        elem_classes=["custom-button"]
    )

    # Roadmap Output Section (Full Width Below Button)
    roadmap_output = gr.Markdown(
        value="""
        ### Your Personalized Learning Roadmap
        Your AI-generated step-by-step roadmap will appear here after you click **Generate My Roadmap**.
        """,
        elem_classes=["output-box"]
    )

    # Connect inputs with the roadmap generation function
    generate_button.click(
        fn=generate_roadmap,
        inputs=[
            skill_input,
            level_input,
            duration_input,
            duration_unit_input,
            daily_hours_input
        ],
        outputs=roadmap_output
    )

    # Application Footer
    gr.Markdown(
        """
        ---
        **Powered by AI** • *Note: Roadmaps are AI-generated estimates. Your progress depends on practice and consistency.*
        """
    )

# Launch the application
if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860))
    )