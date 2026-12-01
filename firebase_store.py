import os, json
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, firestore
_db=None
def init_firebase():
    global _db
    if _db is not None: return _db
    key_path=os.getenv("FIREBASE_SERVICE_ACCOUNT")
    if not key_path or not os.path.isfile(key_path):
        raise RuntimeError("Set FIREBASE_SERVICE_ACCOUNT to your Firebase service-account JSON file path.")
    cred=credentials.Certificate(key_path)
    firebase_admin.initialize_app(cred)
    _db=firestore.client()
    return _db
def db():
    if _db is None: return init_firebase()
    return _db
def col(name): return db().collection(name)
def get_doc(collection, doc_id):
    snap=col(collection).document(str(doc_id)).get()
    return snap.to_dict() if snap.exists else None
def find(collection, field, value, limit=100):
    return [s.to_dict() for s in col(collection).where(field, "==", value).limit(limit).stream()]
def all_docs(collection, limit=500):
    return [s.to_dict() for s in col(collection).limit(limit).stream()]
def save(collection, doc_id, data): col(collection).document(str(doc_id)).set(data)
def delete(collection, doc_id): col(collection).document(str(doc_id)).delete()
def new_id(collection): return col(collection).document().id
def normalize_data(data):
    for k,v in list(data.items()):
        if isinstance(v,datetime): data[k]=v
    return data
