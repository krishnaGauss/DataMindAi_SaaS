import jwt
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi

from  dotenv import load_dotenv
import os

load_dotenv()

uri = os.getenv("MONGO_URI")
SECRET_KEY = os.getenv("SECRET_KEY")

client = MongoClient(uri, server_api=ServerApi('1'))

try:
    client.admin.command('ping')
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(e)
    
db = client.lemtos

def get_db():
    return db

def add_user(encoded):
    decoded = jwt.decode(encoded, SECRET_KEY, algorithms=["HS256"])
    user = {"email": decoded["email"], "password": decoded["password"]}
    db.users.insert_one(user)
    return user

def find_user(encoded):
    decoded = jwt.decode(encoded, SECRET_KEY, algorithms=["HS256"])
    return db.users.find_one({"email": decoded["email"]})

