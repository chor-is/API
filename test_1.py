#การผลักและดึงข้อมูลมาจาก database แบบ ai เขียนยังไม่ลอง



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
        database='m',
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
    connection = get_db_connection()
    try:
        encode_massage = data.message.encode() 
        encrypted_message = f.encrypt(encode_massage) 
        
        # เก็บข้อความที่เข้ารหัสแล้วไว้ในตัวแปร เพื่อความอ่านง่าย
        ciphertext_str = encrypted_message.decode()

        with connection.cursor() as cursor:
            # 1. เติม S ที่ VALUES
            sql = "INSERT INTO messages (content) VALUES (%s)"
            
            # 2. เปลี่ยนมาบันทึก ciphertext_str และ 3. อย่าลืมใส่ลูกน้ำ ( , ) ด้านหลัง!
            cursor.execute(sql, (ciphertext_str)) 
            
            connection.commit()
    
        return{
            "message": data.message,
            "ciphertext": ciphertext_str
        }
    except Exception as e:
        # เปลี่ยนเป็น 500 เพราะ 404 คือ Not Found แต่กรณีนี้คือ Server/DB Error
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        connection.close()

@app.get("/decrypt_message")
async def decrypt_message(ciphertext:str):
    try:
        decrypted_message = f.decrypt(ciphertext.encode()) #เป็นการแปลงข้อความที่ได้รับเข้ามาเป็น binary แล้วเข้ารหัสผ่าน key
        return {"decrypted": decrypted_message.decode()} #ส่งค่า กลับไปเป็นstring
    except Exception:
        return{"error":"Invalid Key or Ciphertext"}
    
@app.get("/get_message/{message_id}")
async def get_message(message_id: int):
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            # 1. ค้นหาข้อมูลจาก Database ตาม ID ที่ระบุ
            sql = "SELECT content FROM messages WHERE id = %s"
            cursor.execute(sql, (message_id,))
            result = cursor.fetchone() # ดึงข้อมูลมา 1 แถว

        # 2. เช็คว่าเจอข้อมูลไหม
        if not result:
            raise HTTPException(status_code=404, detail="ไม่พบข้อความนี้ในระบบ")

        # 3. ดึง Ciphertext ออกมาจากผลลัพธ์ (result เป็น Dictionary เพราะเราใช้ DictCursor)
        ciphertext_from_db = result['content']

        # 4. กระบวนการถอดรหัส (Decrypt)
        #   4.1 แปลง String จาก DB ให้เป็น Bytes ก่อน
        ciphertext_bytes = ciphertext_from_db.encode()
        
        #   4.2 ใช้กุญแจ (f) ถอดรหัส จะได้ข้อความต้นฉบับที่เป็น Bytes
        decrypted_bytes = f.decrypt(ciphertext_bytes)
        
        #   4.3 แปลง Bytes กลับเป็น String เพื่อส่งให้ User
        original_message = decrypted_bytes.decode()

        return {
            "id": message_id,
            "ciphertext_in_db": ciphertext_from_db,
            "decrypted_message": original_message
        }

    except Exception as e:
        # ดักจับ Error เผื่อกุญแจผิด หรือข้อมูลพัง
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาด: {str(e)}")
    finally:
        connection.close()