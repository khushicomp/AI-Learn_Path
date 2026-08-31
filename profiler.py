import json
import os
import pandas as pd

class LearnerProfile:
    def __init__(self, filepath="user_profile.json"):
        self.filepath = filepath
        self.name = "Learner"
        self.goal = ""
        self.experience_level = "Beginner"
        self.learning_style = "Hands-on Projects"
        self.time_commitment = 5 # hours/week
        self.skills = {} # skill_name: current_level (0.0 to 5.0)
        self.target_skills = [] # list of skill_name
        self.completed_modules = [] # list of module IDs
        self.roadmap = [] # list of module dicts
        self.onboarding_completed = False
        
        # Load profile if it exists
        self.load()

    def load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    data = json.load(f)
                    self.name = data.get("name", "Learner")
                    self.goal = data.get("goal", "")
                    self.experience_level = data.get("experience_level", "Beginner")
                    self.learning_style = data.get("learning_style", "Hands-on Projects")
                    self.time_commitment = data.get("time_commitment", 5)
                    self.skills = data.get("skills", {})
                    self.target_skills = data.get("target_skills", [])
                    self.completed_modules = data.get("completed_modules", [])
                    self.roadmap = data.get("roadmap", [])
                    self.onboarding_completed = data.get("onboarding_completed", False)
            except Exception as e:
                print(f"Error loading profile: {e}")

    def save(self):
        data = {
            "name": self.name,
            "goal": self.goal,
            "experience_level": self.experience_level,
            "learning_style": self.learning_style,
            "time_commitment": self.time_commitment,
            "skills": self.skills,
            "target_skills": self.target_skills,
            "completed_modules": self.completed_modules,
            "roadmap": self.roadmap,
            "onboarding_completed": self.onboarding_completed
        }
        try:
            with open(self.filepath, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving profile: {e}")

    def update_profile(self, name, goal, experience_level, learning_style, time_commitment, target_skills):
        self.name = name
        self.goal = goal
        self.experience_level = experience_level
        self.learning_style = learning_style
        self.time_commitment = time_commitment
        self.target_skills = target_skills
        self.onboarding_completed = True
        
        # Initialize default skill levels for target skills if they don't exist
        # We start at 1.0 if intermediate, 2.5 if advanced, else 0.0
        default_start_val = 0.0
        if experience_level == "Intermediate":
            default_start_val = 1.5
        elif experience_level == "Advanced":
            default_start_val = 3.0
            
        for skill in target_skills:
            if skill not in self.skills:
                self.skills[skill] = default_start_val
                
        # Also clean up skills that are no longer target skills and are at 0
        for skill in list(self.skills.keys()):
            if skill not in target_skills and self.skills[skill] == 0.0:
                del self.skills[skill]
                
        self.save()

    def set_roadmap(self, roadmap):
        self.roadmap = roadmap
        # Ensure completed status is synced
        for module in self.roadmap:
            if module["id"] in self.completed_modules:
                module["completed"] = True
            else:
                module["completed"] = False
        self.save()

    def mark_module_complete(self, module_id):
        if module_id not in self.completed_modules:
            self.completed_modules.append(module_id)
            
            # Find the module and update status
            for module in self.roadmap:
                if module["id"] == module_id:
                    module["completed"] = True
                    
                    # Award skill points
                    skills_taught = module.get("skills", [])
                    for skill in skills_taught:
                        if skill not in self.skills:
                            self.skills[skill] = 0.0
                        # Increase skill level by 1.0 (capped at 5.0)
                        self.skills[skill] = min(5.0, self.skills[skill] + 1.0)
            self.save()

    def mark_module_incomplete(self, module_id):
        if module_id in self.completed_modules:
            self.completed_modules.remove(module_id)
            
            # Find the module and update status
            for module in self.roadmap:
                if module["id"] == module_id:
                    module["completed"] = False
                    
                    # Deduct skill points (don't go below 0.0)
                    skills_taught = module.get("skills", [])
                    for skill in skills_taught:
                        if skill in self.skills:
                            self.skills[skill] = max(0.0, self.skills[skill] - 1.0)
            self.save()

    def get_progress(self):
        if not self.roadmap:
            return 0.0
        completed_count = len([m for m in self.roadmap if m.get("completed", False)])
        return completed_count / len(self.roadmap)

    def get_skill_data(self):
        """
        Returns a DataFrame for Plotly visualizer, showing:
        - Skill Name
        - Level (Current)
        - Level Type ('Current' or 'Target')
        """
        records = []
        # Target skill levels: let's assume target level is 5.0 for all target skills
        # And for others it is their current level.
        for skill in self.target_skills:
            current_val = self.skills.get(skill, 0.0)
            records.append({"Skill": skill, "Level": current_val, "Type": "Current"})
            records.append({"Skill": skill, "Level": 5.0, "Type": "Target"})
            
        # Add non-target skills that have progress
        for skill, val in self.skills.items():
            if skill not in self.target_skills:
                records.append({"Skill": skill, "Level": val, "Type": "Current"})
                records.append({"Skill": skill, "Level": max(val, 3.0), "Type": "Target"})
                
        if not records:
            # Fallback if no skills are defined
            return pd.DataFrame(columns=["Skill", "Level", "Type"])
            
        return pd.DataFrame(records)

    def reset(self):
        self.name = "Learner"
        self.goal = ""
        self.experience_level = "Beginner"
        self.learning_style = "Hands-on Projects"
        self.time_commitment = 5
        self.skills = {}
        self.target_skills = []
        self.completed_modules = []
        self.roadmap = []
        self.onboarding_completed = False
        if os.path.exists(self.filepath):
            try:
                os.remove(self.filepath)
            except Exception as e:
                print(f"Error deleting file: {e}")
        self.save()
