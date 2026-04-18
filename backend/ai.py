import os
import json
from groq import Groq
import re

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def _extract_analytics(past_memory):
    count = 0
    discounts = []
    final_prices = []
    
    if past_memory and past_memory != "No past memory available.":
        lines = [l for l in past_memory.split("\n") if l.strip()]
        # Context-aware memory is handled in the strategy logic directly or passed in, but count represents memories
        count = len(lines)
        
        # Look for discount %
        discount_matches = re.findall(r'(\d+(?:\.\d+)?)\s*%\s*(?:discount|off)', past_memory, re.IGNORECASE)
        for m in discount_matches:
            discounts.append(float(m))
            
        # Look for final settled price e.g. "Rs. 82000" or "Rs. 82,000"
        price_matches = re.findall(r'final(?: settled)? price:?\s*(?:Rs\.?|₹|\$)?\s*([\d,]+(?:\.\d+)?)', past_memory, re.IGNORECASE)
        for p in price_matches:
            clean_p = p.replace(',', '')
            final_prices.append(float(clean_p))
            
        # Also parse the new format if available: "[Final: 82000]"
        new_price_matches = re.findall(r'\[Final:\s*([\d,]+(?:\.\d+)?)\]', past_memory, re.IGNORECASE)
        for p in new_price_matches:
            clean_p = p.replace(',', '')
            final_prices.append(float(clean_p))
            
        new_discount_matches = re.findall(r'\[Discount:\s*(\d+(?:\.\d+)?)%\]', past_memory, re.IGNORECASE)
        for m in new_discount_matches:
            discounts.append(float(m))
            
    avg_discount = sum(discounts) / len(discounts) if discounts else None
    high_discount_outlier = False
    
    if avg_discount is not None:
        # Sanity Check - Bounds Setting
        if avg_discount > 30:
            avg_discount = 25.0  # Cap aggressively
            high_discount_outlier = True
        elif avg_discount < 2:
            avg_discount = 5.0   # Raise to realistic minimum
    
    if avg_discount is not None:
        if avg_discount > 20:
            score, label = 9, "Highly Flexible"
        elif avg_discount >= 10:
            score, label = 7, "Moderately Negotiable"
        else:
            score, label = 4, "Hard Negotiator"
    else:
        score, label = 5, "Unknown Flexibility"
        
    if count == 0:
        confidence = "40%"
    elif count < 2:
        confidence = "60%"
    elif avg_discount is not None:
        confidence = "85%"
    else:
        confidence = "70%"
        
    last_price = final_prices[-1] if final_prices else None
    
    return {
        "vendor_score": score,
        "vendor_label": label,
        "confidence": confidence,
        "analytics": {
            "avg_discount": f"{round(avg_discount, 1)}%" if avg_discount is not None else "N/A",
            "last_final_price": str(last_price) if last_price is not None else "N/A",
            "negotiation_count": count
        },
        "_avg_discount_raw": avg_discount,
        "_last_price_raw": last_price,
        "_high_discount_outlier": high_discount_outlier
    }

def generate_strategy(current_data, past_memory):
    client = Groq(api_key=GROQ_API_KEY)
    
    # 6. Context-Aware Memory Filtering
    filtered_memory = []
    if past_memory and past_memory != "No past memory available.":
        # Extract context
        context_words = current_data.get('context', '').lower().split()
        memory_entries = [m.strip() for m in past_memory.split("\n") if m.strip()]
        
        # Prioritize entries matching context words
        memory_entries.sort(key=lambda entry: sum(w in entry.lower() for w in context_words), reverse=True)
        
        # Use top 3-5 relevant entries
        filtered_memory = memory_entries[:5]
        
    final_past_memory = "\n".join(filtered_memory) if filtered_memory else "No past memory available."

    analytics_data = _extract_analytics(final_past_memory)
    avg_discount_raw = analytics_data.pop("_avg_discount_raw", None)
    last_price_raw = analytics_data.pop("_last_price_raw", None)
    
    quoted_price = float(current_data.get("quoted_price", 0))
    expected_price = None
    expected_range = "N/A"
    scale_mismatch = False
    
    # 1. ADD SCALE AWARENESS (CRITICAL)
    if last_price_raw and last_price_raw > 0 and quoted_price > 0:
        ratio = quoted_price / last_price_raw
        if ratio < 0.5 or ratio > 2.0:
            scale_mismatch = True
    
    if avg_discount_raw is not None and quoted_price > 0:
        if scale_mismatch:
            # 3. MODIFY COUNTER-OFFER LOGIC (Different Scale)
            # Reduce reliance on avg_discount, use smaller discount range (5-10%)
            # Expected price conservatively mapped around 7.5% baseline
            expected_price = quoted_price * 0.925
            low = quoted_price * 0.90
            high = quoted_price * 0.95
        else:
            # Similar Scale, apply past percentage
            expected_price = quoted_price * (1 - avg_discount_raw / 100)
            low = quoted_price * (1 - (avg_discount_raw + 3) / 100)
            high = quoted_price * (1 - (avg_discount_raw - 3) / 100)
            
        expected_range = f"₹{int(low):,} - ₹{int(high):,}"
    
    prompt_payload = {
        "current_data": current_data,
        "past_memory": final_past_memory,
        "system_analytics": analytics_data,
        "expected_price": expected_price,
        "expected_range": expected_range,
        "scale_mismatch": scale_mismatch,
        "high_discount_outlier": analytics_data.get("_high_discount_outlier", False)
    }
    
    prompt_text = (
        "You are an expert procurement negotiation strategist.\n"
        "Based on current deal and past negotiation history, provide a data-driven strategy.\n"
        "You MUST align strictly with 'system_analytics' as the primary signal.\n"
        "You MUST use 'expected_price' as the anchor for your pricing logic if it is provided.\n"
        "Prioritize final settled prices over quoted prices.\n"
        "If analytics and memory conflict, prioritize analytics.\n"
        "Do NOT ignore analytics.\n\n"
        "You must validate whether past deals are comparable to the current deal.\n"
        "If 'scale_mismatch' is true:\n"
        "- Do NOT directly apply past discount percentages.\n"
        "- Adjust conservatively.\n"
        "- Provide a wider range instead of a single aggressive counter-offer.\n"
        "- Clearly mention that previous deals are from a different pricing tier in your reasoning.\n\n"
        "If 'high_discount_outlier' is true or discount values are unusually high, treat them as outliers and adjust conservatively.\n"
        "- Do NOT apply full unrealistic discounts.\n"
        "- If adjusting a discount due to scale mismatch or it being an outlier, explain clearly why original value was unrealistic.\n\n"
        "You MUST return ONLY valid JSON in the following EXACT structure:\n"
        "{\n"
        '  "price_evaluation": "...",\n'
        '  "counter_offer": "...",\n'
        '  "expected_range": "...",\n'
        '  "scale_mismatch": true,\n'
        '  "strategy": ["point1", "point2"],\n'
        '  "insights": ["point1", "point2"],\n'
        '  "reasoning": "..."\n'
        "}\n\n"
        f"Input Data:\n{json.dumps(prompt_payload, indent=2)}"
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt_text}],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    
    response_content = response.choices[0].message.content
    try:
        data = json.loads(response_content)
        
        # 8. Add Self-Check Validation
        if expected_price is not None:
            c_offer_str = str(data.get("counter_offer", ""))
            c_offer_match = re.search(r'([\d,]+(?:\.\d+)?)', c_offer_str)
            if c_offer_match:
                c_offer_val = float(c_offer_match.group(1).replace(',', ''))
                # If scale_mismatch, LLM might output text/ranges. If absolute dev > 20%, replace. 
                if scale_mismatch:
                    # Looser bounding or bypass forced exact override if LLM specifies a safe range
                    pass
                elif abs(c_offer_val - expected_price) / expected_price > 0.20:
                    data["counter_offer"] = f"₹{int(expected_price):,} (Adjusted to Historical Accuracy)"
            else:
                 if not scale_mismatch:
                     data["counter_offer"] = f"₹{int(expected_price):,}"
        
        data["expected_range"] = expected_range
        data["scale_mismatch"] = scale_mismatch
        data["vendor_score"] = analytics_data["vendor_score"]
        data["vendor_label"] = analytics_data["vendor_label"]
        data["confidence"] = analytics_data["confidence"]
        data["analytics"] = analytics_data["analytics"]
        if "reasoning" not in data:
            data["reasoning"] = "Reasoning not provided by LLM."
        return data
    except json.JSONDecodeError:
        print(f"Error parsing Groq JSON: {response_content}")
        return {
            "price_evaluation": "AI unable to evaluate automatically at this time.",
            "counter_offer": "Review manually.",
            "expected_range": expected_range,
            "strategy": ["Analyze historical context directly"],
            "insights": ["Failed to extract valid logic"],
            "vendor_score": analytics_data["vendor_score"],
            "vendor_label": analytics_data["vendor_label"],
            "confidence": analytics_data["confidence"],
            "analytics": analytics_data["analytics"],
            "reasoning": "Failed to parse reasoning."
        }
