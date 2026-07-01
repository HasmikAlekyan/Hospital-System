import databaseConnection
import mysql.connector


def inputInfo(fname, lname, bday, gen, phone, username, password, photo_path=None):
    if not databaseConnection.is_connected():
        print("Բազայի հետ կապ չկա")
        return None

    try:
        cursor = databaseConnection.get_cursor()

        check_sql = "SELECT user_id FROM users WHERE username = %s"
        cursor.execute(check_sql, (username,))
        if cursor.fetchone():
            print(f"❌ '{username}' մուտքանունն արդեն գոյություն ունի")
            cursor.close()
            return None

        if photo_path:
            sql_patient = """
                INSERT INTO patients (first_name, last_name, birth_date, gender, phone, photo) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql_patient, (fname, lname, bday, gen, phone, photo_path))
        else:
            sql_patient = """
                INSERT INTO patients (first_name, last_name, birth_date, gender, phone) 
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql_patient, (fname, lname, bday, gen, phone))

        patient_id = cursor.lastrowid

        sql_user = """
            INSERT INTO users (username, password, person_id, role) 
            VALUES (%s, %s, %s, 'patient')
        """
        cursor.execute(sql_user, (username, password, patient_id))

        databaseConnection.commit()

        print("\n✅ ՀԻՎԱՆԴԸ ԳՐԱՆՑՎԵՑ")
        print(f"👤 {fname} {lname}")
        print(f"🔑 {username}")

        cursor.close()
        return patient_id

    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        databaseConnection.rollback()
        return None