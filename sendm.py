##เข้ารหัสธรรมดา



import os #เช็คว่ามีไฟล์กุญแจอยู่จริงมั้ย
from fastapi import FastAPI
from cryptography.fernet import Fernet
from pydantic import BaseModel

app = FastAPI()

# --- 1. ส่วนของ Logic จากในคลิป (ปรับแต่งเล็กน้อย) ---

def generate_key():
    """สร้างกุญแจและบันทึกลงไฟล์ (ทำครั้งเดียว)"""
    key = Fernet.generate_key()
    with open("secret.key", "wb") as key_file:
        key_file.write(key)

def load_key():
    """โหลดกุญแจจากไฟล์"""
    return open("secret.key", "rb").read()

# ตรวจสอบว่าถ้ายังไม่มีไฟล์กุญแจ ให้สร้างขึ้นมาใหม่ก่อนเริ่ม
if not os.path.exists("secret.key"):
    generate_key()

# โหลดกุญแจมาเตรียมไว้ใช้งาน
key = load_key()
f = Fernet(key)

# --- 2. ส่วนของ FastAPI API ---

class MessageData(BaseModel):
    message: str

@app.post("/send_message")
async def send_message(data: MessageData):
    # ขั้นตอนการ Encrypt ตามคลิป:
    # 1. encode ข้อความให้เป็น bytes [00:02:35]
    encoded_message = data.message.encode()
    
    # 2. ใช้เครื่องมือ fernet ทำการ encrypt [00:02:59]
    encrypted_message = f.encrypt(encoded_message)
    
    # ส่งกลับไปเป็น string เพื่อให้แสดงผลใน JSON ได้
    return {
        "original_message": data.message,
        "ciphertext": encrypted_message.decode()
    }

# แถม: Endpoint สำหรับถอดรหัส (Decrypt) เพื่อทดสอบ
@app.get("/decrypt_message")
async def decrypt_message(ciphertext: str):
    try:
        # ขั้นตอนการ Decrypt ตามคลิป [00:03:38]
        decrypted_message = f.decrypt(ciphertext.encode())
        return {"decrypted": decrypted_message.decode()}
    except Exception:
        return {"error": "Invalid Key or Ciphertext"}
    
