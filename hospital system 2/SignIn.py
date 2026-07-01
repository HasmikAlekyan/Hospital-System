import databaseConnection
import mysql.connector

def sign_in(username, password):
    if not databaseConnection.is_connected():
        print("❌ Բազայի հետ կապ չկա")
        return None

    try:
        cursor = databaseConnection.get_cursor()

        sql = """
            SELECT user_id, username, password, person_id, role 
            FROM users 
            WHERE username = %s AND password = %s
        """
        cursor.execute(sql, (username, password))
        user = cursor.fetchone()

        if user:
            user_id, db_username, db_password, person_id, role = user

            if role == 'patient':
                sql_patient = """
                    SELECT patient_id, first_name, last_name, birth_date, gender, phone, photo 
                    FROM patients 
                    WHERE patient_id = %s
                """
                cursor.execute(sql_patient, (person_id,))
                person_data = cursor.fetchone()

                if person_data:
                    cursor.close()
                    return {
                        'user_id': user_id,
                        'person_id': person_id,
                        'role': role,
                        'first_name': person_data[1],
                        'last_name': person_data[2],
                        'birth_date': person_data[3],
                        'gender': person_data[4],
                        'phone': person_data[5],
                        'photo': person_data[6] if len(person_data) > 6 and person_data[6] else None,
                        'username': db_username
                    }

            elif role == 'doctor':
                sql_doctor = """
                    SELECT doctor_id, first_name, last_name, specialization, hospital_id, photo 
                    FROM doctors 
                    WHERE doctor_id = %s
                """
                cursor.execute(sql_doctor, (person_id,))
                person_data = cursor.fetchone()

                if person_data:
                    hospital_name = "Նշված չէ"
                    if person_data[4]:
                        sql_hospital = "SELECT name FROM hospitals WHERE hospital_id = %s"
                        cursor.execute(sql_hospital, (person_data[4],))
                        hospital = cursor.fetchone()
                        if hospital:
                            hospital_name = hospital[0]

                    cursor.close()
                    return {
                        'user_id': user_id,
                        'person_id': person_id,
                        'role': role,
                        'first_name': person_data[1],
                        'last_name': person_data[2],
                        'specialization': person_data[3],
                        'hospital_id': person_data[4],
                        'hospital_name': hospital_name,
                        'photo': person_data[5] if len(person_data) > 5 and person_data[5] else None,
                        'username': db_username
                    }
        else:
            cursor.close()
            return None

    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        return None