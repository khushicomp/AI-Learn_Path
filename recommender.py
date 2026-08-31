import os
import json
from openai import OpenAI
from profiler import LearnerProfile

class LearningPathRecommender:
    def __init__(self, courses_db_path="courses_db.json"):
        # Load courses database
        self.courses_db_path = courses_db_path
        self.courses_catalog = []
        if os.path.exists(courses_db_path):
            try:
                with open(courses_db_path, 'r') as f:
                    self.courses_catalog = json.load(f)
            except Exception as e:
                print(f"Error loading courses catalog: {e}")
                
        # Initialize OpenAI Client using the environment key
        api_key = os.environ.get("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key) if api_key else None

    def generate_path(self, profile: LearnerProfile, feedback_instructions: str = None) -> list:
        """
        Generates a structured learning path (list of modules) using OpenAI's GPT model.
        Fuses curated resources from courses_db.json with dynamic recommendations.
        """
        if not self.client:
            # Fallback mock path if OpenAI API is not available
            return self._generate_fallback_path(profile)

        # Build prompt
        profile_info = {
            "name": profile.name,
            "goal": profile.goal,
            "experience_level": profile.experience_level,
            "learning_style": profile.learning_style,
            "time_commitment_hours_per_week": profile.time_commitment,
            "target_skills": profile.target_skills,
            "current_skills": profile.skills
        }

        # Include details about existing completed items to avoid duplicates
        completed_ids = profile.completed_modules

        prompt = f"""
You are an expert Learning Path Architect and Tutor. Your task is to generate a structured, personalized learning path for the following user profile:

{json.dumps(profile_info, indent=2)}

Available Curated Resources (Use these when relevant to ground your recommendations in real courses/projects. You can also generate custom modules if these are not relevant or sufficient):
{json.dumps(self.courses_catalog, indent=2)}

Completed Module IDs (do NOT recommend these again; assume the user has already mastered them):
{json.dumps(completed_ids, indent=2)}
"""

        if feedback_instructions:
            prompt += f"\nUser request / feedback to incorporate into the roadmap:\n{feedback_instructions}\n"

        prompt += """
Generate a learning path of 4 to 8 modules. The roadmap MUST be a chronological sequence of learning materials and projects.
Return the result strictly as a JSON object containing a "roadmap" key. The value of "roadmap" must be an array of objects, where each object has these exact keys:
- "id": a unique string identifier (e.g. "mod-1", or matching the curated course id like "py-01" if you used a curated course).
- "title": string name of the module.
- "provider": string name of the provider (e.g., "Coursera / Stanford", "freeCodeCamp", "Project Idea").
- "type": string, one of ["Course", "Project", "Book", "Assessment"].
- "duration_hours": integer representing the estimated time to complete.
- "skills": list of strings indicating specific skills taught (e.g., ["Python", "Pandas"]).
- "description": string summary of what the course covers or the project requirements.
- "url": string url of the resource (use the curated URL if matching; or a valid educational link like official documentation, free tutorials; or leave empty if a custom project).
- "prerequisites": list of strings (titles or IDs) representing what must be completed first.
- "explanation": a personalized explanation of WHY this specific module was recommended for this user based on their goals, level, and preferences.

Ensure that the roadmap contains:
1. Core learning resources (Courses/Books) matching their experience level and learning style.
2. At least 1-2 hands-on Projects (especially if their style is "Hands-on Projects" or "Videos + Projects").
3. A logical sequence (prerequisites first).
4. Time estimates that make sense.
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a learning path generator that outputs valid JSON containing a structured roadmap."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            result_json = json.loads(response.choices[0].message.content)
            roadmap = result_json.get("roadmap", [])
            return roadmap
        except Exception as e:
            print(f"Error calling OpenAI API for path generation: {e}")
            return self._generate_fallback_path(profile)

    def chat_with_tutor(self, profile: LearnerProfile, chat_history: list, user_message: str) -> dict:
        """
        Chats with the AI tutor. Returns a dictionary containing:
        - "response": The chat response text
        - "update_path": Boolean indicating if we should regenerate the roadmap
        - "update_reason": String detailing what to modify in the roadmap (if update_path is True)
        """
        if not self.client:
            return {
                "response": "Hello! I'm in offline mode right now as the OpenAI client couldn't be initialized. I can help you once connection is established.",
                "update_path": False,
                "update_reason": ""
            }

        # Build message history
        messages = [
            {
                "role": "system", 
                "content": f"""You are 'Antigravity Learn AI', an empathetic, encouraging, and highly intelligent AI learning coordinator and private tutor.
The user is working toward the following learning goal: "{profile.goal}".
Their current profile is:
- Experience level: {profile.experience_level}
- Learning style: {profile.learning_style}
- Time commitment: {profile.time_commitment} hours/week
- Target skills: {profile.target_skills}
- Skills levels: {json.dumps(profile.skills)}
- Current learning roadmap modules: {[m['title'] for m in profile.roadmap]}
- Completed modules: {profile.completed_modules}

Your role is to:
1. Explain why courses were recommended in their roadmap.
2. Answer domain-specific conceptual questions (e.g. "What is React state?").
3. Guide them when they feel stuck on a project.
4. Adapt their roadmap based on feedback. If they ask to add, remove, swap, or re-order courses/projects, or if they state they already know a skill, set `update_path` to true and summarize their request in `update_reason`.

You must respond in JSON format with three fields:
- "response": (string) Your text response to the user. Use Markdown formatting. Keep it engaging and concise.
- "update_path": (boolean) Set to true ONLY if the user's message indicates they want to modify their learning roadmap (e.g., "Add React Native", "skip Python", "make it harder").
- "update_reason": (string) Summary of what changes are requested to the roadmap. If update_path is false, leave this empty.
"""
            }
        ]

        # Add recent conversation history (max 8 messages for context economy)
        for chat in chat_history[-8:]:
            messages.append({"role": chat["role"], "content": chat["content"]})

        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            result = json.loads(response.choices[0].message.content)
            return {
                "response": result.get("response", "I understand!"),
                "update_path": result.get("update_path", False),
                "update_reason": result.get("update_reason", "")
            }
        except Exception as e:
            print(f"Error in chat tutor session: {e}")
            
            # Simple keyword matching fallback for offline / no-credit mode
            user_msg_lower = user_message.lower()
            update_path = False
            update_reason = ""
            
            if any(kw in user_msg_lower for kw in ["add", "remove", "skip", "change", "delete", "insert", "swap", "modify"]):
                update_path = True
                update_reason = f"User feedback: {user_message}"
                response_text = (
                    "⚠️ **Notice: Running in Offline Mode (API Quota Exhausted).**\n\n"
                    "I detected that you want to modify your learning path. I have updated your roadmap using our local course library "
                    "based on your request! Please check the **Learning Roadmap** tab to see the updated path."
                )
            else:
                response_text = (
                    "⚠️ **Notice: Running in Offline Mode (API Quota Exhausted).**\n\n"
                    "I can still help you! I'm currently unable to access my online AI brain due to quota limitations, but I've saved your profile locally. "
                    "To modify your path, you can adjust your preferences in the sidebar. "
                    "If you have questions about Python or Web Dev, I highly recommend checking out the courses and projects "
                    "listed on your roadmap!"
                )
                
            return {
                "response": response_text,
                "update_path": update_path,
                "update_reason": update_reason
            }

    def _generate_fallback_path(self, profile: LearnerProfile) -> list:
        """
        Local heuristic-based path generator in case of network issues or missing keys.
        """
        roadmap = []
        target_skills_lower = [s.lower() for s in profile.target_skills]
        
        # Simple match against curated catalog
        match_count = 1
        for course in self.courses_catalog:
            course_skills_lower = [s.lower() for s in course["skills"]]
            # If there's any skill overlap
            if any(s in target_skills_lower for s in course_skills_lower):
                # Check difficulty matching
                diff_match = (
                    (profile.experience_level == "Beginner" and course["difficulty"] in ["Beginner"]) or
                    (profile.experience_level == "Intermediate" and course["difficulty"] in ["Beginner", "Intermediate"]) or
                    (profile.experience_level == "Advanced")
                )
                if diff_match:
                    module = course.copy()
                    module["completed"] = False
                    module["explanation"] = f"This course teaches {', '.join(course['skills'])} which aligns with your targets. Selected as fallback recommendation."
                    module["prerequisites"] = [] if match_count == 1 else [roadmap[-1]["title"]]
                    roadmap.append(module)
                    match_count += 1
                    if match_count > 4:
                        break
                        
        # If roadmap is empty, add generic items
        if not roadmap:
            roadmap = [
                {
                    "id": "gen-01",
                    "title": f"Introduction to {profile.goal or 'your Goal'}",
                    "provider": "Self-Directed Learning",
                    "type": "Course",
                    "duration_hours": 10,
                    "skills": profile.target_skills or ["General Competency"],
                    "description": "Learn the foundational concepts of your goals using online docs and videos.",
                    "url": "https://www.google.com",
                    "completed": False,
                    "prerequisites": [],
                    "explanation": "Foundational introduction to get you started."
                },
                {
                    "id": "gen-02",
                    "title": "First Practical Milestone Project",
                    "provider": "Project Idea",
                    "type": "Project",
                    "duration_hours": 15,
                    "skills": profile.target_skills or ["General Competency"],
                    "description": "Build a small, self-contained project applying the skills from the first module.",
                    "url": "",
                    "completed": False,
                    "prerequisites": ["Introduction to " + (profile.goal or 'your Goal')],
                    "explanation": "Hands-on practice to solidify basic concepts."
                }
            ]
            
        return roadmap
