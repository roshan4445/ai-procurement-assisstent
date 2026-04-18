from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load env variables
load_dotenv()

from db import save_negotiation, update_negotiation
from hindsight import retain_memory, recall_memory
from ai import generate_strategy

app = Flask(__name__)
CORS(app)

@app.route('/new', methods=['POST'])
def new_negotiation():
    try:
        data = request.json
        vendor = data.get('vendor', '')
        quoted_price = float(data.get('quoted_price', 0))
        context = data.get('context', '')
        notes = data.get('notes', '')

        # 1. Store data in MongoDB
        saved_doc = save_negotiation({
            "vendor": vendor,
            "quoted_price": quoted_price,
            "context": context,
            "notes": notes
        })
        
        # 2. Recall memory BEFORE retain (vendor-scoped)
        query = f"{vendor} {context} negotiation pricing"
        past_memory = recall_memory(vendor, query)
        print(">>> EXTRACTED MEMORY:", past_memory)
        
        # 3. Groq Strategy Generation
        current_data = {
            "vendor": vendor,
            "quoted_price": quoted_price,
            "context": context,
            "notes": notes
        }
        strategy_response = generate_strategy(current_data, past_memory)
        
        # 4. Retain summary AFTER recall + AI (vendor-scoped)
        summary = (
            f"{vendor} {context} negotiation. "
            f"Quoted price: Rs.{quoted_price}. "
            f"Notes: {notes}"
        )
        retain_memory(vendor, summary)
        
        # Attach DB id + debug info to response
        strategy_response['id'] = saved_doc['_id']
        strategy_response['DEBUG_MEMORY'] = past_memory

        return jsonify(strategy_response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/update', methods=['POST'])
def update_outcome():
    try:
        data = request.json
        nid = data.get('id')
        final_price = data.get('final_price')
        outcome_notes = data.get('outcome_notes')
        
        if not nid:
            return jsonify({"status": "error", "message": "Missing ID"}), 400

        # Update MongoDB
        updated_doc = update_negotiation(nid, {
            "final_price": final_price,
            "outcome_notes": outcome_notes
        })
        
        if updated_doc:
            vendor = updated_doc.get('vendor', 'Unknown vendor')
            context = updated_doc.get('context', '')
            original_price = updated_doc.get('quoted_price', 0)

            if not final_price or not original_price:
                return jsonify({"status": "success", "message": "Updated but skipped memory (missing price data)."})

            # Compute discount percentage for richer memory
            discount_pct = round((1 - float(final_price) / float(original_price)) * 100, 1)

            # Skip storing weak entries (no final price or discount). 
            if not final_price or discount_pct <= 0:
                return jsonify({"status": "success", "message": "Updated but skipped memory (weak entry)."})

            # Retain a semantically rich AND structured outcome summary (vendor-scoped)
            summary = (
                f"[Vendor: {vendor}]\n"
                f"[Context: {context}]\n"
                f"[Quoted: {original_price}]\n"
                f"[Final: {final_price}]\n"
                f"[Discount: {discount_pct}%]\n"
                f"Outcome: {outcome_notes}"
            )
            retain_memory(vendor, summary)
            return jsonify({"status": "success", "message": "Updated and retained strictly formatted memory."})
        else:
            return jsonify({"status": "error", "message": "Negotiation not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=False, port=5001)
