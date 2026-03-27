import pandas as pd
import math
import os

# Try to load the dataset
CSV_PATH = "creditsage_loan_applications.csv"
fallback_path = "Set-A creditsage_loan_applications.csv"

# Global dataframe cache
__df = None

def get_df():
    global __df
    if __df is not None:
        return __df
        
    for path in [CSV_PATH, fallback_path]:
        if os.path.exists(path):
            __df = pd.read_csv(path)
            return __df
            
    # If no file found, return empty Df with expected columns to avoid crashes during early load
    columns = ['applicant_id', 'name', 'age', 'gender', 'city', 'employment_type', 'employer_name', 
               'monthly_income', 'credit_score', 'existing_emi', 'loan_purpose', 'requested_amount', 
               'preferred_tenure_months', 'down_payment', 'collateral', 'years_at_current_job']
    return pd.DataFrame(columns=columns)


def check_eligibility(applicant_id: int) -> dict:
    """Returns whether an applicant meets minimum eligibility criteria based on age, income, and credit score."""
    df = get_df()
    customer = df[df['applicant_id'] == applicant_id]
    
    if customer.empty:
        return {"eligible": False, "reason": "Applicant ID not found.", "failed_criteria": ["id_not_found"]}
        
    customer = customer.iloc[0]
    failed_criteria = []
    
    # Age check (21 - 60)
    if not (21 <= customer['age'] <= 60):
        failed_criteria.append(f"Age {customer['age']} is outside the allowed range of 21-60.")
        
    # Credit Score check
    purpose = customer['loan_purpose'].lower()
    min_score = 650 if 'personal' in purpose else 700
    if customer['credit_score'] < min_score:
        failed_criteria.append(f"Credit score {customer['credit_score']} is below minimum '{min_score}' required for {purpose} loan.")
        
    # Minimum income check
    min_income = 25000 if 'personal' in purpose else 40000
    if customer['monthly_income'] < min_income:
        failed_criteria.append(f"Monthly income {customer['monthly_income']} is below minimum '{min_income}' required for {purpose} loan.")
        
    if failed_criteria:
        return {
            "eligible": False,
            "reason": "Failed minimum eligibility checks.",
            "failed_criteria": failed_criteria
        }
    
    return {
        "eligible": True,
        "reason": "Applicant meets all baseline eligibility requirements.",
        "failed_criteria": []
    }

def get_loan_products(loan_purpose: str, requested_amount: float) -> list:
    """Returns up to 3 matching loan products based on loan purpose and amount."""
    purpose_key = loan_purpose.lower()
    
    # Hardcoded business logic for products
    products_db = {
        'personal': [
            {"product_name": "Quick Cash Personal Loan", "interest_rate": 12.5, "max_tenure_months": 36, "processing_fee_pct": 1.5, "min_amount": 10000, "max_amount": 500000},
            {"product_name": "Premium Personal Advantage", "interest_rate": 11.2, "max_tenure_months": 60, "processing_fee_pct": 1.0, "min_amount": 300000, "max_amount": 2000000},
            {"product_name": "Short-Term Relief Loan", "interest_rate": 14.0, "max_tenure_months": 12, "processing_fee_pct": 2.0, "min_amount": 5000, "max_amount": 100000}
        ],
        'home': [
            {"product_name": "Dream Home Fix Rate", "interest_rate": 8.5, "max_tenure_months": 360, "processing_fee_pct": 0.5, "min_amount": 1500000, "max_amount": 50000000},
            {"product_name": "Smart Builder Home Loan", "interest_rate": 8.75, "max_tenure_months": 240, "processing_fee_pct": 0.25, "min_amount": 1000000, "max_amount": 30000000},
            {"product_name": "Affordable Housing First", "interest_rate": 8.1, "max_tenure_months": 300, "processing_fee_pct": 0.0, "min_amount": 500000, "max_amount": 2000000}
        ],
        'vehicle': [
            {"product_name": "Drive Easy Auto Fast", "interest_rate": 9.5, "max_tenure_months": 84, "processing_fee_pct": 1.0, "min_amount": 100000, "max_amount": 2500000},
            {"product_name": "Premium Car Finance", "interest_rate": 9.0, "max_tenure_months": 60, "processing_fee_pct": 0.75, "min_amount": 800000, "max_amount": 5000000},
            {"product_name": "Pre-Owned Auto Option", "interest_rate": 11.5, "max_tenure_months": 48, "processing_fee_pct": 1.5, "min_amount": 50000, "max_amount": 1000000}
        ],
        'business': [
            {"product_name": "SME Growth Capital", "interest_rate": 11.0, "max_tenure_months": 60, "processing_fee_pct": 1.25, "min_amount": 500000, "max_amount": 10000000},
            {"product_name": "Micro Enterprise Fund", "interest_rate": 12.5, "max_tenure_months": 36, "processing_fee_pct": 1.5, "min_amount": 50000, "max_amount": 1500000},
            {"product_name": "Business Property Secured", "interest_rate": 9.8, "max_tenure_months": 120, "processing_fee_pct": 1.0, "min_amount": 2000000, "max_amount": 50000000}
        ]
    }
    
    # Return matching products for purpose, filtering out products that don't match amount range
    all_cat_products = products_db.get(purpose_key, [])
    valid_products = [p for p in all_cat_products if p['min_amount'] <= requested_amount <= p['max_amount']]
    
    if not valid_products and all_cat_products:
        return [{"message": f"No exact amount match found, showing available standard {purpose_key} products.", "suggestions": all_cat_products[:2]}]
        
    return valid_products[:3]

def calculate_emi(principal: float, annual_rate: float, tenure_months: int) -> dict:
    """Calculates monthly EMI using standard reducing balance formula."""
    if principal <= 0 or annual_rate <= 0 or tenure_months <= 0:
        return {"error": "Invalid input values for EMI calculation."}
        
    # Standard EMI formula: P * r * (1+r)^n / ((1+r)^n - 1)
    monthly_rate = annual_rate / 12 / 100
    emi = (principal * monthly_rate * math.pow(1 + monthly_rate, tenure_months)) / (math.pow(1 + monthly_rate, tenure_months) - 1)
    
    monthly_emi = round(emi, 2)
    total_payable = round(monthly_emi * tenure_months, 2)
    total_interest = round(total_payable - principal, 2)
    
    return {
        "monthly_emi": monthly_emi,
        "total_interest_payable": total_interest,
        "total_amount_payable": total_payable,
        "principal": principal,
        "annual_interest_rate": annual_rate,
        "tenure_months": tenure_months
    }

def assess_risk_profile(applicant_id: int) -> dict:
    """Returns a risk tier based on credit score, DTI, and employment."""
    df = get_df()
    customer = df[df['applicant_id'] == applicant_id]
    
    if customer.empty:
        return {"error": "Applicant ID not found."}
        
    c = customer.iloc[0]
    
    # Calculate DTI (Debt-to-Income)
    dti = c['existing_emi'] / c['monthly_income'] if c['monthly_income'] > 0 else 1.0
    
    risk_points = 0
    reasons = []
    
    # Credit Score logic
    if c['credit_score'] < 680:
        risk_points += 3
        reasons.append("Low credit score (<680)")
    elif c['credit_score'] < 720:
        risk_points += 1
        reasons.append("Medium credit score (680-719)")
        
    # DTI logic
    if dti > 0.4:
        risk_points += 3
        reasons.append("High debt-to-income ratio (>40%)")
    elif dti > 0.3:
        risk_points += 1
        reasons.append("Moderate debt-to-income ratio (30-40%)")
        
    # Employment stability logic
    if c['years_at_current_job'] < 1.0:
        risk_points += 2
        reasons.append("Short employment history (<1 year)")
        
    # Score eval
    if risk_points >= 4:
        tier = "High"
    elif risk_points >= 2:
        tier = "Medium"
    else:
        tier = "Low"
        reasons.append("Healthy financial metrics")
        
    return {
        "risk_tier": tier,
        "risk_score": risk_points,
        "reasons": reasons
    }

def get_applicant_summary(applicant_id: int) -> str:
    """Retrieves all available data for applicant formatted as a string."""
    df = get_df()
    customer = df[df['applicant_id'] == applicant_id]
    
    if customer.empty:
        return f"No applicant found with ID {applicant_id}."
        
    c = customer.iloc[0]
    
    summary = (
        f"Applicant ID: {c['applicant_id']}\n"
        f"Name: {c['name']} (Age: {c['age']}, Gender: {c['gender']})\n"
        f"Location: {c['city']}\n"
        f"Employment: {c['employment_type']} at {c['employer_name']} ({c['years_at_current_job']} years)\n"
        f"Monthly Income: INR {c['monthly_income']}\n"
        f"Credit Score: {c['credit_score']}\n"
        f"Existing Monthly EMI: INR {c['existing_emi']}\n"
        f"Loan Request: INR {c['requested_amount']} for {c['loan_purpose']} (Preferred Tenure: {c['preferred_tenure_months']} months)\n"
        f"Collateral Offered: {c['collateral']}\n"
        f"Down Payment: INR {c['down_payment']}\n"
    )
    return summary
