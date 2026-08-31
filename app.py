import streamlit as st
import pandas as pd
import plotly.express as px
import os

from profiler import LearnerProfile
from recommender import LearningPathRecommender

# Initialize core engines
profile = LearnerProfile()
recommender = LearningPathRecommender()

# Page configuration
st.set_page_config(
    page_title="AI Learn Path - Personalized Recommender",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Render Onboarding if not completed
if not profile.onboarding_completed:
    st.markdown("""
    <div style='text-align: center; padding: 20px;'>
        <h1>🎓 AI-Powered Personalized Learning Path Recommender</h1>
        <p style='font-size: 1.2rem; color: #4B5563;'>
            Build a structured, adaptive roadmap tailored to your experience level, learning style, and goals.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.subheader("Onboarding Profile Builder")
    
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("What is your name?", value=profile.name)
        goal = st.text_area("What is your learning goal or target career role?", 
                            value="",
                            placeholder="e.g. Become a full-stack Web Developer specializing in React and Django, or Learn Machine Learning for Quantitative Finance.")
        
        experience_level = st.selectbox(
            "What is your current experience level in this domain?",
            ["Beginner", "Intermediate", "Advanced"],
            index=0
        )
        
    with col2:
        learning_style = st.selectbox(
            "What is your preferred learning style?",
            ["Hands-on Projects (Learn by building)", "Videos + Practical Projects", "Textbooks & Detailed Articles", "Comprehensive Academic Theory"],
            index=0
        )
        
        time_commitment = st.slider(
            "How many hours can you commit per week?",
            min_value=1,
            max_value=40,
            value=profile.time_commitment,
            step=1
        )
        
        common_skills = [
            "Python", "JavaScript", "HTML/CSS", "React", "Node.js", "SQL & Databases", 
            "Pandas & Numpy", "Machine Learning", "Deep Learning", "Natural Language Processing (NLP)", 
            "Git & Version Control", "Data Structures & Algorithms", "Docker & Kubernetes", "AWS/Cloud Basics"
        ]
        
        target_skills = st.multiselect(
            "Select the primary skills you want to learn/develop:",
            common_skills,
            default=[]
        )
        
    st.markdown("---")
    
    if st.button("Generate My Personalized Learning Path 🚀", type="primary", use_container_width=True):
        if not goal.strip():
            st.error("Please enter your learning goal to customize your roadmap!")
        elif not target_skills:
            st.error("Please select at least one target skill to include in your curriculum.")
        else:
            with st.spinner("Analyzing profile, researching topics, and generating your custom roadmap..."):
                # Update user profile
                profile.update_profile(
                    name=name,
                    goal=goal,
                    experience_level=experience_level,
                    learning_style=learning_style,
                    time_commitment=time_commitment,
                    target_skills=target_skills
                )
                
                # Generate learning path from recommender
                roadmap = recommender.generate_path(profile)
                profile.set_roadmap(roadmap)
                st.success("Learning path generated successfully!")
                st.rerun()

else:
    # Onboarding is completed: render main dashboard
    
    # ------------------ SIDEBAR: PROFILE & STATS ------------------
    st.sidebar.markdown(f"### 👤 Welcome back, {profile.name}!")
    st.sidebar.markdown(f"**Goal**: {profile.goal}")
    st.sidebar.markdown("---")
    
    st.sidebar.markdown("### 📊 Learning Stats")
    progress = profile.get_progress()
    st.sidebar.progress(progress)
    st.sidebar.markdown(f"**Roadmap Progress**: {int(progress * 100)}% Complete")
    
    completed_modules = len(profile.completed_modules)
    total_modules = len(profile.roadmap)
    st.sidebar.metric(label="Modules Completed", value=f"{completed_modules} / {total_modules}")
    
    total_hours = sum(m.get("duration_hours", 0) for m in profile.roadmap)
    completed_hours = sum(m.get("duration_hours", 0) for m in profile.roadmap if m.get("completed", False))
    st.sidebar.metric(label="Hours Invested", value=f"{completed_hours} hrs / {total_hours} hrs")
    
    st.sidebar.markdown("---")
    
    # Render skill visualization
    st.sidebar.markdown("### 📈 Skill Development")
    df_skills = profile.get_skill_data()
    if not df_skills.empty:
        fig = px.bar(
            df_skills,
            x="Level",
            y="Skill",
            color="Type",
            barmode="group",
            color_discrete_map={"Current": "#4F46E5", "Target": "#10B981"},
            orientation="h"
        )
        fig.update_layout(
            xaxis=dict(range=[0, 5.2]), 
            height=250, 
            margin=dict(l=0, r=0, t=10, b=0),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.sidebar.plotly_chart(fig, use_container_width=True)
    else:
        st.sidebar.info("No skills tracked yet. Start learning to build your profile!")
        
    st.sidebar.markdown("---")
    
    # Reset button in expander to prevent accidental resets
    with st.sidebar.expander("⚠️ Danger Zone"):
        if st.button("Reset Learning Profile", type="primary", use_container_width=True):
            profile.reset()
            if "chat_history" in st.session_state:
                del st.session_state.chat_history
            st.success("Profile reset successfully.")
            st.rerun()

    # ------------------ MAIN SCREEN Layout ------------------
    st.markdown(f"# 🎓 Personalized Path Recommender: {profile.name}")
    st.markdown(f"🎯 **Target Goal:** *{profile.goal}*")
    
    # Next Action Call-to-action
    pending_modules = [m for m in profile.roadmap if not m.get("completed", False)]
    if pending_modules:
        next_module = pending_modules[0]
        st.info(f"💡 **Next Recommended Action:** Study **{next_module['title']}** ({next_module['type']}) — *{next_module.get('duration_hours', 5)} hours expected*.")
    else:
        st.success("🎉 **Congratulations!** You've completed your entire learning roadmap! Ask the AI Tutor to generate an advanced follow-up path!")

    # Tabs for main features
    tab1, tab2, tab3 = st.tabs(["🛣️ Learning Roadmap", "💬 AI Study Tutor", "🏆 Milestones & Achievements"])

    # ------------------ TAB 1: ROADMAP ------------------
    with tab1:
        st.subheader("Your Custom Learning Path")
        st.caption("Here is your structured progression. Mark items as complete as you study, and the dashboard will update your stats and skill levels.")
        
        if not profile.roadmap:
            st.warning("No learning path found. Please use the AI tutor to suggest a starting point or reset profile.")
        else:
            for idx, module in enumerate(profile.roadmap):
                mod_id = module.get("id")
                is_completed = module.get("completed", False)
                mod_type = module.get("type", "Course")
                
                # Setup emojis for module types
                type_emoji = {
                    "Course": "📚",
                    "Project": "🛠️",
                    "Book": "📖",
                    "Assessment": "📝"
                }.get(mod_type, "🎓")
                
                # Use st.checkbox with key based on module ID to update completion
                cols = st.columns([0.05, 0.75, 0.20])
                
                with cols[0]:
                    # Create checkbox to toggle completion state
                    chk = st.checkbox("", value=is_completed, key=f"check_{mod_id}_{idx}")
                    if chk != is_completed:
                        if chk:
                            profile.mark_module_complete(mod_id)
                        else:
                            profile.mark_module_incomplete(mod_id)
                        st.success(f"Updated: {module['title']}")
                        st.rerun()
                        
                with cols[1]:
                    # Module Header and Content
                    completed_badge = "✅ COMPLETED" if is_completed else "⏳ PENDING"
                    badge_color = "green" if is_completed else "orange"
                    
                    st.markdown(f"### {type_emoji} {module['title']} <span style='font-size: 0.8rem; padding: 2px 6px; border-radius: 4px; background-color: {badge_color}; color: white;'>{completed_badge}</span>", unsafe_allow_html=True)
                    st.markdown(f"**Provider**: {module.get('provider', 'Online')} | **Duration**: {module.get('duration_hours', 5)} hours | **Skills**: {', '.join(module.get('skills', []))}")
                    st.markdown(module.get("description", ""))
                    
                    # Display custom explanation for why this was recommended
                    with st.expander("💡 Why was this recommended?"):
                        st.write(module.get("explanation", "Recommended based on your career interests and experience level."))
                        if module.get("prerequisites"):
                            st.write(f"⚠️ **Prerequisites:** {', '.join(module.get('prerequisites'))}")
                            
                with cols[2]:
                    # Resource Link
                    url = module.get("url", "")
                    if url:
                        st.link_button("Go to Resource 🌐", url, use_container_width=True)
                    else:
                        st.button("Custom Assignment 🛠️", disabled=True, use_container_width=True)
                
                # Connector arrow between modules
                if idx < len(profile.roadmap) - 1:
                    st.markdown("""
                    <div style='text-align: center; font-size: 1.5rem; color: #9CA3AF; margin: 10px 0;'>
                        ⬇️
                    </div>
                    """, unsafe_allow_html=True)

    # ------------------ TAB 2: AI TUTOR (CHAT) ------------------
    with tab2:
        st.subheader("💬 Ask the AI Tutor")
        st.caption("Ask questions about concepts in your path, get help on projects, or request custom roadmap modifications (e.g. 'Skip the HTML section', 'Add more advanced Python pandas libraries').")
        
        # Initialize chat history in session state
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = [
                {"role": "assistant", "content": f"Hello {profile.name}! I am your learning assistant. You are currently tracking: *{profile.goal}*.\n\nAsk me anything about your current learning path, or let me know if you'd like to adjust it!"}
            ]
            
        # Draw previous messages
        for chat in st.session_state.chat_history:
            with st.chat_message(chat["role"]):
                st.markdown(chat["content"])
                
        # Handle new user input
        if prompt := st.chat_input("Ask a question or request a path update..."):
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
                
            # Append user message
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            
            with st.spinner("Tutor is thinking..."):
                result = recommender.chat_with_tutor(profile, st.session_state.chat_history, prompt)
                
            # Display tutor response
            with st.chat_message("assistant"):
                st.markdown(result["response"])
                
            # Append tutor response
            st.session_state.chat_history.append({"role": "assistant", "content": result["response"]})
            
            # Regenerate path if requested
            if result["update_path"]:
                with st.spinner("Adapting your learning roadmap dynamically based on feedback..."):
                    new_path = recommender.generate_path(profile, result["update_reason"])
                    profile.set_roadmap(new_path)
                    
                    update_msg = f"✨ **Roadmap adapted!** I have modified your path based on your request: *{result['update_reason']}*."
                    st.session_state.chat_history.append({"role": "assistant", "content": update_msg})
                    st.toast("Roadmap adapted!")
                    
            st.rerun()

    # ------------------ TAB 3: MILESTONES & ACHIEVEMENTS ------------------
    with tab3:
        st.subheader("🏆 Achievements & Milestones")
        st.caption("Gain experience points (XP) and unlock badges as you complete courses and projects!")
        
        # Progress Metrics
        completed_count = len(profile.completed_modules)
        total_count = len(profile.roadmap)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="Roadmap Modules Done", value=f"{completed_count} / {total_count}")
        with col2:
            st.metric(label="Estimated Study XP Earned", value=f"{completed_hours * 10} XP")
        with col3:
            badge_count = 0
            # Calculate badge counts
            badges = []
            
            # Badges calculations
            if completed_count > 0:
                badges.append(("🚀 First Steps", "Completed your very first resource!"))
            if profile.skills.get("Python", 0) >= 1.0:
                badges.append(("🐍 Python Padawan", "Learned the basics of Python syntax."))
            if profile.skills.get("Python", 0) >= 4.0:
                badges.append(("🧙‍♂️ Python Grandmaster", "Mastered advanced Python programming."))
            if any(profile.skills.get(s, 0) >= 1.0 for s in ["JavaScript", "HTML", "CSS", "React"]):
                badges.append(("🌐 Web Weaver", "Unlocked the basics of frontend development."))
            if profile.skills.get("React", 0) >= 3.0:
                badges.append(("⚛️ React Ninja", "Developed intermediate React components."))
            if any(profile.skills.get(s, 0) >= 2.0 for s in ["Machine Learning", "Deep Learning"]):
                badges.append(("🧠 Neural Architect", "Completed machine learning modeling milestones."))
            if completed_count == total_count and total_count > 0:
                badges.append(("🎓 Certified Graduate", "Successfully completed your custom learning roadmap!"))
                
            st.metric(label="Unlocked Badges", value=f"{len(badges)}")
            
        st.markdown("---")
        st.markdown("### 🎖️ Earned Badges")
        
        if not badges:
            st.info("No badges unlocked yet. Mark courses as completed in the Roadmap tab to earn badges!")
        else:
            # Render badges in columns
            badge_cols = st.columns(4)
            for i, badge in enumerate(badges):
                col_idx = i % 4
                with badge_cols[col_idx]:
                    st.info(f"**{badge[0]}**\n\n*{badge[1]}*")
                    
        st.markdown("---")
        st.markdown("### 🎯 Roadmap Milestones")
        
        # Chronological achievements
        for idx, module in enumerate(profile.roadmap):
            is_done = module.get("completed", False)
            status_text = "🟢 Completed" if is_done else "⚪ Upcoming"
            st.markdown(f"- **Milestone {idx + 1}:** Complete the {module['type'].lower()} *'{module['title']}'* — **Status: {status_text}**")
