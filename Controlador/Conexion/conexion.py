import pymssql

def test_connection():
    try:
        conn = pymssql.connect(
            server="localhost",
            user="sa",
            password="12345678",
            database="SISTEMA"
        )
        print("Conexión exitosa a la base de datos SISTEMA")
        
        cursor = conn.cursor()
        cursor.execute('SELECT @@version')
        row = cursor.fetchone()
        print("Versión del servidor:", row[0])
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print("Error de conexión:", str(e))
        return False

if __name__ == "__main__":
    test_connection()
