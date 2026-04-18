import requests
import json
import time

BASE_URL = "http://localhost:5000"

def run_tests():
    print("=== STARTING QA VALIDATION ===")
    
    print("\n--- TEST CASE 1: FIRST NEGOTIATION (NO MEMORY) ---")
    data_1 = {
        "vendor": "Zoho",
        "quoted_price": 100000,
        "context": "CRM renewal",
        "notes": "Annual subscription"
    }
    res_1 = requests.post(f"{BASE_URL}/new", json=data_1)
    print(f"Status Code: {res_1.status_code}")
    doc_1 = res_1.json()
    print("Output keys:", list(doc_1.keys()))
    
    print("\n--- TEST CASE 3: OUTCOME UPDATE ---")
    update_data = {
        "id": doc_1.get("id"),
        "final_price": 82000,
        "outcome_notes": "Got 18% discount"
    }
    res_3 = requests.post(f"{BASE_URL}/update", json=update_data)
    print(f"Update response: {res_3.status_code}")
    
    print("Waiting 3 seconds for VectorDB index...")
    time.sleep(3)
    
    print("\n--- TEST CASE 2: SECOND NEGOTIATION (MEMORY CHECK) ---")
    data_2 = {
        "vendor": "Zoho",
        "quoted_price": 95000,
        "context": "CRM renewal",
        "notes": "Renewal negotiation again"
    }
    res_2 = requests.post(f"{BASE_URL}/new", json=data_2)
    doc_2 = res_2.json()
    print("Debug Memory Fed To Groq:", doc_2.get("DEBUG_MEMORY", "").encode("cp1252", errors="replace").decode("cp1252"))
    print("Strategy Output from Groq:\n", json.dumps(doc_2, indent=2))
    
    response_text = json.dumps(doc_2).lower()
    memory_used = "82000" in response_text or "18%" in response_text or "82,000" in response_text or "82k" in response_text
    print(f"\nQA CHECK: Was 82000 or 18% discount naturally utilized by LLM? -> {memory_used}")

if __name__ == "__main__":
    run_tests()
