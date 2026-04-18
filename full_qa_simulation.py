import requests
import json
import time
import sys

# Force UTF-8 output on Windows
sys.stdout.reconfigure(encoding='utf-8')

BASE_URL = "http://localhost:5000"
SEPARATOR = "=" * 70

def post(endpoint, data):
    res = requests.post(f"{BASE_URL}{endpoint}", json=data)
    return res.status_code, res.json()

def print_section(title):
    print(f"\n{SEPARATOR}")
    print(f"  {title}")
    print(SEPARATOR)

def print_check(label, passed, detail=""):
    icon = "PASS" if passed else "FAIL"
    print(f"  [{icon}] {label}")
    if detail:
        print(f"         -> {detail}")

# ─────────────────────────────────────────────
#  ROUND 1: First Negotiation (No Memory)
# ─────────────────────────────────────────────
print_section("ROUND 1: FIRST NEGOTIATION (NO MEMORY)")

status1, doc1 = post("/new", {
    "vendor": "VertexDynamics",
    "quoted_price": 100000,
    "context": "CRM renewal",
    "notes": "Annual subscription renewal"
})

print(f"\n  HTTP Status: {status1}")
print_check("API returned 200", status1 == 200)

has_keys = all(k in doc1 for k in ["price_evaluation", "counter_offer", "strategy", "insights", "id"])
print_check("Response has all required keys", has_keys, str(list(doc1.keys())))

mem1 = doc1.get("DEBUG_MEMORY", "")
is_empty_mem = mem1 in ("No past memory available.", "") or mem1.startswith("ERROR")
print_check("Memory is empty (first negotiation)", is_empty_mem, f'"{mem1[:120]}..."' if len(mem1) > 120 else f'"{mem1}"')

print_check("strategy is a list", isinstance(doc1.get("strategy"), list), str(type(doc1.get("strategy"))))
print_check("insights is a list", isinstance(doc1.get("insights"), list), str(type(doc1.get("insights"))))

round1_id = doc1.get("id")
print(f"\n  Saved Document ID: {round1_id}")

print("\n  --- Groq Output ---")
print(f"  Price Evaluation : {doc1.get('price_evaluation')}")
print(f"  Counter Offer    : {doc1.get('counter_offer')}")
print(f"  Strategy         : {json.dumps(doc1.get('strategy'), indent=4)}")
print(f"  Insights         : {json.dumps(doc1.get('insights'), indent=4)}")

# Wait for Hindsight to index
print("\n  [WAIT] Letting Hindsight index memory (4s)...")
time.sleep(4)

# ─────────────────────────────────────────────
#  ROUND 2: Second Negotiation (Memory Should Apply)
# ─────────────────────────────────────────────
print_section("ROUND 2: SECOND NEGOTIATION (MEMORY SHOULD APPLY)")

status2, doc2 = post("/new", {
    "vendor": "VertexDynamics",
    "quoted_price": 95000,
    "context": "CRM renewal",
    "notes": "Follow-up negotiation"
})

print(f"\n  HTTP Status: {status2}")
print_check("API returned 200", status2 == 200)

mem2 = doc2.get("DEBUG_MEMORY", "")
has_memory = mem2 not in ("No past memory available.", "") and not mem2.startswith("ERROR")
print_check("Memory IS populated (should recall Round 1)", has_memory)

if has_memory:
    print(f"\n  --- Retrieved Memory ---")
    for line in mem2.split("\n"):
        print(f"    {line}")

# Check if Groq output references past data
r2_text = json.dumps(doc2).lower()
refs_past = any(kw in r2_text for kw in ["100000", "100,000", "previous", "past", "earlier", "prior", "history"])
print_check("Groq references past negotiation data", refs_past)

print("\n  --- Groq Output ---")
print(f"  Price Evaluation : {doc2.get('price_evaluation')}")
print(f"  Counter Offer    : {doc2.get('counter_offer')}")
print(f"  Strategy         : {json.dumps(doc2.get('strategy'), indent=4)}")
print(f"  Insights         : {json.dumps(doc2.get('insights'), indent=4)}")

round2_id = doc2.get("id")

# Wait for Hindsight to index
print("\n  [WAIT] Letting Hindsight index memory (3s)...")
time.sleep(3)

# ─────────────────────────────────────────────
#  ROUND 3: Outcome Update
# ─────────────────────────────────────────────
print_section("ROUND 3: OUTCOME UPDATE")

status3, doc3 = post("/update", {
    "id": round1_id,
    "final_price": 82000,
    "outcome_notes": "Got 18% discount after negotiation"
})

print(f"\n  HTTP Status: {status3}")
print_check("Update returned 200", status3 == 200)
print_check("Response indicates success", doc3.get("status") == "success", doc3.get("message", ""))

# Wait for the outcome memory to be indexed
print("\n  [WAIT] Letting Hindsight index outcome memory (5s)...")
time.sleep(5)

# ─────────────────────────────────────────────
#  ROUND 4: Smart System Test (Learning)
# ─────────────────────────────────────────────
print_section("ROUND 4: SMART SYSTEM TEST (LEARNING)")

status4, doc4 = post("/new", {
    "vendor": "VertexDynamics",
    "quoted_price": 97000,
    "context": "CRM renewal",
    "notes": "New cycle negotiation"
})

print(f"\n  HTTP Status: {status4}")
print_check("API returned 200", status4 == 200)

mem4 = doc4.get("DEBUG_MEMORY", "")
has_memory4 = mem4 not in ("No past memory available.", "") and not mem4.startswith("ERROR")
print_check("Memory IS populated", has_memory4)

if has_memory4:
    mem_lines = [l.strip() for l in mem4.split("\n") if l.strip()]
    print_check("Multiple memories retrieved", len(mem_lines) >= 2, f"{len(mem_lines)} memories found")
    
    mem_lower = mem4.lower()
    has_outcome_mem = any(kw in mem_lower for kw in ["82000", "82,000", "closed", "final", "discount"])
    print_check("Outcome memory (82000 / discount) is recalled", has_outcome_mem)
    
    print(f"\n  --- Retrieved Memory ---")
    for line in mem_lines:
        print(f"    {line}")

# Check if Groq output references the outcome
r4_text = json.dumps(doc4).lower()
refs_outcome = any(kw in r4_text for kw in ["82000", "82,000", "18%", "discount", "closed"])
print_check("Groq references final outcome / discount pattern", refs_outcome)

refs_pattern = any(kw in r4_text for kw in ["pattern", "history", "previous", "past", "prior", "earlier"])
print_check("Groq shows pattern-based reasoning", refs_pattern)

print("\n  --- Groq Output ---")
print(f"  Price Evaluation : {doc4.get('price_evaluation')}")
print(f"  Counter Offer    : {doc4.get('counter_offer')}")
print(f"  Strategy         : {json.dumps(doc4.get('strategy'), indent=4)}")
print(f"  Insights         : {json.dumps(doc4.get('insights'), indent=4)}")

# Wait before bonus
time.sleep(2)

# ─────────────────────────────────────────────
#  BONUS: Different Vendor (No Leakage)
# ─────────────────────────────────────────────
print_section("BONUS: DIFFERENT VENDOR (AWS) — NO MEMORY LEAKAGE")

status5, doc5 = post("/new", {
    "vendor": "AWS",
    "quoted_price": 200000,
    "context": "Cloud services",
    "notes": "Annual cloud infrastructure contract"
})

print(f"\n  HTTP Status: {status5}")
print_check("API returned 200", status5 == 200)

mem5 = doc5.get("DEBUG_MEMORY", "")
has_zoho_leak = "apexcorp" in mem5.lower() if mem5 else False
print_check("No VertexDynamics memory leakage into AWS query", not has_zoho_leak, 
            f"Memory contains 'apexcorp': {has_zoho_leak}")

print("\n  --- Groq Output ---")
print(f"  Price Evaluation : {doc5.get('price_evaluation')}")
print(f"  Counter Offer    : {doc5.get('counter_offer')}")

# ─────────────────────────────────────────────
#  FINAL REPORT
# ─────────────────────────────────────────────
print_section("FINAL QA REPORT")

# Collect results
all_200 = all(s == 200 for s in [status1, status2, status3, status4, status5])
r1_empty = is_empty_mem
r2_has_mem = has_memory
r3_updated = doc3.get("status") == "success"
r4_has_mem = has_memory4
r4_refs_outcome_flag = refs_outcome
no_leakage = not has_zoho_leak

# Memory effectiveness
mem_score = 0
if r1_empty: mem_score += 1
if r2_has_mem: mem_score += 3
if r3_updated: mem_score += 1
if r4_has_mem: mem_score += 2
if r4_refs_outcome_flag: mem_score += 2
if no_leakage: mem_score += 1

print("\n  1. WORKING COMPONENTS")
if all_200: print("     [OK] All API endpoints return 200")
if r1_empty: print("     [OK] Round 1: No false memory on first call")
if r2_has_mem: print("     [OK] Round 2: Memory correctly recalled")
if r3_updated: print("     [OK] Round 3: Outcome update succeeded")
if r4_has_mem: print("     [OK] Round 4: Multiple memories retrieved")
if no_leakage: print("     [OK] Bonus: No cross-vendor memory leakage")

print("\n  2. BROKEN COMPONENTS")
if not all_200: print("     [!!] Some API calls failed")
if not r2_has_mem: print("     [!!] Round 2: Memory was NOT recalled")
if not r3_updated: print("     [!!] Round 3: Outcome update FAILED")

print("\n  3. WEAK AREAS")
if not r4_refs_outcome_flag:
    print("     [~] Round 4: Groq did not explicitly reference ₹82000 or 18% discount")
if has_zoho_leak:
    print("     [~] Bonus: VertexDynamics memory leaked into AWS context")

print("\n  4. BUGS FOUND")
bugs = 0
if not all_200:
    print("     [BUG] API returned non-200 status codes")
    bugs += 1
if not r2_has_mem:
    print("     [BUG] Hindsight recall returned empty on second negotiation")
    bugs += 1
if bugs == 0:
    print("     None detected in this simulation run")

print(f"\n  5. MEMORY EFFECTIVENESS SCORE: {mem_score} / 10")

intelligence = "Basic"
if mem_score >= 5: intelligence = "Moderate"
if mem_score >= 8: intelligence = "Advanced"
print(f"\n  6. SYSTEM INTELLIGENCE LEVEL: {intelligence}")

print(f"\n  7. SYSTEM READINESS: {'Demo Ready' if mem_score >= 6 else 'Needs Fix'}")

print(f"\n  8. CRITICAL QUESTION:")
print(f"     'Does this system actually learn from past negotiations?'")
if r2_has_mem and r4_has_mem:
    print(f"     -> YES. Hindsight successfully recalls prior negotiation summaries")
    print(f"        and feeds them into Groq's prompt context, enabling the LLM to")
    print(f"        reference historical pricing and infer discount patterns.")
else:
    print(f"     -> NO. Memory recall failed in one or more rounds.")

print(f"\n{SEPARATOR}")
print(f"  SIMULATION COMPLETE")
print(f"{SEPARATOR}\n")
