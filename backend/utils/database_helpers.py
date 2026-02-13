from datetime import datetime
from bson import ObjectId


def serialize_datetime(obj):
    """Convert datetime objects to ISO format strings"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, ObjectId):
        return str(obj)
    return obj

def serialize_document(doc):
    """Serialize MongoDB document for JSON response"""
    if doc is None:
        return None
    
    serialized = {}
    for key, value in doc.items():
        if key == '_id':
            serialized['_id'] = str(value)
        elif isinstance(value, datetime):
            serialized[key] = value.isoformat()
        elif isinstance(value, ObjectId):
            serialized[key] = str(value)
        elif isinstance(value, dict):
            serialized[key] = serialize_document(value)
        elif isinstance(value, list):
            serialized[key] = [serialize_document(item) if isinstance(item, dict) else serialize_datetime(item) for item in value]
        else:
            serialized[key] = value
    
    return serialized