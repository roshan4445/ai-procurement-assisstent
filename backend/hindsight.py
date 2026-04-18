import os
from hindsight_client import Hindsight

HINDSIGHT_API_KEY = os.getenv('HINDSIGHT_API_KEY')
HINDSIGHT_URL = os.getenv('HINDSIGHT_URL', 'https://api.hindsight.vectorize.io')

def get_client():
    return Hindsight(
        base_url=HINDSIGHT_URL,
        api_key=HINDSIGHT_API_KEY
    )

def _vendor_bank_id(vendor):
    """
    Generate a vendor-scoped bank ID to prevent cross-vendor memory leakage.
    e.g. 'Zoho' -> 'neg-zoho', 'AWS' -> 'neg-aws'
    """
    slug = vendor.strip().lower().replace(" ", "-")
    return f"neg-{slug}"

def retain_memory(vendor, summary_text):
    """
    Send summary -> Hindsight (retain) into a vendor-scoped bank.
    """
    client = get_client()
    bank = _vendor_bank_id(vendor)
    try:
        client.retain(
            bank_id=bank,
            content=summary_text
        )
        print(f"[HINDSIGHT RETAIN] bank={bank} | {summary_text}")
        return True
    except Exception as e:
        print(f"Error retaining memory: {e}")
        return False

def recall_memory(vendor, query_text):
    """
    Query vendor-scoped bank, retrieve top 5 relevant memories, format as bullet list.
    """
    client = get_client()
    bank = _vendor_bank_id(vendor)
    try:
        results = client.recall(
            bank_id=bank,
            query=query_text
        )
        memories = getattr(results, 'results', [])
        count = len(memories)
        print(f"[HINDSIGHT RECALL] bank={bank} | query='{query_text}' | {count} memories found")

        if memories:
            past_memory = "\n".join([f"- {getattr(m, 'text', str(m))}" for m in memories[:5]])
        else:
            past_memory = "No past memory available."

        return past_memory
    except Exception as e:
        print(f"Error recalling memory: {e}")
        return "No past memory available."
