# AI-Powered Personalized Learning Path Recommender

An intelligent conversational application that recommends structured, personalized learning roadmaps based on a learner's interests, career goals, experience level, and preferred learning style.

This project delivers an interactive onboarding flow, a progress-tracking dashboard with skill progress visualizations, a gamified achievement badge panel, and an AI tutor that answers concepts and adapts roadmaps dynamically.

---

## Key Features

1. **Onboarding Profiler**: Captures target goals, domain experience (Beginner, Intermediate, Advanced), learning styles (Videos, Hands-on Projects, Textbooks), weekly hours, and target skills.
2. **Dynamic Learning Path Generator**: Fuses a catalog of curated standard courses, reference books, and project milestones with OpenAI's `gpt-4o-mini` API to synthesize chronological, step-by-step roadmaps with custom rationales and prerequisites.
3. **Robust Local Fallback Engine**: If the OpenAI API key lacks credits or experiences network issues, the application seamlessly switches to a local tag-matching algorithm to generate tailored roadmaps without crashing.
4. **Interactive Dashboard**:
   - **Roadmap Tab**: Check off completed courses and projects.
   - **AI Study Tutor Tab**: Real-time chat with a study assistant to explain code concepts or request path updates (e.g. "Add a Python pandas project").
   - **Milestones & Achievements Tab**: Earn XP and unlock gamified badges (e.g., "Python Padawan", "Web Weaver") based on skill development.
   - **Sidebar Analytics**: Interactive Plotly grouped bar charts visualizing Target vs. Current skill levels alongside progress metrics.

---

## File Structure

- [`app.py`](app.py): The main entry point of the Streamlit application. Controls dashboard layout, state management, tabs, and interactive widgets.
- [`profiler.py`](profiler.py): Core learner profile logic. Handles XP, badge calculations, skill upgrades, and saves progress locally to `user_profile.json`.
- [`recommender.py`](recommender.py): Recommender coordinator. Matches course items, queries OpenAI, and houses local offline fallbacks.
- [`courses_db.json`](courses_db.json): Pre-seeded catalog of 17 courses and project ideas in Web Development, Python, Data Science, and Machine Learning.
- [`requirements.txt`](requirements.txt): Lists Python dependencies (`streamlit`, `openai`, `plotly`, `pandas`).

---

## Setup Instructions

### Prerequisites
- **Python 3.10+** (Python 3.13 is fully supported)
- An internet connection (for OpenAI API integration)

### Installation

1. Clone or navigate to the project directory:
   ```bash
   cd c:\Users\khush\OneDrive\Desktop\hcl
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD)**:
     ```cmd
     .\venv\Scripts\activate.bat
     ```
   - **Unix/macOS**:
     ```bash
     source venv/bin/activate
     ```

4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the App

1. Ensure your environment contains your OpenAI API Key:
   ```bash
   # Windows (PowerShell)
   $env:OPENAI_API_KEY="your-api-key-here"
   ```
   *(Note: If the key is missing or lacks credits, the recommender automatically runs in offline/local fallback mode).*

2. Launch the Streamlit server:
   ```bash
   streamlit run app.py --browser.gatherUsageStats=false
   ```

3. Open your browser and navigate to:
   👉 [**http://localhost:8501**](http://localhost:8501)
