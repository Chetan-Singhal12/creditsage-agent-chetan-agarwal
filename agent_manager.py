import os
import json
from enum import Enum
from pydantic import BaseModel, Field
from typing import Literal

from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage

import data_logic

# --- DEFINING TOOLS ---

@tool
def check_eligibility(applicant_id: int) -> dict:
    """Returns whether an applicant meets minimum eligibility criteria based on age, income, and credit score thresholds."""
    return data_logic.check_eligibility(applicant_id)

@tool
def get_loan_products(loan_purpose: str, requested_amount: float) -> list:
    """Returns a list of up to 3 matching loan products with interest rates, max tenure, and processing fees."""
    return data_logic.get_loan_products(loan_purpose, requested_amount)

@tool
def calculate_emi(principal: float, annual_rate: float, tenure_months: int) -> dict:
    """Calculates and returns the monthly EMI using the standard reducing balance formula."""
    return data_logic.calculate_emi(principal, annual_rate, tenure_months)

@tool
def assess_risk_profile(applicant_id: int) -> dict:
    """Returns a risk tier (Low, Medium, High) based on credit score, DTI, and stability."""
    return data_logic.assess_risk_profile(applicant_id)

# --- ROUTER DEFINITION ---

class RouteQuery(BaseModel):
    """Route a user query to the most relevant expert."""
    intent: Literal["ELIGIBILITY", "PRODUCT_MATCH", "EMI_CALC", "GENERAL"] = Field(
        description="Given a user question, classify its intent based on these rules: ELIGIBILITY: asking if they qualify, what criteria they fail, minimum requirements. PRODUCT_MATCH: Which loan to take, available options, best bank/product. EMI_CALC: Monthly payment amounts, what-if scenarios, affordability. GENERAL: About process, documents, general interest rate trends."
    )

class CreditSageAgent:
    def __init__(self):
        # We assume GOOGLE_API_KEY is available in the environment from Streamlit or .env run
        # We use Gemini 1.5 Flash as it is fast and supports tool calling well
        try:
            self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1)
            # Create a specialized router with structured output
            self.structured_router = self.llm.with_structured_output(RouteQuery)
        except Exception as e:
            print("Note: LLM Initialization failed, Ensure GOOGLE_API_KEY is set.", e)
            self.llm = None
            self.structured_router = None

        # Build execution agents for each route
        self.eligibility_tools = [check_eligibility, assess_risk_profile]
        self.product_tools = [get_loan_products, check_eligibility]
        self.emi_tools = [calculate_emi]

    def get_route(self, query: str) -> str:
        """Use the LLM to classify the query intent."""
        if not self.structured_router:
            return "GENERAL"
            
        system_msg = ("You are an intelligent intent router at a fintech company. "
                      "Classify the user query accurately into one of the available intents.")
        
        try:
            result = self.structured_router.invoke([
                SystemMessage(content=system_msg),
                HumanMessage(content=query)
            ])
            return result.intent
        except Exception as e:
            print("Error parsing intent: ", e)
            return "GENERAL"  # fallback

    def _create_agent_executor(self, tools, system_prompt: str):
        llm_with_tools = self.llm.bind_tools(tools)
        
        class SimpleExecutor:
            def extract_text(self, content):
                if isinstance(content, str): return content
                if isinstance(content, list):
                    return "".join([c.get("text", "") if isinstance(c, dict) else str(c) for c in content])
                return str(content)

            def invoke(self, inputs):
                messages = [SystemMessage(content=system_prompt)]
                messages.extend(inputs.get("chat_history", []))
                messages.append(HumanMessage(content=inputs["input"]))
                
                print(f"Executing tools with LLM for intent...")
                response = llm_with_tools.invoke(messages)
                
                if hasattr(response, 'tool_calls') and response.tool_calls:
                    messages.append(response)
                    for tool_call in response.tool_calls:
                        tool_func = next((t for t in tools if t.name == tool_call["name"]), None)
                        if tool_func:
                            try:
                                result = tool_func.invoke(tool_call["args"])
                                messages.append(ToolMessage(content=str(result), tool_call_id=tool_call["id"]))
                            except Exception as e:
                                messages.append(ToolMessage(content=f"Error: {e}", tool_call_id=tool_call["id"]))
                    
                    final_response = llm_with_tools.invoke(messages)
                    return {"output": self.extract_text(final_response.content)}
                    
                return {"output": self.extract_text(response.content)}
                
        return SimpleExecutor()

    def ask(self, query: str, applicant_id: int, chat_history: list = None) -> (str, str):
        """Processes a query end-to-end using the router pattern and the chosen specialized workflow."""
        if self.llm is None:
            return "API Error: Please set GOOGLE_API_KEY in the environment.", "ERROR"
            
        if chat_history is None:
            chat_history = []
            
        # 1. Routing
        intent = self.get_route(query)
        
        # 2. Add Applicant Context
        applicant_context = data_logic.get_applicant_summary(applicant_id)
        context_prompt = f"Applicant Profile Context:\n{applicant_context}\n\n"
        
        # 3. Execution based on Route
        response = ""
        try:
            if intent == "ELIGIBILITY":
                sys_prompt = (context_prompt + 
                    "You are the Eligibility Specialist agent. Use the tools provided to check constraints "
                    f"for applicant_id {applicant_id}. Analyze their risk profile and respond clearly.")
                executor = self._create_agent_executor(self.eligibility_tools, sys_prompt)
                res = executor.invoke({"input": query, "chat_history": chat_history})
                response = res['output']

            elif intent == "PRODUCT_MATCH":
                sys_prompt = (context_prompt + 
                    "You are the Product Matching Specialist agent. Check their eligibility using the tool "
                    f"for applicant_id {applicant_id}. If they are eligible, look up suitable loan products and advise them on the best options.")
                executor = self._create_agent_executor(self.product_tools, sys_prompt)
                res = executor.invoke({"input": query, "chat_history": chat_history})
                response = res['output']

            elif intent == "EMI_CALC":
                sys_prompt = (context_prompt + 
                    "You are the EMI Calculator agent. Use the calculator tool to compute monthly EMIs. "
                    "If the user asks for multi-scenario comparisons (e.g., 3 yrs vs 5 yrs), call the tool multiple times. Display the results in a friendly manner.")
                executor = self._create_agent_executor(self.emi_tools, sys_prompt)
                res = executor.invoke({"input": query, "chat_history": chat_history})
                response = res['output']

            else: # GENERAL
                sys_prompt = (context_prompt + 
                    "You are a General Loan Advisory agent. Answer questions about the process, documents, or general trends. "
                    "Refer to the applicant's profile to personalize your answer, but do not hallucinate specific loan products or eligibility logic.")
                prompt = ChatPromptTemplate.from_messages([
                    ("system", sys_prompt),
                    MessagesPlaceholder("chat_history"),
                    ("human", "{input}")
                ])
                chain = prompt | self.llm | StrOutputParser()
                response = chain.invoke({"input": query, "chat_history": chat_history})
                
        except Exception as e:
            response = f"I encountered an error trying to process that: {e}"
            
        return response, intent
