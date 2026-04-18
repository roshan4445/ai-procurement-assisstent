import os
from dotenv import load_dotenv
load_dotenv()

from app import app
from flask import json

# Create a test client
test_client = app.test_client()

print("\n\n###############################")
print("--- INPUT 1: ZOHO -> 100000 ---")
res1 = test_client.post('/new', json={
    "vendor": "Zoho",
    "quoted_price": 100000,
    "context": "CRM renewal test flow",
    "notes": "Testing initial deal"
})
data1 = res1.get_json()
print("ID Generated:", data1.get('id') if data1 else "NO DATA")

print("\n\n###############################")
print("--- INPUT 1 UPDATE: 82000 ---")
if data1 and data1.get('id'):
    res_upd = test_client.post('/update', json={
        "id": data1['id'],
        "final_price": 82000,
        "outcome_notes": "Negotiated heavily and got a massive discount based on past logic."
    })
    print(res_upd.get_json())
else:
    print("NO ID FOUND - CANNOT UPDATE")

print("\n\n###############################")
print("--- INPUT 2: ZOHO -> 95000 ---")
res2 = test_client.post('/new', json={
    "vendor": "Zoho",
    "quoted_price": 95000,
    "context": "CRM renewal test flow",
    "notes": "Testing retrieval of the 82k deal"
})

print("\n\n###############################")
print("=== FINAL AI REASONING OUTPUT ===")
data2 = res2.get_json()
if data2:
    print("PRICE EVALUATION: ", data2.get('price_evaluation'))
    print("REASONING: ", data2.get('reasoning'))
else:
    print("ERROR - NO DATA")
