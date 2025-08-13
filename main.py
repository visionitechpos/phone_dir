# ===================================================================================
#  ملف: main.py
# ===================================================================================
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
import os

# --- إعدادات Supabase ---
SUPABASE_URL = "https://hwicrqlwgiqggrincaww.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imh3aWNycWx3Z2lxZ2dyaW5jYXd3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTUwNDQ2ODUsImV4cCI6MjA3MDYyMDY4NX0.WNjv7X2TaK7FX_unLi28L4kFM6jXFQSYWo-kgqiEfLc"  # <-- ضع مفتاح 'anon' الخاص بمشروعك هنا

# إنشاء عميل Supabase
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    print(f"Error initializing Supabase client: {e}")
    supabase = None

# --- إعداد تطبيق FastAPI ---
app = FastAPI(
    title="Phonebook API",
    description="API لإدارة دليل الهاتف باستخدام FastAPI و Supabase.",
    version="1.0.0"
)

# --- إعداد CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- تعريف نماذج البيانات (Data Models) ---
class ContactBase(BaseModel):
    name: str
    phone: str

class ContactCreate(ContactBase):
    pass

class Contact(ContactBase):
    id: int
    class Config:
        orm_mode = True

# --- تعريف نقاط الـ API (Endpoints) ---

@app.get("/")
def read_root():
    return {"message": "أهلاً بك في واجهة دليل الهاتف البرمجية!"}

@app.get("/api/contacts", response_model=list[Contact])
def get_contacts():
    if not supabase:
        raise HTTPException(status_code=500, detail="Supabase client not initialized")
    try:
        response = supabase.table('contacts').select("*").order('id').execute()
        return response.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/contacts", response_model=Contact, status_code=201)
def create_contact(contact: ContactCreate):
    if not supabase:
        raise HTTPException(status_code=500, detail="Supabase client not initialized")
    try:
        contact_dict = contact.dict()
        response = supabase.table('contacts').insert(contact_dict).execute()
        if len(response.data) == 0:
            raise HTTPException(status_code=400, detail="Failed to create contact")
        return response.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/contacts/{contact_id}", response_model=Contact)
def update_contact(contact_id: int, contact: ContactBase):
    if not supabase:
        raise HTTPException(status_code=500, detail="Supabase client not initialized")
    try:
        contact_dict = contact.dict()
        response = supabase.table('contacts').update(contact_dict).eq('id', contact_id).execute()
        if len(response.data) == 0:
            raise HTTPException(status_code=404, detail="Contact not found")
        return response.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/contacts/{contact_id}", status_code=204)
def delete_contact(contact_id: int):
    if not supabase:
        raise HTTPException(status_code=500, detail="Supabase client not initialized")
    try:
        response = supabase.table('contacts').delete().eq('id', contact_id).execute()
        if len(response.data) == 0:
             raise HTTPException(status_code=404, detail="Contact not found")
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
