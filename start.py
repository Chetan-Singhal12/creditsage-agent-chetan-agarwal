import streamlit as st
import os
from dotenv import load_dotenv

# Load environment variables (API Key)
load_dotenv()

# We need to import our logic and agent modules
import data_logic
from agent_manager import CreditSageAgent
from langchain_core.messages import HumanMessage, AIMessage

st.set_page_config(page_title="CreditSage Loan Advisory AI", page_icon="🤖", layout="wide")

# Initialize agent in session state
if "agent" not in st.session_state:
    st.session_state.agent = CreditSageAgent()

if "messages" not in st.session_state:
    st.session_state.messages = []

# --- SIDEBAR ---
with st.sidebar:
    st.title("Admin / Evaluator Panel")
    
    # Check if API Key is set
    if not os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY") == "your_gemini_api_key_here":
        st.error("⚠️ GOOGLE_API_KEY is missing. Please set it in .env or your environment.")
        
    df = data_logic.get_df()
    
    if not df.empty:
        # Create a dictionary for nice display
        applicant_options = {row['applicant_id']: f"{row['applicant_id']} - {row['name']}" for idx, row in df.iterrows()}
        selected_id = st.selectbox(
            "Select Applicant ID:",
            options=list(applicant_options.keys()),
            format_func=lambda x: applicant_options[x]
        )
    else:
        st.warning("No applicants found in CSV.")
        selected_id = st.number_input("Enter Applicant ID directly:", min_value=1, value=1)
        
    # React to Applicant ID change: we might optionally want to clear history, but for now we let user do it explicitly
    st.session_state.current_applicant_id = selected_id
    
    st.markdown("---")
    if st.button("Clear Conversation", type="primary"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    # Applicant Snapshot Expander
    with st.expander("Applicant Snapshot (Details)", expanded=False):
        summary = data_logic.get_applicant_summary(selected_id)
        if summary.startswith("No applicant"):
            st.write("Data limited for this applicant.")
        else:
            # Format custom to look nice 
            lines = summary.split('\n')
            for line in lines:
                if line.strip():
                    st.write(f"- {line}")

# --- MAIN APP LAYOUT ---
st.title("CreditSage Loan Advisory AI 🤖")
st.markdown("Welcome! I am the CreditSage virtual advisor. I can help evaluate eligibility, match products, calculate EMIs, and answer questions about our loan processes.")

# Display chat history
for msg in st.session_state.messages:
    # We display Human and AI messages properly
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.write(msg.content)

# Chat Input
if prompt := st.chat_input("Ask a question regarding eligibility, EMI, or loan products..."):
    # Render user prompt
    with st.chat_message("user"):
        st.write(prompt)
    
    # Store user message
    st.session_state.messages.append(HumanMessage(content=prompt))
    
    # Render AI thinking / response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            app_id = st.session_state.current_applicant_id
            
            # Pass only the last 10 messages for context so we don't blow up token limits
            chat_history = st.session_state.messages[-10:] if len(st.session_state.messages) > 10 else st.session_state.messages
            
            # Agent Call
            response, intent = st.session_state.agent.ask(
                query=prompt, 
                applicant_id=app_id, 
                chat_history=chat_history[:-1] # Exclude the current message since it's passed as input
            )
            
            st.markdown(f"**[{intent}]** {response}")
            
    # Store AI message
    st.session_state.messages.append(AIMessage(content=response))
