import os
import requests
import sqlite3
import traceback
from io import BytesIO
from PIL import Image
from celery import Celery
import google.generativeai as genai

# Setup Celery to use Redis as the message broker
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
celery_app = Celery("triage_worker", broker=REDIS_URL, backend=REDIS_URL)

def init_db():
    conn = sqlite3.connect('triage.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            customer_issue TEXT,
            status TEXT,
            resolution_note TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Run initialization when the worker boots
init_db()

# Mocked Company Policy
MOCK_POLICY_DB = """
Policy 101: Scratched screens are eligible for a 50% partial refund.
Policy 102: Shattered screens are eligible for a full replacement.
Policy 103: Water damage is NOT covered under warranty. Reject the claim.
"""

@celery_app.task
def process_triage_ticket(ticket_id: str, customer_issue: str, image_path: str):
    try:
        # 1. API Key Diagnostic Check
        raw_api_key = os.environ.get("GEMINI_API_KEY", "")
        api_key = raw_api_key.strip(' "\'\t\n\r')
        
        # Check if Docker passed the literal variable name instead of the actual key
        if api_key == "${GEMINI_API_KEY}":
            return {"error": "DOCKER ERROR: Docker is not reading your .env file. It passed the literal string '${GEMINI_API_KEY}'."}
            
        if not api_key:
            return {"error": "GEMINI_API_KEY environment variable is entirely missing."}
            
        # Check if the key actually looks like a Google API key
        if not api_key.startswith("AIza"):
            masked_key = api_key[:4] + "..." if len(api_key) > 4 else api_key
            return {"error": f"GOOGLE ERROR: Your key format is invalid. Google keys start with 'AIza'. Docker is seeing: '{masked_key}'"}

        # If it passes all checks, configure Gemini
        genai.configure(api_key=api_key)
        
        # 2. Open the Local Image File
        try:
            img = Image.open(image_path)
        except Exception as e:
            return {"error": f"Failed to open local image file: {str(e)}"}

        # 3. Database Insertion
        conn = sqlite3.connect('triage.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO tickets (ticket_id, customer_issue, status) VALUES (?, ?, ?)", 
            (ticket_id, customer_issue, "OPEN")
        )
        conn.commit()

        # 4. Agent Execution (Vision, Policy, Codex)
        vision_model = genai.GenerativeModel("gemini-3.1-flash-lite-preview", system_instruction="You are a factual visual analysis agent. Describe only the damage you see. Be concise.")
        visual_facts = vision_model.generate_content([f"Customer claims: '{customer_issue}'. What objective damage is visible?", img]).text

        policy_model = genai.GenerativeModel("gemini-3.1-flash-lite-preview", system_instruction="You are a compliance agent. Compare damage to policy and decide: FULL_REFUND, PARTIAL_REFUND, or REJECT.")
        decision = policy_model.generate_content(f"Policy Docs: {MOCK_POLICY_DB}\n\nDamage: {visual_facts}\n\nDecision?").text

        safe_decision = decision.replace("'", "''")
        
        codex_model = genai.GenerativeModel("gemini-3.1-flash-lite-preview", system_instruction="Output ONLY raw, valid SQLite code to update the 'tickets' table. No markdown.")
        sql_code = codex_model.generate_content(f"Update ticket_id '{ticket_id}' to status 'CLOSED', and set resolution_note to: '{safe_decision}'.").text

        # Clean up markdown if the AI hallucinated it
        sql_code = sql_code.replace("```sqlite", "").replace("```sql", "").replace("```", "").strip()

        # 5. Execute SQL
        cursor.execute(sql_code)
        conn.commit()
        conn.close()

        return {
            "ticket_id": ticket_id,
            "visual_analysis": visual_facts,
            "policy_decision": decision,
            "generated_sql": sql_code,
            "db_execution_status": "Success"
        }

    except Exception as e:
        # Catch ANY python error and return it so the UI can display it
        return {
            "error": "A fatal error occurred during the agent workflow.", 
            "details": traceback.format_exc()
        }