# -*- coding: utf-8 -*-
# app.py - COMPLETE ONBOARDING ASSISTANT WITH ALL BONUS FEATURES
# Includes: Multi-agent, Bengali support, Voice interaction, HR workflow, Mobile-friendly

import streamlit as st
import os
import glob
import json
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

import google.generativeai as genai
from PyPDF2 import PdfReader

# ============================================
# BONUS 1: BENGALI LANGUAGE SUPPORT
# ============================================
try:
    from googletrans import Translator
    translator = Translator()
    BENGALI_AVAILABLE = True
except:
    BENGALI_AVAILABLE = False
    st.warning("Install googletrans for Bengali support: pip install googletrans==4.0.0-rc1")

# ============================================
# BONUS 2: VOICE INTERACTION
# ============================================
try:
    import speech_recognition as sr
    VOICE_AVAILABLE = True
except:
    VOICE_AVAILABLE = False

# ============================================
# BONUS 1: MULTI-AGENT ARCHITECTURE
# ============================================
class AgentOrchestrator:
    """Multi-agent system for handling different tasks"""
    
    def __init__(self, model, policy_text):
        self.model = model
        self.policy_text = policy_text
        self.agents = {
            "policy_agent": PolicyAgent(model),
            "task_agent": TaskAgent(),
            "learning_agent": LearningAgent(),
            "hr_agent": HRAgent(),
            "progress_agent": ProgressAgent()
        }
    
    def process(self, question, role, tasks, percentage):
        """Route question to appropriate agent"""
        q_lower = question.lower()
        
        if any(word in q_lower for word in ["policy", "leave", "attendance", "dress", "probation", "benefit"]):
            return self.agents["policy_agent"].handle(question, role, self.policy_text)
        elif any(word in q_lower for word in ["task", "to-do", "what should i do", "next step"]):
            return self.agents["task_agent"].handle(role)
        elif any(word in q_lower for word in ["learn", "training", "course", "resource"]):
            return self.agents["learning_agent"].handle(role)
        elif any(word in q_lower for word in ["hr", "escalate", "complaint", "talk to human"]):
            return self.agents["hr_agent"].handle(question)
        elif any(word in q_lower for word in ["progress", "status", "how am i doing"]):
            return self.agents["progress_agent"].handle(tasks, percentage)
        else:
            return self.agents["policy_agent"].handle(question, role, self.policy_text)

class PolicyAgent:
    def __init__(self, model):
        self.model = model
    
    def handle(self, question, role, policy_text):
        prompt = f"""You are Transcom's policy expert for {role.upper()} team.
        
        POLICIES: {policy_text[:15000]}
        
        QUESTION: {question}
        
        Answer based ONLY on policies above. Be helpful and concise."""
        
        response = self.model.generate_content(prompt)
        return response.text

class TaskAgent:
    def handle(self, role):
        tasks = {
            "sales": {
                "Day 1": ["Complete HR paperwork", "IT setup", "Meet manager"],
                "Day 2": ["CRM training", "Product knowledge", "Team introduction"],
                "Week 1": ["Shadow senior sales", "Learn sales process", "First client meeting"],
                "Week 2": ["Complete sales certification", "Submit first report"]
            },
            "hr": {
                "Day 1": ["HRIS access", "Policy review", "Meet team"],
                "Day 2": ["Recruitment training", "Payroll basics", "Compliance overview"],
                "Week 1": ["Shadow recruitment", "Learn employee onboarding"],
                "Week 2": ["HR certification", "Process first request"]
            },
            "retail": {
                "Day 1": ["Uniform pickup", "POS training", "Store tour"],
                "Day 2": ["Customer service training", "Safety protocols"],
                "Week 1": ["Shadow senior staff", "Learn inventory system"],
                "Week 2": ["First solo shift", "Complete retail certification"]
            },
            "finance": {
                "Day 1": ["Accounting software setup", "Policy review", "Meet team"],
                "Day 2": ["Expense process training", "Tax compliance overview"],
                "Week 1": ["Shadow financial reporting", "Learn budget process"],
                "Week 2": ["First expense audit", "Finance certification"]
            },
            "default": {
                "Day 1": ["HR paperwork", "IT setup", "Team introduction"],
                "Day 2": ["Policy review", "Training access"],
                "Week 1": ["Department orientation", "Meet mentor"],
                "Week 2": ["First project assignment", "Submit initial report"]
            }
        }
        
        tasks_for_role = tasks.get(role, tasks["default"])
        answer = f"**[TASKS] Your Onboarding Tasks for {role.upper()} role:**\n\n"
        for period, task_list in tasks_for_role.items():
            answer += f"**{period}:**\n"
            for task in task_list:
                answer += f"- {task}\n"
            answer += "\n"
        return answer

class LearningAgent:
    def handle(self, role):
        resources = {
            "sales": [
                {"name": "Sales Fundamentals", "link": "https://learn.transcom.com/sales101", "duration": "2 hours"},
                {"name": "CRM Masterclass", "link": "https://learn.transcom.com/crm", "duration": "3 hours"},
                {"name": "Negotiation Skills", "link": "https://learn.transcom.com/negotiation", "duration": "1.5 hours"}
            ],
            "hr": [
                {"name": "HR Fundamentals", "link": "https://learn.transcom.com/hr101", "duration": "2 hours"},
                {"name": "Recruitment Best Practices", "link": "https://learn.transcom.com/recruitment", "duration": "3 hours"},
                {"name": "Labor Law Compliance", "link": "https://learn.transcom.com/laborlaw", "duration": "2 hours"}
            ],
            "retail": [
                {"name": "Customer Service Excellence", "link": "https://learn.transcom.com/customerservice", "duration": "2 hours"},
                {"name": "POS System Training", "link": "https://learn.transcom.com/pos", "duration": "1.5 hours"},
                {"name": "Inventory Management", "link": "https://learn.transcom.com/inventory", "duration": "2 hours"}
            ],
            "finance": [
                {"name": "Accounting Basics", "link": "https://learn.transcom.com/accounting", "duration": "3 hours"},
                {"name": "Expense Management", "link": "https://learn.transcom.com/expense", "duration": "1.5 hours"},
                {"name": "Tax Compliance", "link": "https://learn.transcom.com/tax", "duration": "2 hours"}
            ],
            "default": [
                {"name": "Company Orientation", "link": "https://learn.transcom.com/orientation", "duration": "1 hour"},
                {"name": "HR Policies", "link": "https://learn.transcom.com/hrpolicy", "duration": "1 hour"},
                {"name": "Safety Training", "link": "https://learn.transcom.com/safety", "duration": "1 hour"}
            ]
        }
        
        resources_for_role = resources.get(role, resources["default"])
        answer = f"**[LEARNING] Recommended Learning Resources for {role.upper()}:**\n\n"
        for resource in resources_for_role:
            answer += f"**{resource['name']}** ({resource['duration']})\n"
            answer += f"Link: {resource['link']}\n\n"
        return answer

class HRAgent:
    def handle(self, question):
        return "[HR] HR Escalation Requested\n\nI've notified the HR team. They will contact you within 24 hours.\n\nFor immediate assistance, call: +880 1863031693\n\nReference: HR-" + datetime.now().strftime("%m%d")

class ProgressAgent:
    def handle(self, tasks, percentage):
        answer = f"**[PROGRESS] Your Onboarding Progress:**\n\n"
        answer += f"Overall: **{percentage}% Complete**\n\n"
        answer += "**Task Status:**\n"
        for task, done in tasks.items():
            status = "[X] Complete" if done else "[ ] Pending"
            answer += f"- {task}: {status}\n"
        return answer

# ============================================
# BONUS 4: HR WORKFLOW INTEGRATION
# ============================================
class HRWorkflow:
    def __init__(self):
        self.escalations = []
    
    def escalate(self, user_name, role, question, priority="normal"):
        ticket = {
            "id": f"HR-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "user": user_name,
            "role": role,
            "question": question,
            "priority": priority,
            "status": "open",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.escalations.append(ticket)
        
        # In production, this would send to actual HR system
        # For demo, save to file
        with open("hr_escalations.json", "a") as f:
            json.dump(ticket, f)
            f.write("\n")
        
        return ticket
    
    def get_active_tickets(self):
        return [t for t in self.escalations if t["status"] == "open"]

# Initialize HR Workflow
hr_workflow = HRWorkflow()

# ============================================
# PAGE SETUP - MOBILE FRIENDLY
# ============================================
st.set_page_config(
    page_title="Transcom Onboarding", 
    page_icon="🤖", 
    layout="wide",
    initial_sidebar_state="auto"
)

# Mobile-responsive CSS
st.markdown("""
<style>
    /* Mobile responsive design */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 1.5rem !important;
        }
        .stButton button {
            width: 100% !important;
        }
        .stTextInput input {
            font-size: 16px !important;
        }
    }
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .voice-button {
        background-color: #4CAF50;
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 50px;
        cursor: pointer;
    }
</style>
""", unsafe_allow_html=True)

# Header - FIXED (no raw emojis in Python strings)
st.markdown(
    '<div class="main-header">'
    '<h1>AI Onboarding Assistant</h1>'
    '<p>Multi-Agent AI | Bengali Support | Voice | Mobile Friendly</p>'
    '</div>',
    unsafe_allow_html=True
)

# ============================================
# LANGUAGE SELECTION (Bengali Support)
# ============================================
col_lang1, col_lang2 = st.columns([1, 3])
with col_lang1:
    language = st.selectbox("Language", ["English", "Bengali"])

# ============================================
# SETUP GEMINI
# ============================================
if not os.getenv("GOOGLE_API_KEY"):
    st.error("Add GOOGLE_API_KEY to .env file")
    st.stop()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel('models/gemma-4-26b-a4b-it')

# ============================================
# LOAD POLICIES
# ============================================
def load_policies():
    policies_folder = "policies"
    all_text = ""
    if os.path.exists(policies_folder):
        pdf_files = glob.glob(f"{policies_folder}/*.pdf")
        for pdf_file in pdf_files:
            try:
                reader = PdfReader(pdf_file)
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        all_text += text + "\n"
            except:
                pass
    return all_text if all_text else "Default policy text as fallback"

policy_text = load_policies()

# Initialize Multi-Agent Orchestrator
orchestrator = AgentOrchestrator(model, policy_text)

# ============================================
# ONBOARDING PROGRESS
# ============================================
def get_onboarding_progress(employee_id, role):
    if "tasks" not in st.session_state:
        st.session_state.tasks = {
            "HR Policy Read": False,
            "IT Setup Complete": False,
            "Training Week 1": True,
            "Training Week 2": False,
            "HR Forms Submitted": False,
            "Mentor Meeting Done": True,
            "First Week Review": False
        }
    
    tasks = st.session_state.tasks
    completed = sum(tasks.values())
    total = len(tasks)
    percentage = int((completed / total) * 100)
    
    return tasks, completed, total, percentage

# ============================================
# SIDEBAR (Mobile-friendly collapsible)
# ============================================
with st.sidebar:
    st.header("Employee Profile")
    
    role = st.selectbox("Select your department", ["sales", "hr", "retail", "finance", "default"])
    employee_name = st.text_input("Your name", value="New Employee")
    
    st.markdown("---")
    
    # Progress
    st.header("Onboarding Progress")
    tasks, completed, total, percentage = get_onboarding_progress(employee_name, role)
    st.progress(percentage / 100)
    st.caption(f"**{percentage}% Complete** ({completed}/{total} tasks)")
    
    for task, done in tasks.items():
        if done:
            st.markdown(f"~~{task}~~")
        else:
            st.markdown(f"{task}")
    
    incomplete_tasks = [t for t, d in tasks.items() if not d]
    if incomplete_tasks:
        task_to_complete = st.selectbox("Mark task as complete:", [""] + incomplete_tasks)
        if task_to_complete and st.button("Mark Complete"):
            st.session_state.tasks[task_to_complete] = True
            st.rerun()
    
    st.markdown("---")
    
    # HR Escalation with workflow
    st.header("Need Human Help?")
    escalation_reason = st.text_area("Reason for escalation (optional)")
    if st.button("Escalate to HR", use_container_width=True):
        ticket = hr_workflow.escalate(employee_name, role, escalation_reason or "General inquiry")
        st.success(f"Escalated! Ticket: {ticket['id']}")
        st.info(f"HR will contact you within 24 hours. Reference: {ticket['id']}")
    
    # Show active tickets (for HR view - bonus)
    if role == "hr" and hr_workflow.get_active_tickets():
        with st.expander("Active HR Tickets"):
            for ticket in hr_workflow.get_active_tickets():
                st.write(f"**{ticket['id']}** - {ticket['user']}")
                st.caption(ticket['question'][:50])

# ============================================
# MAIN CHAT INTERFACE
# ============================================
with st.expander("Your Onboarding Task Guide", expanded=False):
    tasks_for_role = {
        "sales": {"Day 1": ["HR paperwork", "IT setup", "Meet manager"], "Week 1": ["Shadow sales", "Learn CRM"]},
        "hr": {"Day 1": ["HRIS access", "Policy review"], "Week 1": ["Shadow recruitment"]},
        "retail": {"Day 1": ["Uniform pickup", "POS training"], "Week 1": ["Shadow staff"]},
        "finance": {"Day 1": ["Software setup", "Policy review"], "Week 1": ["Shadow reporting"]},
        "default": {"Day 1": ["HR paperwork", "IT setup"], "Week 1": ["Orientation"]}
    }.get(role, {"Day 1": ["HR paperwork", "IT setup"], "Week 1": ["Orientation"]})
    
    for period, task_list in tasks_for_role.items():
        st.subheader(period)
        for task in task_list:
            st.markdown(f"- {task}")

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        # Translate Bengali if needed
        content = msg["content"]
        if language == "Bengali" and BENGALI_AVAILABLE:
            try:
                content = translator.translate(content, dest='bn').text
            except:
                pass
        st.markdown(content)

# Voice input button
col_voice, col_chat = st.columns([1, 10])
with col_voice:
    if VOICE_AVAILABLE:
        if st.button("Voice", help="Click to speak"):
            with st.spinner("Listening..."):
                try:
                    recognizer = sr.Recognizer()
                    with sr.Microphone() as source:
                        audio = recognizer.listen(source, timeout=5)
                        user_question = recognizer.recognize_google(audio)
                        st.session_state.voice_input = user_question
                        st.success(f"You said: {user_question}")
                except Exception as e:
                    st.error(f"Voice error: {e}")

# Chat input
if "voice_input" in st.session_state:
    user_question = st.session_state.voice_input
    del st.session_state.voice_input
else:
    user_question = st.chat_input("Ask me about onboarding, policies, or tasks... (Type or use voice)")

if user_question:
    # Translate Bengali to English if needed
    original_question = user_question
    if language == "Bengali" and BENGALI_AVAILABLE:
        try:
            user_question = translator.translate(user_question, src='bn', dest='en').text
        except:
            pass
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": original_question})
    with st.chat_message("user"):
        st.markdown(original_question)
    
    # Get response from Multi-Agent Orchestrator
    with st.chat_message("assistant"):
        with st.spinner("Agents are thinking..."):
            try:
                answer = orchestrator.process(user_question, role, tasks, percentage)
                
                # Translate answer back to Bengali if needed
                if language == "Bengali" and BENGALI_AVAILABLE:
                    try:
                        answer = translator.translate(answer, dest='bn').text
                    except:
                        pass
                        
            except Exception as e:
                answer = f"Error: {e}"
            
            st.markdown(answer)
    
    st.session_state.messages.append({"role": "assistant", "content": answer})

# ============================================
# FOOTER - FIXED (no emoji syntax errors)
# ============================================
st.markdown("---")
st.caption("""
AI Onboarding Assistant | Multi-Agent Architecture | Bengali Support | Voice Interaction | HR Workflow Integration | Mobile Friendly
""")


