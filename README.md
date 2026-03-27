# CreditSage Loan Advisory AI Agent

This project implements a multi-agent AI loan advisory system for CreditSage Financial Technologies. It features intelligent intent routing, external tool calling for business rule evaluation, and a conversational interface using Streamlit and LangChain.

## Agentic Architecture
The system uses a **Router Pattern** driven by LLM intent classification:
1. **Router Layer**: The user's query is analyzed by `gpt-4o-mini` with structured output to classify the intent (`ELIGIBILITY`, `PRODUCT_MATCH`, `EMI_CALC`, `GENERAL`).
2. **Context Injection**: The `get_applicant_summary` method injects the selected applicant's baseline data into the system prompt.
3. **Execution Layer**: Specialized agent executors are dynamically chosen based on the intent. These executors are equipped with specific python tools (`check_eligibility`, `calculate_emi`, etc.) allowing the LLM to process business logic rather than hallucinatory math.
4. **Memory Layer**: The Streamlit interface passes the `[HumanMessage, AIMessage]` array back into the LangChain executor to maintain conversational flow.

## Setup Instructions

### 1. Requirements Setup
Ensure you have Python 3.10+ installed. Install the dependencies using:
```bash
pip install -r requirements.txt
```

### 2. Environment Variables
You need a Google Gemini API key to run the language models. Copy the template and add your key:
```bash
# Provide your key in the .env file
GOOGLE_API_KEY=your_key_here
```
*(See `.env.example` for details)*

### 3. Data Preparation
Make sure the dataset file (`creditsage_loan_applications.csv` or `Set-A creditsage_loan_applications.csv`) is located in the project root directory.

### 4. Running the Application
To launch the Streamlit advisory app, run:
```bash
python start.py
```
*(Alternatively, you can run `streamlit run start.py` directly).*

The system will start locally and open in your default web browser.

## Features
* **Smart UI**: Sidebar integration for applicant selection and snapshot overviews.
* **Agent Multi-Tooling**: Predicts EMIs, evaluates Loan-to-Income / Risk Profiles, and precisely matches eligible applicants to hardcoded product catalogs.
* **Continuous Memory**: Safely stores multi-turn inputs without breaking inference token constraints.
