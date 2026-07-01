import mysql.connector

mydb = None

def databaseConnection():
    global mydb
    try:
        mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1111",
            database="hospital"
        )
        if mydb.is_connected():
            return True
    except mysql.connector.Error as err:
        print(f"❌ Սխալ միացման ժամանակ: {err}")
        return False

def is_connected():
    global mydb
    return mydb is not None and mydb.is_connected()

def get_cursor():
    global mydb
    return mydb.cursor()

def commit():
    global mydb
    mydb.commit()

def rollback():
    global mydb
    mydb.rollback()