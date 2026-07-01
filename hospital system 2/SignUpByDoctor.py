import databaseConnection
import mysql.connector
from datetime import datetime, timedelta

def register_doctor(first_name, last_name, specialization, hospital_id, username, password, photo_path=None):
    if not databaseConnection.is_connected():
        return None

    try:
        cursor = databaseConnection.get_cursor()

        sql_check_user = "SELECT user_id FROM users WHERE username = %s"
        cursor.execute(sql_check_user, (username,))
        if cursor.fetchone():
            cursor.close()
            return None

        if photo_path:
            sql_doctor = """
                INSERT INTO doctors (first_name, last_name, specialization, hospital_id, photo) 
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql_doctor, (first_name, last_name, specialization, hospital_id, photo_path))
        else:
            sql_doctor = """
                INSERT INTO doctors (first_name, last_name, specialization, hospital_id) 
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql_doctor, (first_name, last_name, specialization, hospital_id))

        doctor_id = cursor.lastrowid

        sql_user = """
            INSERT INTO users (username, password, person_id, role) 
            VALUES (%s, %s, %s, 'doctor')
        """
        cursor.execute(sql_user, (username, password, doctor_id))

        databaseConnection.commit()
        cursor.close()
        return doctor_id

    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return None

def get_all_hospitals():
    if not databaseConnection.is_connected():
        return []

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("SELECT hospital_id, name FROM hospitals ORDER BY name")
        hospitals = cursor.fetchall()
        cursor.close()
        return hospitals
    except mysql.connector.Error as err:
        return []

def get_all_specializations():
    if not databaseConnection.is_connected():
        return []

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("SELECT DISTINCT specialization FROM doctors ORDER BY specialization")
        specializations = cursor.fetchall()
        cursor.close()
        return [s[0] for s in specializations]
    except mysql.connector.Error as err:
        return []

def delete_doctor(doctor_id):
    if not databaseConnection.is_connected():
        return False

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("DELETE FROM doctor_patient WHERE doctor_id = %s", (doctor_id,))
        cursor.execute("DELETE FROM diagnosis WHERE doctor_id = %s", (doctor_id,))
        cursor.execute("DELETE FROM appointments WHERE doctor_id = %s", (doctor_id,))
        cursor.execute("DELETE FROM users WHERE person_id = %s AND role = 'doctor'", (doctor_id,))
        cursor.execute("DELETE FROM doctors WHERE doctor_id = %s", (doctor_id,))
        databaseConnection.commit()
        cursor.close()
        return True
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False

def transfer_doctor(doctor_id, new_hospital_id):
    if not databaseConnection.is_connected():
        return False

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("UPDATE doctors SET hospital_id = %s WHERE doctor_id = %s",
                       (new_hospital_id, doctor_id))
        databaseConnection.commit()
        cursor.close()
        return True
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False

def remove_patient_from_doctor(doctor_id, patient_id):
    if not databaseConnection.is_connected():
        return False

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("DELETE FROM doctor_patient WHERE doctor_id = %s AND patient_id = %s",
                       (doctor_id, patient_id))
        cursor.execute("DELETE FROM appointments WHERE doctor_id = %s AND patient_id = %s",
                       (doctor_id, patient_id))
        databaseConnection.commit()
        cursor.close()
        return True
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False

def get_hospitals_with_specialization(specialization):
    if not databaseConnection.is_connected():
        return []

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT DISTINCT h.hospital_id, h.name, h.address
            FROM hospitals h
            JOIN doctors d ON h.hospital_id = d.hospital_id
            WHERE d.specialization = %s
        """, (specialization,))
        hospitals = cursor.fetchall()
        cursor.close()
        return hospitals
    except mysql.connector.Error as err:
        return []

def update_patient_photo(patient_id, photo_path):
    if not databaseConnection.is_connected():
        return False

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("UPDATE patients SET photo = %s WHERE patient_id = %s", (photo_path, patient_id))
        databaseConnection.commit()
        cursor.close()
        return True
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False

def update_doctor_photo(doctor_id, photo_path):
    if not databaseConnection.is_connected():
        return False

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("UPDATE doctors SET photo = %s WHERE doctor_id = %s", (photo_path, doctor_id))
        databaseConnection.commit()
        cursor.close()
        return True
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False

# ========== ՀԵՐԹԱԳՐՄԱՆ ՖՈՒՆԿՑԻԱՆԵՐ ==========
def get_doctor_appointments_by_date(doctor_id, date):
    """Ստանում է բժշկի հերթագրումները տվյալ օրվա համար (ամբողջական տվյալներով)"""
    if not databaseConnection.is_connected():
        return []

    try:
        print(f"DEBUG: get_doctor_appointments_by_date called with doctor_id={doctor_id}, date={date}")

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT a.id, a.patient_id, a.appointment_time, a.status,
                   p.first_name, p.last_name, p.phone
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            WHERE a.doctor_id = %s AND a.appointment_date = %s
            ORDER BY a.appointment_time
        """, (doctor_id, date))
        appointments = cursor.fetchall()
        cursor.close()

        print(f"DEBUG: Found {len(appointments)} appointments")
        for a in appointments:
            print(f"DEBUG: Appointment: {a}")

        return appointments
    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        return []

def get_available_times(doctor_id, date):
    """Վերադարձնում է ազատ ժամերը տվյալ օրվա համար"""
    try:
        doctor_id = int(doctor_id)
    except:
        return []

    all_times = []
    for hour in range(9, 18):
        for minute in [0, 30]:
            time_str = f"{hour:02d}:{minute:02d}:00"
            all_times.append(time_str)

    if not databaseConnection.is_connected():
        return all_times

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT appointment_time FROM appointments 
            WHERE doctor_id = %s AND appointment_date = %s
        """, (doctor_id, date))  # ← ԵՐԿՈՒ ՊԱՐԱՄԵՏՐ
        booked = cursor.fetchall()
        cursor.close()

        booked_times = [b[0] for b in booked]
        available = [t for t in all_times if t not in booked_times]
        return available
    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        return all_times


def book_appointment(patient_id, doctor_id, appointment_date, appointment_time):
    """Գրանցում է հերթագրում"""
    if not databaseConnection.is_connected():
        return False, "Տեխնիկական խնդիր"

    try:
        # Տիպի ստուգում
        try:
            doctor_id = int(doctor_id)
        except:
            return False, f"Սխալ բժշկի ID: {doctor_id}"

        try:
            patient_id = int(patient_id)
        except:
            return False, f"Սխալ հիվանդի ID: {patient_id}"

        cursor = databaseConnection.get_cursor()

        # Ստուգել արդեն կա՞
        cursor.execute("""
            SELECT id FROM appointments 
            WHERE doctor_id = %s AND appointment_date = %s AND appointment_time = %s
        """, (doctor_id, appointment_date, appointment_time))  # ← 3 ՊԱՐԱՄԵՏՐ

        if cursor.fetchone():
            cursor.close()
            return False, "Այս ժամն արդեն զբաղված է"

        # Ստուգել հիվանդն արդեն հերթագրված չէ նույն օրը
        cursor.execute("""
            SELECT id FROM appointments 
            WHERE patient_id = %s AND doctor_id = %s AND appointment_date = %s
        """, (patient_id, doctor_id, appointment_date))  # ← 3 ՊԱՐԱՄԵՏՐ

        if cursor.fetchone():
            cursor.close()
            return False, "Դուք արդեն հերթագրված եք այս բժշկի մոտ այս օրը"

        cursor.execute("""
            INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, status)
            VALUES (%s, %s, %s, %s, 'scheduled')
        """, (patient_id, doctor_id, appointment_date, appointment_time))  # ← 4 ՊԱՐԱՄԵՏՐ

        databaseConnection.commit()
        cursor.close()
        return True, "Հերթագրումը հաջողվեց"

    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False, f"Սխալ: {err}"

def cancel_appointment(appointment_id, patient_id):
    """Չեղարկում է հերթագրումը"""
    if not databaseConnection.is_connected():
        return False, "Տեխնիկական խնդիր"

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            DELETE FROM appointments 
            WHERE id = %s AND patient_id = %s
        """, (appointment_id, patient_id))  # ← 2 ՊԱՐԱՄԵՏՐ
        databaseConnection.commit()
        cursor.close()
        return True, "Հերթագրումը չեղարկվեց"
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False, f"Սխալ: {err}"
def cancel_appointment_by_doctor(appointment_id, doctor_id):
    """Բժիշկը չեղարկում է հերթագրումը"""
    if not databaseConnection.is_connected():
        return False, "Տեխնիկական խնդիր"

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            DELETE FROM appointments 
            WHERE id = %s AND doctor_id = %s
        """, (appointment_id, doctor_id))  # ← 2 ՊԱՐԱՄԵՏՐ
        databaseConnection.commit()
        cursor.close()
        return True, "Հերթագրումը չեղարկվեց"
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False, f"Սխալ: {err}"

def get_patient_appointments(patient_id):
    """Ստանում է հիվանդի բոլոր հերթագրումները"""
    if not databaseConnection.is_connected():
        return []

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT a.id, a.appointment_date, a.appointment_time, a.status,
                   d.first_name, d.last_name, d.specialization
            FROM appointments a
            JOIN doctors d ON a.doctor_id = d.doctor_id
            WHERE a.patient_id = %s
            ORDER BY a.appointment_date DESC, a.appointment_time
        """, (patient_id,))  # ← 1 ՊԱՐԱՄԵՏՐ
        appointments = cursor.fetchall()
        cursor.close()
        return appointments
    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        return []

def get_doctor_appointments_by_date(doctor_id, date):
    """Ստանում է բժշկի հերթագրումները տվյալ օրվա համար (ամբողջական տվյալներով)"""
    if not databaseConnection.is_connected():
        return []

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT a.id, a.patient_id, a.appointment_time, a.status,
                   p.first_name, p.last_name, p.phone
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            WHERE a.doctor_id = %s AND a.appointment_date = %s
            ORDER BY a.appointment_time
        """, (doctor_id, date))  # ← ԵՐԿՈՒ ՊԱՐԱՄԵՏՐ
        appointments = cursor.fetchall()
        cursor.close()
        return appointments
    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        return []
def get_doctor_appointments(doctor_id, date):
    """Ստանում է բժշկի հերթագրումները տվյալ օրվա համար"""
    if not databaseConnection.is_connected():
        return []

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT a.id, a.patient_id, a.appointment_date, a.appointment_time, 
                   p.first_name, p.last_name
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            WHERE a.doctor_id = %s AND a.appointment_date = %s
            ORDER BY a.appointment_time
        """, (doctor_id, date))
        appointments = cursor.fetchall()
        cursor.close()
        return appointments
    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        return []
# ========== ԱԴՄԻՆԻ ՆԿԱՐԻ ՖՈՒՆԿՑԻԱՆԵՐ ==========
# ========== ԱԴՄԻՆԻ ՆԿԱՐԻ ՖՈՒՆԿՑԻԱՆԵՐ ==========
def get_admin_photo():
    """Ստանում է ադմինի նկարի ուղին"""
    if not databaseConnection.is_connected():
        return None

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("SELECT setting_value FROM admin_settings WHERE setting_key = 'admin_photo'")
        result = cursor.fetchone()
        cursor.close()
        return result[0] if result else None
    except mysql.connector.Error as err:
        print(f"❌ Սխալ: {err}")
        return None

def update_admin_photo(photo_path):
    """Թարմացնում է ադմինի նկարը"""
    if not databaseConnection.is_connected():
        return False

    try:
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            INSERT INTO admin_settings (setting_key, setting_value) 
            VALUES ('admin_photo', %s) 
            ON DUPLICATE KEY UPDATE setting_value = %s
        """, (photo_path, photo_path))
        databaseConnection.commit()
        cursor.close()
        return True
    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False



def transfer_patient_to_hospital(patient_id, new_hospital_id):
    """Տեղափոխել հիվանդին այլ հիվանդանոց (փոխել բժշկին)"""
    if not databaseConnection.is_connected():
        return False, "Տեխնիկական խնդիր"

    try:
        cursor = databaseConnection.get_cursor()

        # Գտնել հիվանդի ընթացիկ բժշկի մասնագիտացումը
        cursor.execute("""
            SELECT d.specialization, d.doctor_id
            FROM doctor_patient dp
            JOIN doctors d ON dp.doctor_id = d.doctor_id
            WHERE dp.patient_id = %s
            LIMIT 1
        """, (patient_id,))
        current = cursor.fetchone()

        if not current:
            return False, "Հիվանդը բժիշկ չունի"

        specialization = current[0]
        current_doctor_id = current[1]

        # Գտնել նոր բժիշկ նոր հիվանդանոցում նույն մասնագիտացմամբ
        cursor.execute("""
            SELECT doctor_id, first_name, last_name FROM doctors 
            WHERE hospital_id = %s AND specialization = %s AND doctor_id != %s
            LIMIT 1
        """, (new_hospital_id, specialization, current_doctor_id))
        new_doctor = cursor.fetchone()

        if not new_doctor:
            return False, f"Նոր հիվանդանոցում {specialization} մասնագիտացմամբ բժիշկ չկա"

        new_doctor_id = new_doctor[0]
        new_doctor_name = f"{new_doctor[1]} {new_doctor[2]}"

        # Թարմացնել doctor_patient-ը
        cursor.execute("""
            UPDATE doctor_patient 
            SET doctor_id = %s, registration_date = CURDATE()
            WHERE patient_id = %s AND doctor_id = %s
        """, (new_doctor_id, patient_id, current_doctor_id))

        # Թարմացնել appointments-ը (հերթագրումները)
        cursor.execute("""
            UPDATE appointments 
            SET doctor_id = %s
            WHERE patient_id = %s AND doctor_id = %s
        """, (new_doctor_id, patient_id, current_doctor_id))

        databaseConnection.commit()
        cursor.close()
        return True, f"Հիվանդը հաջողությամբ տեղափոխվեց {new_doctor_name} բժշկի մոտ"

    except mysql.connector.Error as err:
        databaseConnection.rollback()
        return False, f"Սխալ: {err}"