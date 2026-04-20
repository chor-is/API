import pymysql

def get_db_connection():
    return pymysql.connect(
        host='localhost',  # ลองเปลี่ยนจาก 'localhost' เป็น '127.0.0.1'
        port=1146,
        user='root',
        password='3306',
        database='job',
        cursorclass=pymysql.cursors.DictCursor
    )
