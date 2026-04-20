#การผลักและดึงข้อมูลมาจาก database แบบ ai เขียน[ลองแล้วคอมเมนต์เอง]



import os
from fastapi import FastAPI,HTTPException
from cryptography.fernet import Fernet
from pydantic import BaseModel
import pymysql

app = FastAPI()

def get_db_connection():
    return pymysql.connect(
        host='localhost',  # ลองเปลี่ยนจาก 'localhost' เป็น '127.0.0.1'
        port=1146,
        user='root',
        password='3306',
        database='masseger',
        cursorclass=pymysql.cursors.DictCursor
    )


def generate_key():
    key = Fernet.generate_key() #สร้าง key เอาไปเก็บไว้ในตัวแปร .generate เอาไว้กำหนดว่าตัวกุญแจถูกสร้างจากไหน เป็นsyntax library
    with open("secret1.key","wb")as key_file: #เปิดไฟล์ชื่อ secret และเขียนลง ผ่านคำสั่ง wb = write binary
        key_file.write(key)

def load_key():
    return open("secret1.key","rb").read() #อ่าน key

if not os.path.exists("secret1.key"):
    generate_key() #ถ้าไม่มียังไม่เคยมี key ให้สร้าง key ก่อน 

key = load_key()
f = Fernet(key) #สร้างอุปกรณ์ไว้เข้ารหัส/แปลงรหัส

class MessageData(BaseModel):
    message:str

@app.post("/send_message")
async def send_message(data: MessageData):
    encode_massage = data.message.encode() #เรียกตัว body แล้วแปลงข้อมูลที่รับเข้ามาแปลงเป็น binary
    encrypted_message = f.encrypt(encode_massage) #นำ binary ที่ได้มาเข้ารหัสเป็นkey 
    
    return{
        "message":data.message,
        "ciphertext": encrypted_message.decode() #เปลี่ยนจาก binary เป็น string
    }

@app.get("/decrypt_message")
async def decrypt_message(ciphertext:str):
    try:
        decrypted_message = f.decrypt(ciphertext.encode()) #เป็นการแปลงข้อความที่ได้รับเข้ามาเป็น binary แล้วเข้ารหัสผ่าน key
        return {"decrypted": decrypted_message.decode()} #ส่งค่า กลับไปเป็นstring
    except Exception:
        return{"error":"Invalid Key or Ciphertext"}
