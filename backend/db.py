from pymongo import MongoClient
import os
from datetime import datetime

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
client = MongoClient(MONGO_URI)
db = client['ai_negotiation_copilot']
negotiations_collection = db['negotiations']

def save_negotiation(data):
    data['created_at'] = datetime.utcnow()
    result = negotiations_collection.insert_one(data)
    data['_id'] = str(result.inserted_id)
    return data

def update_negotiation(nid, updates):
    from bson.objectid import ObjectId
    negotiations_collection.update_one({'_id': ObjectId(nid)}, {'$set': updates})
    
    # Retrieve and format back to string ID
    updated_doc = negotiations_collection.find_one({'_id': ObjectId(nid)})
    if updated_doc:
        updated_doc['_id'] = str(updated_doc['_id'])
    return updated_doc
