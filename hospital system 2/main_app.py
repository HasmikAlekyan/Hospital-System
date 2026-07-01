import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector
import databaseConnection
from SignIn import sign_in
from SignUp import inputInfo
from SignUpByDoctor import (
    register_doctor, get_all_hospitals, get_all_specializations,
    delete_doctor, transfer_doctor, remove_patient_from_doctor,
    get_hospitals_with_specialization,
    update_patient_photo, update_doctor_photo,
    get_doctor_appointments, get_available_times, book_appointment,
    cancel_appointment, get_patient_appointments,
    get_doctor_appointments_by_date, cancel_appointment_by_doctor,
    get_admin_photo, update_admin_photo,transfer_patient_to_hospital
)
from PIL import Image, ImageTk
import os
from datetime import datetime, timedelta
import shutil


class HospitalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Հիվանդանոցի կառավարման համակարգ")
        self.root.geometry("1100x800")
        self.root.configure(bg='#f0f0f0')

        self.current_user = None
        self.photo_path = None
        self.photo_image = None

        self.photos_dir = os.path.join(os.path.dirname(__file__), 'photos')
        if not os.path.exists(self.photos_dir):
            os.makedirs(self.photos_dir)

        databaseConnection.databaseConnection()
        self.show_main_menu()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def select_photo(self, title="Ընտրեք նկար"):
        filetypes = (
            ('Նկարներ', '*.png *.jpg *.jpeg *.gif *.bmp'),
            ('Բոլոր ֆայլերը', '*.*')
        )
        filename = filedialog.askopenfilename(
            title=title,
            filetypes=filetypes
        )
        return filename

    def save_photo(self, source_path, user_id, user_type):
        if not source_path or not os.path.exists(source_path):
            return None

        ext = os.path.splitext(source_path)[1]
        new_filename = f"{user_type}_{user_id}{ext}"
        new_path = os.path.join(self.photos_dir, new_filename)

        try:
            shutil.copy2(source_path, new_path)
            return new_path
        except Exception as e:
            print(f"Նկարի պատճենման սխալ: {e}")
            return source_path

    def load_photo(self, photo_path, size=(120, 120)):
        if not photo_path or not os.path.exists(photo_path):
            return None
        try:
            image = Image.open(photo_path)
            image = image.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(image)
        except Exception as e:
            print(f"Նկարի բեռնման սխալ: {e}")
            return None

    def show_photo(self, parent, photo_path, size=(120, 120)):
        photo = self.load_photo(photo_path, size)
        if photo:
            label = tk.Label(parent, image=photo, bg='white', relief=tk.RAISED, bd=2)
            label.image = photo
            return label
        else:
            label = tk.Label(parent, text="📷", font=('Arial', 50), bg='white', width=4, height=2, relief=tk.RAISED,
                             bd=2)
            return label

    def validate_date(self, date_text):
        try:
            datetime.strptime(date_text, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    def show_main_menu(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#2c3e50', height=100)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="🏥 ՀԻՎԱՆԴԱՆՈՑԻ ԿԱՌԱՎԱՐՄԱՆ ՀԱՄԱԿԱՐԳ",
                               font=('Arial', 20, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(expand=True)

        buttons_frame = tk.Frame(self.root, bg='#f0f0f0')
        buttons_frame.pack(expand=True, pady=50)

        btn_style = {'font': ('Arial', 14, 'bold'), 'width': 20, 'height': 2}

        btn_patient = tk.Button(buttons_frame, text="🧑‍⚕️ Բուժառու",
                                command=self.show_patient_auth,
                                bg='#3498db', fg='white', **btn_style)
        btn_patient.pack(pady=10)

        btn_doctor = tk.Button(buttons_frame, text="👨‍⚕️ Բժիշկ",
                               command=self.show_doctor_auth,
                               bg='#2ecc71', fg='white', **btn_style)
        btn_doctor.pack(pady=10)

        btn_admin = tk.Button(buttons_frame, text="🔧 Ադմինիստրատոր",
                              command=self.show_admin_auth,
                              bg='#e74c3c', fg='white', **btn_style)
        btn_admin.pack(pady=10)

        btn_exit = tk.Button(buttons_frame, text="🚪 Դուրս գալ",
                             command=self.root.quit,
                             bg='#95a5a6', fg='white', **btn_style)
        btn_exit.pack(pady=10)

    # ==================== ԲՈՒԺԱՌՈՒ ====================
    def show_patient_auth(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#3498db', height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="🧑‍⚕️ ԲՈՒԺԱՌՈՒ",
                               font=('Arial', 18, 'bold'), bg='#3498db', fg='white')
        title_label.pack(expand=True)

        buttons_frame = tk.Frame(self.root, bg='#f0f0f0')
        buttons_frame.pack(expand=True, pady=50)

        btn_style = {'font': ('Arial', 12, 'bold'), 'width': 20, 'height': 2}

        btn_login = tk.Button(buttons_frame, text="🔑 Մուտք գործել",
                              command=self.show_patient_login,
                              bg='#27ae60', fg='white', **btn_style)
        btn_login.pack(pady=10)

        btn_register = tk.Button(buttons_frame, text="📝 Գրանցվել",
                                 command=self.show_patient_register,
                                 bg='#2980b9', fg='white', **btn_style)
        btn_register.pack(pady=10)

        btn_back = tk.Button(buttons_frame, text="🔙 Վերադառնալ",
                             command=self.show_main_menu,
                             bg='#95a5a6', fg='white', **btn_style)
        btn_back.pack(pady=10)

    def show_patient_login(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#27ae60', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="🔑 ԲՈՒԺԱՌՈՒԻ ՄՈՒՏՔ",
                               font=('Arial', 16, 'bold'), bg='#27ae60', fg='white')
        title_label.pack(expand=True)

        form_frame = tk.Frame(self.root, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(expand=True, padx=50, pady=50, fill=tk.BOTH)

        tk.Label(form_frame, text="Մուտքանուն:", font=('Arial', 12), bg='white').grid(row=0, column=0, pady=10, padx=20,
                                                                                      sticky='e')
        entry_username = tk.Entry(form_frame, font=('Arial', 12), width=25)
        entry_username.grid(row=0, column=1, pady=10, padx=20)

        tk.Label(form_frame, text="Գաղտնաբառ:", font=('Arial', 12), bg='white').grid(row=1, column=0, pady=10, padx=20,
                                                                                     sticky='e')
        entry_password = tk.Entry(form_frame, font=('Arial', 12), width=25, show="*")
        entry_password.grid(row=1, column=1, pady=10, padx=20)

        def do_login():
            username = entry_username.get().strip()
            password = entry_password.get().strip()

            if not username or not password:
                messagebox.showerror("Սխալ", "Լրացրեք բոլոր դաշտերը")
                return

            user_data = sign_in(username, password)

            if user_data and user_data['role'] == 'patient':
                self.current_user = user_data
                messagebox.showinfo("Հաջողություն",
                                    f"Բարի գալուստ, {user_data['first_name']} {user_data['last_name']}!")
                self.show_patient_menu()
            else:
                messagebox.showerror("Սխալ", "Սխալ մուտքանուն կամ գաղտնաբառ")

        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)

        btn_login = tk.Button(btn_frame, text="Մուտք", command=do_login,
                              bg='#27ae60', fg='white', font=('Arial', 12), width=15)
        btn_login.pack(side=tk.LEFT, padx=10)

        btn_back = tk.Button(btn_frame, text="Վերադառնալ", command=self.show_patient_auth,
                             bg='#95a5a6', fg='white', font=('Arial', 12), width=15)
        btn_back.pack(side=tk.LEFT, padx=10)

    def show_patient_register(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#2980b9', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="📝 ԲՈՒԺԱՌՈՒԻ ԳՐԱՆՑՈՒՄ",
                               font=('Arial', 16, 'bold'), bg='#2980b9', fg='white')
        title_label.pack(expand=True)

        form_frame = tk.Frame(self.root, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(expand=True, padx=50, pady=30, fill=tk.BOTH)

        canvas = tk.Canvas(form_frame, bg='white')
        scrollbar = tk.Scrollbar(form_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        fields = [
            ("Անուն:", "entry"),
            ("Ազգանուն:", "entry"),
            ("Ծննդյան ամսաթիվ (YYYY-MM-DD):", "entry"),
            ("Սեռ (Male/Female):", "entry"),
            ("Հեռախոսահամար:", "entry"),
            ("Մուտքանուն:", "entry"),
            ("Գաղտնաբառ:", "password")
        ]

        entries = {}
        for i, (label_text, field_type) in enumerate(fields):
            tk.Label(scrollable_frame, text=label_text, font=('Arial', 10), bg='white').grid(row=i, column=0, pady=5,
                                                                                             padx=10, sticky='e')
            entry = tk.Entry(scrollable_frame, font=('Arial', 10), width=25)
            if field_type == "password":
                entry.config(show="*")
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[label_text] = entry

        photo_label = tk.Label(scrollable_frame, text="📷 Նկար չի ընտրված",
                               font=('Arial', 10), bg='white', fg='gray')
        photo_label.grid(row=len(fields), column=0, columnspan=2, pady=10)

        self.photo_path = None

        def choose_photo():
            path = self.select_photo("Ընտրեք բուժառուի նկարը")
            if path:
                self.photo_path = path
                photo_label.config(text=f"✅ {os.path.basename(path)}", fg='green')

        btn_photo = tk.Button(scrollable_frame, text="📷 Ընտրել նկար",
                              command=choose_photo, bg='#f39c12', fg='white',
                              font=('Arial', 10), width=15)
        btn_photo.grid(row=len(fields) + 1, column=0, columnspan=2, pady=5)

        def do_register():
            data = {label: entry.get().strip() for label, entry in entries.items()}

            if not all(data.values()):
                messagebox.showerror("Սխալ", "Լրացրեք բոլոր դաշտերը")
                return

            if not self.validate_date(data["Ծննդյան ամսաթիվ (YYYY-MM-DD):"]):
                messagebox.showerror("Սխալ",
                                     "Սխալ ամսաթիվ!\n"
                                     "Մուտքագրեք ճիշտ ֆորմատով՝ YYYY-MM-DD\n"
                                     "Օրինակ՝ 1990-05-15")
                return

            result = inputInfo(
                data["Անուն:"], data["Ազգանուն:"], data["Ծննդյան ամսաթիվ (YYYY-MM-DD):"],
                data["Սեռ (Male/Female):"], data["Հեռախոսահամար:"],
                data["Մուտքանուն:"], data["Գաղտնաբառ:"], self.photo_path
            )

            if result:
                messagebox.showinfo("Հաջողություն",
                                    f"Բուժառուն գրանցվեց!\nԱնուն: {data['Անուն:']} {data['Ազգանուն:']}\nՄուտքանուն: {data['Մուտքանուն:']}")
                self.show_patient_auth()

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.pack(pady=10)

        btn_register = tk.Button(btn_frame, text="Գրանցվել", command=do_register,
                                 bg='#27ae60', fg='white', font=('Arial', 12), width=15)
        btn_register.pack(side=tk.LEFT, padx=10)

        btn_back = tk.Button(btn_frame, text="Վերադառնալ", command=self.show_patient_auth,
                             bg='#95a5a6', fg='white', font=('Arial', 12), width=15)
        btn_back.pack(side=tk.LEFT, padx=10)

    def show_patient_menu(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#3498db', height=120)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        photo_frame = tk.Frame(title_frame, bg='#3498db')
        photo_frame.pack(side=tk.LEFT, padx=20, pady=10)

        if self.current_user.get('photo'):
            photo_label = self.show_photo(photo_frame, self.current_user['photo'], (100, 100))
        else:
            photo_label = tk.Label(photo_frame, text="📷", font=('Arial', 50), bg='white', width=4, height=2)
        photo_label.pack()

        name_frame = tk.Frame(title_frame, bg='#3498db')
        name_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

        title_label = tk.Label(name_frame,
                               text=f"👋 ԲԱՐԻ ԳԱԼՈՒՍՏ, {self.current_user['first_name']} {self.current_user['last_name']}!",
                               font=('Arial', 16, 'bold'), bg='#3498db', fg='white')
        title_label.pack(expand=True)

        btn_frame = tk.Frame(title_frame, bg='#3498db')
        btn_frame.pack(side=tk.RIGHT, padx=20, pady=10)

        def update_photo():
            path = self.select_photo("Ընտրեք նոր նկար")
            if path:
                saved_path = self.save_photo(path, self.current_user['person_id'], 'patient')
                if saved_path and update_patient_photo(self.current_user['person_id'], saved_path):
                    self.current_user['photo'] = saved_path
                    self.show_patient_menu()
                    messagebox.showinfo("Հաջողություն", "Նկարը հաջողությամբ թարմացվեց!")
                else:
                    messagebox.showerror("Սխալ", "Նկարը չթարմացվեց")

        btn_update_photo = tk.Button(btn_frame, text="📷 Փոխել նկարը",
                                     command=update_photo,
                                     bg='#f39c12', fg='white', font=('Arial', 10), width=15)
        btn_update_photo.pack()

        buttons_frame = tk.Frame(self.root, bg='#f0f0f0')
        buttons_frame.pack(expand=True, pady=30)

        btn_style = {'font': ('Arial', 12, 'bold'), 'width': 25, 'height': 2}

        btn_select_doctor = tk.Button(buttons_frame, text="🏥 Ընտրել բժիշկ",
                                      command=self.select_doctor_by_specialization,
                                      bg='#3498db', fg='white', **btn_style)
        btn_select_doctor.pack(pady=10)

        btn_my_doctors = tk.Button(buttons_frame, text="📋 Իմ բժիշկները",
                                   command=self.show_my_doctors,
                                   bg='#2ecc71', fg='white', **btn_style)
        btn_my_doctors.pack(pady=10)

        btn_my_appointments = tk.Button(buttons_frame, text="📅 Իմ հերթագրումները",
                                        command=self.show_my_appointments,
                                        bg='#e67e22', fg='white', **btn_style)
        btn_my_appointments.pack(pady=10)

        btn_my_diagnoses = tk.Button(buttons_frame, text="📊 Իմ ախտորոշումները",
                                     command=self.show_my_diagnoses,
                                     bg='#e74c3c', fg='white', **btn_style)
        btn_my_diagnoses.pack(pady=10)

        btn_logout = tk.Button(buttons_frame, text="🚪 Դուրս գալ",
                               command=self.show_main_menu,
                               bg='#95a5a6', fg='white', **btn_style)
        btn_logout.pack(pady=10)

    def select_doctor_by_specialization(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        specializations = get_all_specializations()
        if not specializations:
            messagebox.showwarning("Ուշադրություն", "Բժիշկներ չկան համակարգում")
            return

        spec_window = tk.Toplevel(self.root)
        spec_window.title("Ընտրել մասնագիտացում")
        spec_window.geometry("400x300")
        spec_window.configure(bg='#f0f0f0')

        tk.Label(spec_window, text="Ընտրեք բժշկի մասնագիտացումը:",
                 font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(pady=20)

        spec_listbox = tk.Listbox(spec_window, height=8, font=('Arial', 11))
        spec_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        for spec in specializations:
            spec_listbox.insert(tk.END, spec)

        def on_spec_select():
            if not spec_listbox.curselection():
                messagebox.showerror("Սխալ", "Ընտրեք մասնագիտացում")
                return

            specialization = spec_listbox.get(spec_listbox.curselection())
            spec_window.destroy()

            hospitals_with_spec = get_hospitals_with_specialization(specialization)

            if not hospitals_with_spec:
                messagebox.showinfo("Տեղեկատվություն",
                                    f"Ցավոք, {specialization} մասնագիտացումով բժիշկ չկա որևէ հիվանդանոցում")
                return

            hospital_window = tk.Toplevel(self.root)
            hospital_window.title("Ընտրել հիվանդանոց")
            hospital_window.geometry("500x400")
            hospital_window.configure(bg='#f0f0f0')

            tk.Label(hospital_window, text=f"Ընտրեք հիվանդանոց ({specialization}):",
                     font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(pady=10)

            hospital_listbox = tk.Listbox(hospital_window, height=6, font=('Arial', 11))
            hospital_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

            hospitals_dict = {}
            for h in hospitals_with_spec:
                display_text = f"{h[1]} - {h[2] or 'Հասցե չկա'}"
                hospital_listbox.insert(tk.END, display_text)
                hospitals_dict[display_text] = h[0]

            def on_hospital_select():
                if not hospital_listbox.curselection():
                    messagebox.showerror("Սխալ", "Ընտրեք հիվանդանոց")
                    return

                selected = hospital_listbox.get(hospital_listbox.curselection())
                hospital_id = hospitals_dict[selected]
                hospital_window.destroy()

                cursor = databaseConnection.get_cursor()
                cursor.execute("""
                    SELECT doctor_id, first_name, last_name, specialization 
                    FROM doctors 
                    WHERE hospital_id = %s AND specialization = %s
                """, (hospital_id, specialization))
                doctors = cursor.fetchall()

                if not doctors:
                    messagebox.showinfo("Տեղեկատվություն", "Այս հիվանդանոցում տվյալ մասնագիտացումով բժիշկներ չկան")
                    cursor.close()
                    return

                doc_window = tk.Toplevel(self.root)
                doc_window.title("Ընտրել բժիշկ")
                doc_window.geometry("450x500")
                doc_window.configure(bg='#f0f0f0')

                tk.Label(doc_window, text=f"Ընտրեք բժիշկը ({selected}):",
                         font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(pady=10)

                doc_listbox = tk.Listbox(doc_window, height=8, font=('Arial', 11))
                doc_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

                doctors_dict = {}
                for d in doctors:
                    display_text = f"{d[1]} {d[2]} - {d[3]}"
                    doc_listbox.insert(tk.END, display_text)
                    doctors_dict[display_text] = d[0]

                def select_doctor():
                    if not doc_listbox.curselection():
                        messagebox.showerror("Սխալ", "Ընտրեք բժիշկ")
                        return

                    selected_doc = doc_listbox.get(doc_listbox.curselection())
                    doctor_id = doctors_dict[selected_doc]

                    cursor.execute("SELECT * FROM doctor_patient WHERE doctor_id = %s AND patient_id = %s",
                                   (doctor_id, self.current_user['person_id']))
                    if cursor.fetchone():
                        messagebox.showinfo("Տեղեկատվություն", f"Արդեն կապված եք այս բժշկի հետ")
                        doc_window.destroy()
                        cursor.close()
                        return

                    cursor.execute("""
                        INSERT INTO doctor_patient (doctor_id, patient_id, registration_date) 
                        VALUES (%s, %s, CURDATE())
                    """, (doctor_id, self.current_user['person_id']))
                    databaseConnection.commit()

                    messagebox.showinfo("Հաջողություն", f"Կապվեցիք {selected_doc}-ի հետ")

                    # Հարցնել հերթագրվել
                    if messagebox.askyesno("Հերթագրում", "Ցանկանու՞մ եք հերթագրվել այս բժշկի մոտ:"):
                        doc_window.destroy()
                        self.book_appointment_for_doctor(doctor_id, selected_doc)
                    else:
                        doc_window.destroy()
                    cursor.close()

                tk.Button(doc_window, text="Ընտրել", command=select_doctor,
                          bg='#27ae60', fg='white', font=('Arial', 12)).pack(pady=10)

            tk.Button(hospital_window, text="Ընտրել", command=on_hospital_select,
                      bg='#27ae60', fg='white', font=('Arial', 12)).pack(pady=10)

        tk.Button(spec_window, text="Ընտրել", command=on_spec_select,
                  bg='#27ae60', fg='white', font=('Arial', 12)).pack(pady=10)

    def book_appointment_for_doctor(self, doctor_id, doctor_name):
        """Բացում է հերթագրման պատուհանը"""

        # ========== ՏԻՊԻ ՍՏՈՒԳՈՒՄ ==========
        print(f"DEBUG: book_appointment_for_doctor called with doctor_id={doctor_id}, type={type(doctor_id)}")

        try:
            doctor_id = int(doctor_id)
        except (ValueError, TypeError) as e:
            print(f"DEBUG: Conversion error: {e}")
            messagebox.showerror("Սխալ", f"Սխալ բժշկի ID: {doctor_id}")
            return

        print(f"DEBUG: doctor_id after conversion = {doctor_id}")

        # Ստուգել, որ բժիշկը գոյություն ունի
        try:
            cursor = databaseConnection.get_cursor()
            cursor.execute("SELECT doctor_id, first_name, last_name FROM doctors WHERE doctor_id = %s", (doctor_id,))
            result = cursor.fetchone()
            cursor.close()

            if not result:
                messagebox.showerror("Սխալ", f"Բժիշկը չի գտնվել (ID: {doctor_id})")
                return

            # Թարմացնել բժշկի անունը
            doctor_name = f"{result[1]} {result[2]}"
            print(f"DEBUG: Doctor found: {doctor_name}")

        except mysql.connector.Error as err:
            messagebox.showerror("Սխալ", f"Տվյալների բազայի սխալ: {err}")
            return

        appointment_window = tk.Toplevel(self.root)
        appointment_window.title(f"Հերթագրում {doctor_name}-ի մոտ")
        appointment_window.geometry("500x450")
        appointment_window.configure(bg='#f0f0f0')

        tk.Label(appointment_window, text=f"📅 Հերթագրում {doctor_name}-ի մոտ",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=15)

        # Ընտրել օրը
        date_frame = tk.Frame(appointment_window, bg='#f0f0f0')
        date_frame.pack(pady=10)

        tk.Label(date_frame, text="Ընտրեք ամսաթիվ:", font=('Arial', 12), bg='#f0f0f0').pack(side=tk.LEFT, padx=5)

        today = datetime.now().date()
        date_options = []
        for i in range(7):
            date = today + timedelta(days=i)
            date_options.append(date.strftime('%Y-%m-%d'))

        date_var = tk.StringVar(value=date_options[0])
        date_combo = ttk.Combobox(date_frame, textvariable=date_var, values=date_options, width=15, state="readonly")
        date_combo.pack(side=tk.LEFT, padx=5)

        # Ժամերի ցուցակ
        time_frame = tk.Frame(appointment_window, bg='#f0f0f0')
        time_frame.pack(pady=10, fill=tk.BOTH, expand=True)

        tk.Label(time_frame, text="Հասանելի ժամեր:", font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(pady=5)

        time_listbox = tk.Listbox(time_frame, height=10, font=('Arial', 11))
        time_listbox.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)

        def update_times(event=None):
            selected_date = date_var.get()
            if not selected_date:
                return

            time_listbox.delete(0, tk.END)
            available_times = get_available_times(doctor_id, selected_date)

            if not available_times:
                time_listbox.insert(tk.END, "Ազատ ժամեր չկան")
            else:
                for t in available_times:
                    time_display = t[:5]
                    time_listbox.insert(tk.END, time_display)

        date_combo.bind('<<ComboboxSelected>>', update_times)
        update_times()

        def book_time():
            if not time_listbox.curselection():
                messagebox.showerror("Սխալ", "Ընտրեք ժամ")
                return

            selected_time = time_listbox.get(time_listbox.curselection())
            if selected_time in ["Ազատ ժամեր չկան", "Տեխնիկական խնդիր"]:
                messagebox.showerror("Սխալ", "Ազատ ժամեր չկան")
                return

            full_time = f"{selected_time}:00"
            selected_date = date_var.get()

            print(f"DEBUG: Calling book_appointment with:")
            print(f"  patient_id: {self.current_user['person_id']} (type: {type(self.current_user['person_id'])})")
            print(f"  doctor_id: {doctor_id} (type: {type(doctor_id)})")
            print(f"  date: {selected_date}")
            print(f"  time: {full_time}")

            success, message = book_appointment(
                self.current_user['person_id'],
                doctor_id,
                selected_date,
                full_time
            )

            if success:
                messagebox.showinfo("Հաջողություն", message)
                appointment_window.destroy()
            else:
                messagebox.showerror("Սխալ", message)
                update_times()

        tk.Button(appointment_window, text="✅ Հերթագրվել", command=book_time,
                  bg='#27ae60', fg='white', font=('Arial', 12), width=20).pack(pady=15)

        tk.Button(appointment_window, text="❌ Չեղարկել", command=appointment_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12), width=20).pack(pady=5)

    def show_my_appointments(self):
        """Ցույց տալ հիվանդի հերթագրումները"""
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        appointments = get_patient_appointments(self.current_user['person_id'])

        window = tk.Toplevel(self.root)
        window.title("Իմ հերթագրումները")
        window.geometry("700x450")
        window.configure(bg='#f0f0f0')

        tk.Label(window, text="📅 ԻՄ ՀԵՐԹԱԳՐՈՒՄՆԵՐԸ",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=10)

        if appointments:
            text_area = tk.Text(window, font=('Arial', 11), wrap=tk.WORD)
            text_area.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

            for a in appointments:
                # a = (id, date, time, status, doctor_first, doctor_last, specialization)
                text_area.insert(tk.END, f"🆔 ID: {a[0]}\n")
                text_area.insert(tk.END, f"👨‍⚕️ {a[4]} {a[5]} - {a[6]}\n")
                text_area.insert(tk.END, f"📅 {a[1]}\n")
                text_area.insert(tk.END, f"⏰ {a[2][:5]}\n")
                text_area.insert(tk.END, f"📌 {a[3]}\n")

                # Ավելացնել չեղարկելու կոճակ
                btn_cancel = tk.Button(window, text=f"❌ Չեղարկել #{a[0]}",
                                       command=lambda aid=a[0]: self.cancel_my_appointment(aid, window),
                                       bg='#e74c3c', fg='white', font=('Arial', 10))
                text_area.window_create(tk.END, window=btn_cancel)
                text_area.insert(tk.END, "\n" + "-" * 50 + "\n")

            text_area.config(state=tk.DISABLED)
        else:
            tk.Label(window, text="Դեռ հերթագրումներ չունեք",
                     font=('Arial', 12), bg='#f0f0f0').pack(expand=True)

        tk.Button(window, text="Փակել", command=window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12)).pack(pady=10)

    def cancel_my_appointment(self, appointment_id, parent_window):
        """Չեղարկել հիվանդի հերթագրումը"""
        if messagebox.askyesno("Հաստատում", "Համոզված եք, որ ցանկանում եք չեղարկել այս հերթագրումը?"):
            success, message = cancel_appointment(appointment_id, self.current_user['person_id'])
            if success:
                messagebox.showinfo("Հաջողություն", message)
                parent_window.destroy()
                self.show_my_appointments()
            else:
                messagebox.showerror("Սխալ", message)

    def show_my_doctors(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT d.doctor_id, d.first_name, d.last_name, d.specialization, h.name, dp.registration_date
            FROM doctor_patient dp
            JOIN doctors d ON dp.doctor_id = d.doctor_id
            LEFT JOIN hospitals h ON d.hospital_id = h.hospital_id
            WHERE dp.patient_id = %s
        """, (self.current_user['person_id'],))
        doctors = cursor.fetchall()
        cursor.close()

        display_window = tk.Toplevel(self.root)
        display_window.title("Իմ բժիշկները")
        display_window.geometry("650x450")
        display_window.configure(bg='#f0f0f0')

        tk.Label(display_window, text="ՁԵՐ ԲԺԻՇԿՆԵՐԸ",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=10)

        if doctors:
            list_frame = tk.Frame(display_window, bg='#f0f0f0')
            list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

            for d in doctors:
                # d = (doctor_id, first_name, last_name, specialization, hospital_name, registration_date)
                doctor_frame = tk.Frame(list_frame, bg='white', relief=tk.RAISED, bd=2)
                doctor_frame.pack(fill=tk.X, pady=5)

                info_label = tk.Label(
                    doctor_frame,
                    text=f"👨‍⚕️ {d[1]} {d[2]} - {d[3]}\n   🏥 {d[4] or 'Նշված չէ'}\n   📅 {d[5]}",
                    font=('Arial', 11),
                    bg='white',
                    justify=tk.LEFT
                )
                info_label.pack(side=tk.LEFT, padx=10, pady=5)

                # ========== ԿԱՐԵՎՈՐ - doctor_id-ը int է ==========
                doc_id = int(d[0])  # Հաստատ int
                doc_name = f"{d[1]} {d[2]}"

                btn_book = tk.Button(
                    doctor_frame,
                    text="📅 Հերթագրվել",
                    command=lambda did=doc_id, dname=doc_name: self.book_appointment_for_doctor(did, dname),
                    bg='#27ae60',
                    fg='white',
                    font=('Arial', 10),
                    width=15
                )
                btn_book.pack(side=tk.RIGHT, padx=10, pady=5)
        else:
            tk.Label(display_window, text="Դեռ բժիշկ չունեք",
                     font=('Arial', 12), bg='#f0f0f0').pack(expand=True)

        tk.Button(display_window, text="Փակել", command=display_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12)).pack(pady=10)

    def show_my_diagnoses(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT d.diagnosis_details, d.diagnosis_date, CONCAT(doc.first_name, ' ', doc.last_name)
            FROM diagnosis d
            JOIN doctors doc ON d.doctor_id = doc.doctor_id
            WHERE d.patient_id = %s
            ORDER BY d.diagnosis_date DESC
        """, (self.current_user['person_id'],))
        diagnoses = cursor.fetchall()
        cursor.close()

        display_window = tk.Toplevel(self.root)
        display_window.title("Իմ ախտորոշումները")
        display_window.geometry("600x400")
        display_window.configure(bg='#f0f0f0')

        tk.Label(display_window, text="ՁԵՐ ԱԽՏՈՐՈՇՈՒՄՆԵՐԸ",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=10)

        if diagnoses:
            text_area = tk.Text(display_window, font=('Arial', 11), wrap=tk.WORD)
            text_area.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

            for d in diagnoses:
                text_area.insert(tk.END, f"📅 {d[1]} - {d[2]}\n")
                text_area.insert(tk.END, f"📝 {d[0]}\n")
                text_area.insert(tk.END, "-" * 50 + "\n")

            text_area.config(state=tk.DISABLED)
        else:
            tk.Label(display_window, text="Դեռ ախտորոշումներ չունեք",
                     font=('Arial', 12), bg='#f0f0f0').pack(expand=True)

        tk.Button(display_window, text="Փակել", command=display_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12)).pack(pady=10)

    # ==================== ԲԺԻՇԿ ====================
    def show_doctor_auth(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#2ecc71', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="👨‍⚕️ ԲԺՇԿԻ ՄՈՒՏՔ",
                               font=('Arial', 16, 'bold'), bg='#2ecc71', fg='white')
        title_label.pack(expand=True)

        form_frame = tk.Frame(self.root, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(expand=True, padx=50, pady=50, fill=tk.BOTH)

        tk.Label(form_frame, text="Մուտքանուն:", font=('Arial', 12), bg='white').grid(row=0, column=0, pady=10, padx=20,
                                                                                      sticky='e')
        entry_username = tk.Entry(form_frame, font=('Arial', 12), width=25)
        entry_username.grid(row=0, column=1, pady=10, padx=20)

        tk.Label(form_frame, text="Գաղտնաբառ:", font=('Arial', 12), bg='white').grid(row=1, column=0, pady=10, padx=20,
                                                                                     sticky='e')
        entry_password = tk.Entry(form_frame, font=('Arial', 12), width=25, show="*")
        entry_password.grid(row=1, column=1, pady=10, padx=20)

        def do_login():
            username = entry_username.get().strip()
            password = entry_password.get().strip()

            if not username or not password:
                messagebox.showerror("Սխալ", "Լրացրեք բոլոր դաշտերը")
                return

            user_data = sign_in(username, password)

            if user_data and user_data['role'] == 'doctor':
                self.current_user = user_data
                messagebox.showinfo("Հաջողություն", f"Բարի գալուստ, դոկտոր {user_data['last_name']}!")
                self.show_doctor_menu()
            else:
                messagebox.showerror("Սխալ", "Սխալ մուտքանուն կամ գաղտնաբառ")

        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)

        btn_login = tk.Button(btn_frame, text="Մուտք", command=do_login,
                              bg='#27ae60', fg='white', font=('Arial', 12), width=15)
        btn_login.pack(side=tk.LEFT, padx=10)

        btn_back = tk.Button(btn_frame, text="Վերադառնալ", command=self.show_main_menu,
                             bg='#95a5a6', fg='white', font=('Arial', 12), width=15)
        btn_back.pack(side=tk.LEFT, padx=10)

    def show_doctor_menu(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#2ecc71', height=120)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        photo_frame = tk.Frame(title_frame, bg='#2ecc71')
        photo_frame.pack(side=tk.LEFT, padx=20, pady=10)

        if self.current_user.get('photo'):
            photo_label = self.show_photo(photo_frame, self.current_user['photo'], (100, 100))
        else:
            photo_label = tk.Label(photo_frame, text="📷", font=('Arial', 50), bg='white', width=4, height=2)
        photo_label.pack()

        name_frame = tk.Frame(title_frame, bg='#2ecc71')
        name_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

        title_label = tk.Label(name_frame,
                               text=f"👋 ԲԱՐԻ ԳԱԼՈՒՍՏ, ԴՈԿՏՈՐ {self.current_user['last_name']}!",
                               font=('Arial', 16, 'bold'), bg='#2ecc71', fg='white')
        title_label.pack(expand=True)

        btn_frame = tk.Frame(title_frame, bg='#2ecc71')
        btn_frame.pack(side=tk.RIGHT, padx=20, pady=10)

        def update_photo():
            path = self.select_photo("Ընտրեք նոր նկար")
            if path:
                saved_path = self.save_photo(path, self.current_user['person_id'], 'doctor')
                if saved_path and update_doctor_photo(self.current_user['person_id'], saved_path):
                    self.current_user['photo'] = saved_path
                    self.show_doctor_menu()
                    messagebox.showinfo("Հաջողություն", "Նկարը հաջողությամբ թարմացվեց!")
                else:
                    messagebox.showerror("Սխալ", "Նկարը չթարմացվեց")

        btn_update_photo = tk.Button(btn_frame, text="📷 Փոխել նկարը",
                                     command=update_photo,
                                     bg='#f39c12', fg='white', font=('Arial', 10), width=15)
        btn_update_photo.pack()

        buttons_frame = tk.Frame(self.root, bg='#f0f0f0')
        buttons_frame.pack(expand=True, pady=30)

        btn_style = {'font': ('Arial', 12, 'bold'), 'width': 25, 'height': 2}

        btn_my_patients = tk.Button(buttons_frame, text="📋 Իմ հիվանդները",
                                    command=self.show_my_patients,
                                    bg='#3498db', fg='white', **btn_style)
        btn_my_patients.pack(pady=10)

        btn_appointments = tk.Button(buttons_frame, text="📅 Հերթագրումներ",
                                     command=self.show_doctor_appointments,
                                     bg='#e67e22', fg='white', **btn_style)
        btn_appointments.pack(pady=10)

        btn_add_diagnosis = tk.Button(buttons_frame, text="📝 Ավելացնել ախտորոշում",
                                      command=self.add_diagnosis,
                                      bg='#2ecc71', fg='white', **btn_style)
        btn_add_diagnosis.pack(pady=10)

        btn_remove_patient = tk.Button(buttons_frame, text="🚪 Հիվանդին դուրս գրել",
                                       command=self.remove_patient,
                                       bg='#e74c3c', fg='white', **btn_style)
        btn_remove_patient.pack(pady=10)

        btn_transfer_doctor = tk.Button(buttons_frame, text="🏥 տեղափոխել հիվանդին",
                                        command=self.transfer_doctor_self,
                                        bg='#e67e22', fg='white', **btn_style)
        btn_transfer_doctor.pack(pady=10)

        btn_my_diagnoses = tk.Button(buttons_frame, text="📊 Իմ ախտորոշումները",
                                     command=self.show_doctor_diagnoses,
                                     bg='#9b59b6', fg='white', **btn_style)
        btn_my_diagnoses.pack(pady=10)

        btn_logout = tk.Button(buttons_frame, text="🚪 Դուրս գալ",
                               command=self.show_main_menu,
                               bg='#95a5a6', fg='white', **btn_style)
        btn_logout.pack(pady=10)

    def show_doctor_appointments(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        window = tk.Toplevel(self.root)
        window.title("Բժշկի հերթագրումներ")
        window.geometry("700x500")
        window.configure(bg='#f0f0f0')

        tk.Label(window, text="📅 ԲԺՇԿԻ ՀԵՐԹԱԳՐՈՒՄՆԵՐ",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=10)

        date_frame = tk.Frame(window, bg='#f0f0f0')
        date_frame.pack(pady=10)

        tk.Label(date_frame, text="Ընտրեք ամսաթիվ:", font=('Arial', 12), bg='#f0f0f0').pack(side=tk.LEFT, padx=5)

        today = datetime.now().date()
        date_options = []
        for i in range(14):
            date = today + timedelta(days=i)
            date_options.append(date.strftime('%Y-%m-%d'))

        date_var = tk.StringVar(value=date_options[0])
        date_combo = ttk.Combobox(date_frame, textvariable=date_var, values=date_options, width=15, state="readonly")
        date_combo.pack(side=tk.LEFT, padx=5)

        # ========== ՏԵՂԵԿԱՏՎԱԿԱՆ ՊԻՏԱԿ ==========
        info_frame = tk.Frame(window, bg='#f0f0f0')
        info_frame.pack(pady=5)

        doctor_name = f"{self.current_user['first_name']} {self.current_user['last_name']}"
        tk.Label(info_frame, text=f"👨‍⚕️ {doctor_name}",
                 font=('Arial', 12), bg='#f0f0f0', fg='blue').pack()

        tk.Label(info_frame, text=f"🆔 Բժշկի ID: {self.current_user['person_id']}",
                 font=('Arial', 10), bg='#f0f0f0', fg='gray').pack()

        list_frame = tk.Frame(window, bg='#f0f0f0')
        list_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        tk.Label(list_frame, text="Հերթագրումներ:", font=('Arial', 12, 'bold'), bg='#f0f0f0').pack()

        text_area = tk.Text(list_frame, font=('Arial', 11), wrap=tk.WORD, height=15)
        text_area.pack(fill=tk.BOTH, expand=True)

        def format_time(time_value):
            """Ֆորմատավորում է ժամը HH:MM ձևաչափով"""
            if hasattr(time_value, 'total_seconds'):
                total_seconds = int(time_value.total_seconds())
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                return f"{hours:02d}:{minutes:02d}"
            elif isinstance(time_value, str):
                return time_value[:5] if len(time_value) >= 5 else time_value
            else:
                return str(time_value)

        def update_appointments(event=None):
            selected_date = date_var.get()
            text_area.config(state=tk.NORMAL)
            text_area.delete("1.0", tk.END)

            # ========== ԿԱՐԵՎՈՐ - օգտագործել doctor_id = self.current_user['person_id'] ==========
            doctor_id = self.current_user['person_id']

            print(f"DEBUG: Doctor ID = {doctor_id}, Date = {selected_date}")

            appointments = get_doctor_appointments_by_date(doctor_id, selected_date)

            if not appointments:
                text_area.insert(tk.END, f"📭 {selected_date} օրը հերթագրումներ չկան\n")
                text_area.insert(tk.END, "\n💡 Փորձեք ընտրել մեկ այլ օր")
            else:
                text_area.insert(tk.END, f"📋 ԸՆԴՀԱՆՈՒՐ {len(appointments)} ՀԵՐԹԱԳՐՈՒՄ\n")
                text_area.insert(tk.END, "=" * 50 + "\n\n")

                for a in appointments:
                    # a = (id, patient_id, time, status, first_name, last_name, phone)
                    time_str = format_time(a[2])

                    text_area.insert(tk.END, f"🆔 ID: {a[0]}\n")
                    text_area.insert(tk.END, f"👤 {a[4]} {a[5]}\n")
                    text_area.insert(tk.END, f"📞 {a[6]}\n")
                    text_area.insert(tk.END, f"⏰ {time_str}\n")
                    text_area.insert(tk.END, f"📌 {a[3]}\n")

                    btn_cancel = tk.Button(window, text=f"❌ Չեղարկել #{a[0]}",
                                           command=lambda aid=a[0]: self.cancel_appointment_by_doctor(aid, window,
                                                                                                      selected_date),
                                           bg='#e74c3c', fg='white', font=('Arial', 10))
                    text_area.window_create(tk.END, window=btn_cancel)
                    text_area.insert(tk.END, "\n" + "-" * 50 + "\n")

            text_area.config(state=tk.DISABLED)

        date_combo.bind('<<ComboboxSelected>>', update_appointments)
        update_appointments()

        tk.Button(window, text="🔄 Թարմացնել", command=update_appointments,
                  bg='#3498db', fg='white', font=('Arial', 12)).pack(pady=5)

        tk.Button(window, text="Փակել", command=window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12)).pack(pady=5)

    def cancel_appointment_by_doctor(self, appointment_id, parent_window, date):
        """Բժիշկը չեղարկում է հերթագրումը"""
        if messagebox.askyesno("Հաստատում", "Համոզված եք, որ ցանկանում եք չեղարկել այս հերթագրումը?"):
            success, message = cancel_appointment_by_doctor(appointment_id, self.current_user['person_id'])
            if success:
                messagebox.showinfo("Հաջողություն", message)
                parent_window.destroy()
                self.show_doctor_appointments()
            else:
                messagebox.showerror("Սխալ", message)

    def show_my_patients(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT p.patient_id, p.first_name, p.last_name, p.phone, dp.registration_date
            FROM doctor_patient dp
            JOIN patients p ON dp.patient_id = p.patient_id
            WHERE dp.doctor_id = %s
        """, (self.current_user['person_id'],))
        patients = cursor.fetchall()
        cursor.close()

        display_window = tk.Toplevel(self.root)
        display_window.title("Իմ հիվանդները")
        display_window.geometry("700x450")
        display_window.configure(bg='#f0f0f0')

        tk.Label(display_window, text=f"ՁԵՐ ՀԻՎԱՆԴՆԵՐԸ ({len(patients)} հոգի)",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=10)

        if patients:
            text_area = tk.Text(display_window, font=('Arial', 11), wrap=tk.WORD)
            text_area.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

            for p in patients:
                text_area.insert(tk.END, f"🆔 ID: {p[0]}\n")
                text_area.insert(tk.END, f"👤 {p[1]} {p[2]} - {p[3]}\n")
                text_area.insert(tk.END, f"   📅 {p[4]}\n")
                text_area.insert(tk.END, "-" * 50 + "\n")

            text_area.config(state=tk.DISABLED)
        else:
            tk.Label(display_window, text="Դեռ հիվանդներ չունեք",
                     font=('Arial', 12), bg='#f0f0f0').pack(expand=True)

        tk.Button(display_window, text="Փակել", command=display_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12)).pack(pady=10)

    def add_diagnosis(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT p.patient_id, p.first_name, p.last_name
            FROM doctor_patient dp
            JOIN patients p ON dp.patient_id = p.patient_id
            WHERE dp.doctor_id = %s
        """, (self.current_user['person_id'],))
        patients = cursor.fetchall()

        if not patients:
            messagebox.showwarning("Ուշադրություն", "Դեռ հիվանդներ չունեք")
            cursor.close()
            return

        selection_window = tk.Toplevel(self.root)
        selection_window.title("Ավելացնել ախտորոշում")
        selection_window.geometry("500x400")
        selection_window.configure(bg='#f0f0f0')

        tk.Label(selection_window, text="Ընտրեք հիվանդին:",
                 font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(pady=10)

        patient_listbox = tk.Listbox(selection_window, height=8, font=('Arial', 11))
        patient_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        patients_dict = {}
        for p in patients:
            display_text = f"{p[1]} {p[2]}"
            patient_listbox.insert(tk.END, display_text)
            patients_dict[display_text] = p[0]

        tk.Label(selection_window, text="Ախտորոշում:",
                 font=('Arial', 11), bg='#f0f0f0').pack(pady=5)

        diagnosis_text = tk.Text(selection_window, height=5, font=('Arial', 11))
        diagnosis_text.pack(pady=5, padx=20, fill=tk.BOTH)

        def save_diagnosis():
            if not patient_listbox.curselection():
                messagebox.showerror("Սխալ", "Ընտրեք հիվանդ")
                return

            diagnosis = diagnosis_text.get("1.0", tk.END).strip()
            if not diagnosis:
                messagebox.showerror("Սխալ", "Մուտքագրեք ախտորոշում")
                return

            selected = patient_listbox.get(patient_listbox.curselection())
            patient_id = patients_dict[selected]

            cursor.execute("""
                INSERT INTO diagnosis (patient_id, doctor_id, diagnosis_details, diagnosis_date) 
                VALUES (%s, %s, %s, CURDATE())
            """, (patient_id, self.current_user['person_id'], diagnosis))
            databaseConnection.commit()
            cursor.close()

            messagebox.showinfo("Հաջողություն", f"Ախտորոշումը ավելացվեց {selected}-ին")
            selection_window.destroy()

        tk.Button(selection_window, text="Պահպանել", command=save_diagnosis,
                  bg='#27ae60', fg='white', font=('Arial', 12)).pack(pady=10)

    def remove_patient(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT p.patient_id, p.first_name, p.last_name
            FROM doctor_patient dp
            JOIN patients p ON dp.patient_id = p.patient_id
            WHERE dp.doctor_id = %s
        """, (self.current_user['person_id'],))
        patients = cursor.fetchall()

        if not patients:
            messagebox.showwarning("Ուշադրություն", "Դեռ հիվանդներ չունեք")
            cursor.close()
            return

        selection_window = tk.Toplevel(self.root)
        selection_window.title("Հիվանդին դուրս գրել")
        selection_window.geometry("400x400")
        selection_window.configure(bg='#f0f0f0')

        tk.Label(selection_window, text="Ընտրեք հիվանդին դուրս գրելու համար:",
                 font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(pady=10)

        patient_listbox = tk.Listbox(selection_window, height=10, font=('Arial', 11))
        patient_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        patients_dict = {}
        for p in patients:
            display_text = f"{p[1]} {p[2]}"
            patient_listbox.insert(tk.END, display_text)
            patients_dict[display_text] = p[0]

        def confirm_remove():
            if not patient_listbox.curselection():
                messagebox.showerror("Սխալ", "Ընտրեք հիվանդ")
                return

            selected = patient_listbox.get(patient_listbox.curselection())
            patient_id = patients_dict[selected]

            if messagebox.askyesno("Հաստատում", f"Համոզված եք, որ ցանկանում եք դուրս գրել {selected}-ին?"):
                if remove_patient_from_doctor(self.current_user['person_id'], patient_id):
                    messagebox.showinfo("Հաջողություն", f"{selected} հիվանդը հաջողությամբ դուրս գրվեց")
                    selection_window.destroy()
                else:
                    messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")

        tk.Button(selection_window, text="Դուրս գրել", command=confirm_remove,
                  bg='#e74c3c', fg='white', font=('Arial', 12)).pack(pady=10)

    def transfer_doctor_self(self):
        """Բժիշկը կարող է տեղափոխել իր հիվանդին այլ հիվանդանոց"""
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        # 1. Ստանալ բժշկի հիվանդները
        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT p.patient_id, p.first_name, p.last_name, p.phone
            FROM doctor_patient dp
            JOIN patients p ON dp.patient_id = p.patient_id
            WHERE dp.doctor_id = %s
        """, (self.current_user['person_id'],))
        patients = cursor.fetchall()
        cursor.close()

        if not patients:
            messagebox.showwarning("Ուշադրություն", "Դեռ հիվանդներ չունեք")
            return

        # 2. Ընտրել հիվանդ
        patient_window = tk.Toplevel(self.root)
        patient_window.title("Ընտրել հիվանդին")
        patient_window.geometry("500x400")
        patient_window.configure(bg='#f0f0f0')

        tk.Label(patient_window, text="1️⃣ Ընտրեք հիվանդին տեղափոխելու համար:",
                 font=('Arial', 14, 'bold'), bg='#f0f0f0').pack(pady=20)

        patient_listbox = tk.Listbox(patient_window, height=10, font=('Arial', 11))
        patient_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        patients_dict = {}
        for p in patients:
            display_text = f"{p[1]} {p[2]} - {p[3]}"
            patient_listbox.insert(tk.END, display_text)
            patients_dict[display_text] = p[0]

        selected_patient = None
        selected_patient_id = None

        def select_patient():
            nonlocal selected_patient, selected_patient_id

            if not patient_listbox.curselection():
                messagebox.showerror("Սխալ", "Ընտրեք հիվանդ")
                return

            selected_patient = patient_listbox.get(patient_listbox.curselection())
            selected_patient_id = patients_dict[selected_patient]

            patient_window.destroy()

            # 3. Ընտրել նոր հիվանդանոց
            hospitals = get_all_hospitals()
            if not hospitals:
                messagebox.showwarning("Ուշադրություն", "Հիվանդանոցներ չկան")
                return

            # Բաց թողնել ընթացիկ հիվանդանոցը
            current_hospital_id = self.current_user.get('hospital_id')

            hospital_window = tk.Toplevel(self.root)
            hospital_window.title("Ընտրել նոր հիվանդանոց")
            hospital_window.geometry("500x400")
            hospital_window.configure(bg='#f0f0f0')

            tk.Label(hospital_window, text=f"2️⃣ Ընտրեք նոր հիվանդանոցը {selected_patient}-ի համար:",
                     font=('Arial', 14, 'bold'), bg='#f0f0f0', wraplength=450).pack(pady=20)

            hospital_listbox = tk.Listbox(hospital_window, height=10, font=('Arial', 11))
            hospital_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

            hospitals_dict = {}
            for h in hospitals:
                # Ցույց տալ բոլոր հիվանդանոցները, նշել ընթացիկը
                if h[0] == current_hospital_id:
                    display_text = f"🔵 {h[1]} (ներկայիս)"
                else:
                    display_text = h[1]
                hospital_listbox.insert(tk.END, display_text)
                hospitals_dict[display_text] = h[0]

            def transfer():
                if not hospital_listbox.curselection():
                    messagebox.showerror("Սխալ", "Ընտրեք հիվանդանոց")
                    return

                new_hospital = hospital_listbox.get(hospital_listbox.curselection())
                new_hospital_id = hospitals_dict[new_hospital]
                clean_hospital_name = new_hospital.replace("🔵 ", "").replace(" (ներկայիս)", "")

                if new_hospital_id == current_hospital_id:
                    messagebox.showinfo("Տեղեկատվություն", f"Հիվանդն արդեն {clean_hospital_name} հիվանդանոցում է")
                    return

                if not messagebox.askyesno("Հաստատում",
                                           f"Համոզված եք, որ ցանկանում եք {selected_patient} հիվանդին տեղափոխել {clean_hospital_name}?"):
                    return

                success, message = transfer_patient_to_hospital(selected_patient_id, new_hospital_id)

                if success:
                    messagebox.showinfo("Հաջողություն", message)
                    hospital_window.destroy()
                else:
                    messagebox.showerror("Սխալ", message)

            tk.Button(hospital_window, text="✅ Տեղափոխել", command=transfer,
                      bg='#27ae60', fg='white', font=('Arial', 12), width=20).pack(pady=15)

            tk.Button(hospital_window, text="❌ Չեղարկել", command=hospital_window.destroy,
                      bg='#95a5a6', fg='white', font=('Arial', 12), width=20).pack(pady=5)

        tk.Button(patient_window, text="✅ Հաջորդ →", command=select_patient,
                  bg='#27ae60', fg='white', font=('Arial', 12), width=20).pack(pady=15)

        tk.Button(patient_window, text="❌ Չեղարկել", command=patient_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12), width=20).pack(pady=5)
    def show_doctor_diagnoses(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT d.diagnosis_details, d.diagnosis_date, CONCAT(p.first_name, ' ', p.last_name)
            FROM diagnosis d
            JOIN patients p ON d.patient_id = p.patient_id
            WHERE d.doctor_id = %s
            ORDER BY d.diagnosis_date DESC
        """, (self.current_user['person_id'],))
        diagnoses = cursor.fetchall()
        cursor.close()

        display_window = tk.Toplevel(self.root)
        display_window.title("Իմ ախտորոշումները")
        display_window.geometry("600x400")
        display_window.configure(bg='#f0f0f0')

        tk.Label(display_window, text=f"ՁԵՐ ԱԽՏՈՐՈՇՈՒՄՆԵՐԸ ({len(diagnoses)} հատ)",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=10)

        if diagnoses:
            text_area = tk.Text(display_window, font=('Arial', 11), wrap=tk.WORD)
            text_area.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

            for d in diagnoses:
                text_area.insert(tk.END, f"📅 {d[1]} - {d[2]}\n")
                text_area.insert(tk.END, f"📝 {d[0]}\n")
                text_area.insert(tk.END, "~" * 50 + "\n")

            text_area.config(state=tk.DISABLED)
        else:
            tk.Label(display_window, text="Դեռ ախտորոշումներ չունեք",
                     font=('Arial', 12), bg='#f0f0f0').pack(expand=True)

        tk.Button(display_window, text="Փակել", command=display_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12)).pack(pady=10)

    # ==================== ԱԴՄԻՆԻՍՏՐԱՏՈՐ ====================
    def show_admin_auth(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#e74c3c', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="🔧 ԱԴՄԻՆԻՍՏՐԱՏՈՐ",
                               font=('Arial', 16, 'bold'), bg='#e74c3c', fg='white')
        title_label.pack(expand=True)

        form_frame = tk.Frame(self.root, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(expand=True, padx=50, pady=50, fill=tk.BOTH)

        tk.Label(form_frame, text="Ադմին ծածկագիր:", font=('Arial', 12), bg='white').grid(row=0, column=0, pady=10,
                                                                                          padx=20, sticky='e')
        entry_key = tk.Entry(form_frame, font=('Arial', 12), width=25, show="*")
        entry_key.grid(row=0, column=1, pady=10, padx=20)

        def do_login():
            admin_key = entry_key.get().strip()

            if admin_key == "admin123":
                messagebox.showinfo("Հաջողություն", "Ադմին հաստատումը հաջողվեց:")
                self.show_admin_menu()
            else:
                messagebox.showerror("Սխալ", "Սխալ ադմին ծածկագիր")

        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.grid(row=1, column=0, columnspan=2, pady=20)

        btn_login = tk.Button(btn_frame, text="Մուտք", command=do_login,
                              bg='#27ae60', fg='white', font=('Arial', 12), width=15)
        btn_login.pack(side=tk.LEFT, padx=10)

        btn_back = tk.Button(btn_frame, text="Վերադառնալ", command=self.show_main_menu,
                             bg='#95a5a6', fg='white', font=('Arial', 12), width=15)
        btn_back.pack(side=tk.LEFT, padx=10)

    def show_admin_menu(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#e74c3c', height=120)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        # ========== ԱԴՄԻՆԻ ՆԿԱՐ ==========
        photo_frame = tk.Frame(title_frame, bg='#e74c3c')
        photo_frame.pack(side=tk.LEFT, padx=20, pady=10)

        # Օգտագործել show_admin_photo ֆունկցիան
        photo_label = self.show_admin_photo(photo_frame, (100, 100))
        photo_label.pack()

        # ========== ԱՆՈՒՆԸ ==========
        name_frame = tk.Frame(title_frame, bg='#e74c3c')
        name_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

        title_label = tk.Label(name_frame,
                               text="🔧 ԱԴՄԻՆԻՍՏՐԱՏՈՐԻ ՄԵՆՅՈՒ",
                               font=('Arial', 18, 'bold'), bg='#e74c3c', fg='white')
        title_label.pack(expand=True)

        # ========== ՆԿԱՐԻ ԹԱՐՄԱՑՄԱՆ ԿՈԳԱԿ ==========
        btn_frame = tk.Frame(title_frame, bg='#e74c3c')
        btn_frame.pack(side=tk.RIGHT, padx=20, pady=10)

        def update_admin_photo_func():
            path = self.select_photo("Ընտրեք ադմինի նկարը")
            if path:
                # Պահպանել նկարը
                ext = os.path.splitext(path)[1]
                new_filename = f"admin_photo{ext}"
                new_path = os.path.join(self.photos_dir, new_filename)

                try:
                    shutil.copy2(path, new_path)
                    if update_admin_photo(new_path):
                        messagebox.showinfo("Հաջողություն", "Ադմինի նկարը հաջողությամբ թարմացվեց!")
                        self.show_admin_menu()  # Թարմացնել էկրանը
                    else:
                        messagebox.showerror("Սխալ", "Նկարը չթարմացվեց")
                except Exception as e:
                    messagebox.showerror("Սխալ", f"Նկարը չթարմացվեց: {e}")

        btn_update_photo = tk.Button(btn_frame, text="📷 Փոխել նկարը",
                                     command=update_admin_photo_func,
                                     bg='#f39c12', fg='white', font=('Arial', 10), width=15)
        btn_update_photo.pack()

        # ========== ՄԵՆՅՈՒ ==========
        buttons_frame = tk.Frame(self.root, bg='#f0f0f0')
        buttons_frame.pack(expand=True, pady=30)

        btn_style = {'font': ('Arial', 12, 'bold'), 'width': 25, 'height': 2}

        btn_register_doctor = tk.Button(buttons_frame, text="👨‍⚕️ Գրանցել նոր բժիշկ",
                                        command=self.show_doctor_registration,
                                        bg='#3498db', fg='white', **btn_style)
        btn_register_doctor.pack(pady=10)

        btn_view_doctors = tk.Button(buttons_frame, text="📋 Բոլոր բժիշկները",
                                     command=self.show_all_doctors,
                                     bg='#2ecc71', fg='white', **btn_style)
        btn_view_doctors.pack(pady=10)

        btn_delete_doctor = tk.Button(buttons_frame, text="🗑️ Հեռացնել բժիշկ",
                                      command=self.admin_delete_doctor,
                                      bg='#e74c3c', fg='white', **btn_style)
        btn_delete_doctor.pack(pady=10)

        btn_transfer_doctor = tk.Button(buttons_frame, text="🏥 Տեղափոխել բժիշկ",
                                        command=self.admin_transfer_doctor,
                                        bg='#e67e22', fg='white', **btn_style)
        btn_transfer_doctor.pack(pady=10)

        btn_add_hospital = tk.Button(buttons_frame, text="🏥 Ավելացնել հիվանդանոց",
                                     command=self.add_hospital,
                                     bg='#9b59b6', fg='white', **btn_style)
        btn_add_hospital.pack(pady=10)

        btn_statistics = tk.Button(buttons_frame, text="📊 Վիճակագրություն",
                                   command=self.show_statistics,
                                   bg='#1abc9c', fg='white', **btn_style)
        btn_statistics.pack(pady=10)

        btn_back = tk.Button(buttons_frame, text="🔙 Վերադառնալ",
                             command=self.show_main_menu,
                             bg='#95a5a6', fg='white', **btn_style)
        btn_back.pack(pady=10)

    def show_doctor_registration(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#3498db', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="📝 ԲԺՇԿԻ ԳՐԱՆՑՈՒՄ",
                               font=('Arial', 16, 'bold'), bg='#3498db', fg='white')
        title_label.pack(expand=True)

        hospitals = get_all_hospitals()

        if not hospitals:
            messagebox.showwarning("Ուշադրություն", "Հիվանդանոցներ չկան։ Խնդրում եմ նախ ավելացնել հիվանդանոց")
            self.show_admin_menu()
            return

        form_frame = tk.Frame(self.root, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(expand=True, padx=50, pady=30, fill=tk.BOTH)

        tk.Label(form_frame, text="Հիվանդանոց:", font=('Arial', 11), bg='white').grid(row=0, column=0, pady=5, padx=10,
                                                                                      sticky='e')
        hospital_var = tk.StringVar()
        hospital_combo = ttk.Combobox(form_frame, textvariable=hospital_var, values=[h[1] for h in hospitals], width=22)
        hospital_combo.grid(row=0, column=1, pady=5, padx=10)

        fields = [
            ("Անուն:", "entry"),
            ("Ազգանուն:", "entry"),
            ("Մասնագիտացում:", "entry"),
            ("Մուտքանուն:", "entry"),
            ("Գաղտնաբառ:", "password")
        ]

        entries = {}
        for i, (label_text, field_type) in enumerate(fields, start=1):
            tk.Label(form_frame, text=label_text, font=('Arial', 11), bg='white').grid(row=i, column=0, pady=5, padx=10,
                                                                                       sticky='e')
            entry = tk.Entry(form_frame, font=('Arial', 11), width=25)
            if field_type == "password":
                entry.config(show="*")
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[label_text] = entry

        photo_label = tk.Label(form_frame, text="📷 Նկար չի ընտրված",
                               font=('Arial', 10), bg='white', fg='gray')
        photo_label.grid(row=len(fields) + 1, column=0, columnspan=2, pady=5)

        self.photo_path = None

        def choose_photo():
            path = self.select_photo("Ընտրեք բժշկի նկարը")
            if path:
                self.photo_path = path
                photo_label.config(text=f"✅ {os.path.basename(path)}", fg='green')

        btn_photo = tk.Button(form_frame, text="📷 Ընտրել նկար",
                              command=choose_photo, bg='#f39c12', fg='white',
                              font=('Arial', 10), width=15)
        btn_photo.grid(row=len(fields) + 2, column=0, columnspan=2, pady=5)

        def do_register():
            if not hospital_var.get():
                messagebox.showerror("Սխալ", "Ընտրեք հիվանդանոց")
                return

            data = {label: entry.get().strip() for label, entry in entries.items()}

            if not all(data.values()):
                messagebox.showerror("Սխալ", "Լրացրեք բոլոր դաշտերը")
                return

            hospital_id = None
            for h in hospitals:
                if h[1] == hospital_var.get():
                    hospital_id = h[0]
                    break

            if not hospital_id:
                messagebox.showerror("Սխալ", "Սխալ հիվանդանոց")
                return

            result = register_doctor(
                data["Անուն:"], data["Ազգանուն:"], data["Մասնագիտացում:"],
                hospital_id, data["Մուտքանուն:"], data["Գաղտնաբառ:"], self.photo_path
            )

            if result:
                messagebox.showinfo("Հաջողություն",
                                    f"Բժիշկը գրանցվեց!\nԱնուն: {data['Անուն:']} {data['Ազգանուն:']}\nՄուտքանուն: {data['Մուտքանուն:']}")
                self.show_admin_menu()

        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.grid(row=len(fields) + 3, column=0, columnspan=2, pady=20)

        btn_register = tk.Button(btn_frame, text="Գրանցել", command=do_register,
                                 bg='#27ae60', fg='white', font=('Arial', 12), width=15)
        btn_register.pack(side=tk.LEFT, padx=10)

        btn_back = tk.Button(btn_frame, text="Վերադառնալ", command=self.show_admin_menu,
                             bg='#95a5a6', fg='white', font=('Arial', 12), width=15)
        btn_back.pack(side=tk.LEFT, padx=10)

    def show_all_doctors(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#2ecc71', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="📋 ԲՈԼՈՐ ԲԺԻՇԿՆԵՐԸ",
                               font=('Arial', 16, 'bold'), bg='#2ecc71', fg='white')
        title_label.pack(expand=True)

        display_frame = tk.Frame(self.root, bg='white')
        display_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            self.show_admin_menu()
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT d.doctor_id, d.first_name, d.last_name, d.specialization, 
                   h.name as hospital_name
            FROM doctors d
            LEFT JOIN hospitals h ON d.hospital_id = h.hospital_id
            ORDER BY d.doctor_id
        """)
        doctors = cursor.fetchall()
        cursor.close()

        if doctors:
            text_area = tk.Text(display_frame, font=('Arial', 11), wrap=tk.WORD)
            text_area.pack(fill=tk.BOTH, expand=True)

            for d in doctors:
                text_area.insert(tk.END, f"🆔 ID: {d[0]}\n")
                text_area.insert(tk.END, f"👨‍⚕️ {d[1]} {d[2]}\n")
                text_area.insert(tk.END, f"🔬 {d[3]}\n")
                text_area.insert(tk.END, f"🏥 {d[4] or 'Նշված չէ'}\n")
                text_area.insert(tk.END, "-" * 40 + "\n\n")

            text_area.config(state=tk.DISABLED)
        else:
            tk.Label(display_frame, text="⚠️ Բժիշկներ չկան",
                     font=('Arial', 14), bg='white').pack(expand=True)

        btn_back = tk.Button(self.root, text="Վերադառնալ", command=self.show_admin_menu,
                             bg='#95a5a6', fg='white', font=('Arial', 12), width=15)
        btn_back.pack(pady=10)

    def admin_delete_doctor(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        cursor = databaseConnection.get_cursor()
        cursor.execute("""
            SELECT d.doctor_id, d.first_name, d.last_name, d.specialization, h.name
            FROM doctors d
            LEFT JOIN hospitals h ON d.hospital_id = h.hospital_id
            ORDER BY d.doctor_id
        """)
        doctors = cursor.fetchall()
        cursor.close()

        if not doctors:
            messagebox.showwarning("Ուշադրություն", "Բժիշկներ չկան")
            return

        window = tk.Toplevel(self.root)
        window.title("Հեռացնել բժիշկ")
        window.geometry("500x400")
        window.configure(bg='#f0f0f0')

        tk.Label(window, text="Ընտրեք բժիշկը հեռացնելու համար:",
                 font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(pady=10)

        doctor_listbox = tk.Listbox(window, height=10, font=('Arial', 11))
        doctor_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        doctors_dict = {}
        for d in doctors:
            display_text = f"{d[1]} {d[2]} - {d[3]} ({d[4] or 'Հիվանդանոց չկա'})"
            doctor_listbox.insert(tk.END, display_text)
            doctors_dict[display_text] = d[0]

        def confirm_delete():
            if not doctor_listbox.curselection():
                messagebox.showerror("Սխալ", "Ընտրեք բժիշկ")
                return

            selected = doctor_listbox.get(doctor_listbox.curselection())
            doctor_id = doctors_dict[selected]

            if messagebox.askyesno("Հաստատում", f"Համոզված եք, որ ցանկանում եք հեռացնել {selected} բժշկին?"):
                if delete_doctor(doctor_id):
                    messagebox.showinfo("Հաջողություն", f"{selected} բժիշկը հաջողությամբ հեռացվեց")
                    window.destroy()
                else:
                    messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")

        tk.Button(window, text="Հեռացնել", command=confirm_delete,
                  bg='#e74c3c', fg='white', font=('Arial', 12)).pack(pady=10)

    def admin_transfer_doctor(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            return

        try:
            cursor = databaseConnection.get_cursor()
            cursor.execute("""
                SELECT d.doctor_id, d.first_name, d.last_name, d.specialization, h.name
                FROM doctors d
                LEFT JOIN hospitals h ON d.hospital_id = h.hospital_id
                ORDER BY d.doctor_id
            """)
            doctors = cursor.fetchall()
            cursor.close()
        except mysql.connector.Error as err:
            messagebox.showerror("Սխալ", f"Տվյալների բազայի սխալ: {err}")
            return

        if not doctors:
            messagebox.showwarning("Ուշադրություն", "Բժիշկներ չկան")
            return

        step1_window = tk.Toplevel(self.root)
        step1_window.title("Տեղափոխել բժիշկ - Քայլ 1")
        step1_window.geometry("500x450")
        step1_window.configure(bg='#f0f0f0')

        tk.Label(step1_window, text="1️⃣ Ընտրեք բժիշկը տեղափոխելու համար:",
                 font=('Arial', 14, 'bold'), bg='#f0f0f0').pack(pady=20)

        doctor_listbox = tk.Listbox(step1_window, height=12, font=('Arial', 11))
        doctor_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        doctors_dict = {}
        for d in doctors:
            display_text = f"{d[1]} {d[2]} - {d[3]} ({d[4] or 'Հիվանդանոց չկա'})"
            doctor_listbox.insert(tk.END, display_text)
            doctors_dict[display_text] = d[0]

        selected_doctor = None
        selected_doctor_id = None

        def select_doctor():
            nonlocal selected_doctor, selected_doctor_id

            if not doctor_listbox.curselection():
                messagebox.showerror("Սխալ", "Ընտրեք բժիշկ")
                return

            selected_doctor = doctor_listbox.get(doctor_listbox.curselection())
            selected_doctor_id = doctors_dict[selected_doctor]

            current_hospital = None
            for d in doctors:
                if d[0] == selected_doctor_id:
                    current_hospital = d[4]
                    break

            step1_window.destroy()

            hospitals = get_all_hospitals()
            if not hospitals:
                messagebox.showwarning("Ուշադրություն", "Հիվանդանոցներ չկան")
                return

            step2_window = tk.Toplevel(self.root)
            step2_window.title("Տեղափոխել բժիշկ - Քայլ 2")
            step2_window.geometry("500x450")
            step2_window.configure(bg='#f0f0f0')

            tk.Label(step2_window,
                     text=f"2️⃣ Ընտրեք նոր հիվանդանոցը {selected_doctor}-ի համար:",
                     font=('Arial', 14, 'bold'), bg='#f0f0f0', wraplength=450).pack(pady=20)

            if current_hospital:
                tk.Label(step2_window,
                         text=f"📍 Ներկայիս հիվանդանոցը: {current_hospital}",
                         font=('Arial', 11), bg='#f0f0f0', fg='blue').pack(pady=5)

            hospital_listbox = tk.Listbox(step2_window, height=10, font=('Arial', 11))
            hospital_listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

            hospitals_dict = {}
            for h in hospitals:
                if h[1] == current_hospital:
                    display_text = f"🔵 {h[1]} (ներկայիս)"
                else:
                    display_text = h[1]
                hospital_listbox.insert(tk.END, display_text)
                hospitals_dict[display_text] = h[0]

            def transfer():
                if not hospital_listbox.curselection():
                    messagebox.showerror("Սխալ", "Ընտրեք հիվանդանոց")
                    return

                new_hospital = hospital_listbox.get(hospital_listbox.curselection())
                new_hospital_id = hospitals_dict[new_hospital]
                clean_hospital_name = new_hospital.replace("🔵 ", "").replace(" (ներկայիս)", "")

                if current_hospital == clean_hospital_name:
                    messagebox.showinfo("Տեղեկատվություն", f"Բժիշկն արդեն {clean_hospital_name} հիվանդանոցում է")
                    return

                if not messagebox.askyesno("Հաստատում",
                                           f"Համոզված եք, որ ցանկանում եք {selected_doctor} բժշկին տեղափոխել {clean_hospital_name}?"):
                    return

                try:
                    cursor = databaseConnection.get_cursor()
                    cursor.execute("UPDATE doctors SET hospital_id = %s WHERE doctor_id = %s",
                                   (new_hospital_id, selected_doctor_id))
                    databaseConnection.commit()
                    cursor.close()

                    messagebox.showinfo("Հաջողություն", f"Բժիշկը հաջողությամբ տեղափոխվեց {clean_hospital_name}")
                    step2_window.destroy()

                except mysql.connector.Error as err:
                    databaseConnection.rollback()
                    messagebox.showerror("Սխալ", f"Տեխնիկական խնդիր: {err}")

            tk.Button(step2_window, text="✅ Տեղափոխել", command=transfer,
                      bg='#27ae60', fg='white', font=('Arial', 12), width=20).pack(pady=15)

            tk.Button(step2_window, text="❌ Չեղարկել", command=step2_window.destroy,
                      bg='#95a5a6', fg='white', font=('Arial', 12), width=20).pack(pady=5)

        tk.Button(step1_window, text="✅ Հաջորդ →", command=select_doctor,
                  bg='#27ae60', fg='white', font=('Arial', 12), width=20).pack(pady=15)

        tk.Button(step1_window, text="❌ Չեղարկել", command=step1_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12), width=20).pack(pady=5)

    def add_hospital(self):
        self.clear_window()

        title_frame = tk.Frame(self.root, bg='#e67e22', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(title_frame, text="🏥 ԱՎԵԼԱՑՆԵԼ ՀԻՎԱՆԴԱՆՈՑ",
                               font=('Arial', 16, 'bold'), bg='#e67e22', fg='white')
        title_label.pack(expand=True)

        form_frame = tk.Frame(self.root, bg='white', relief=tk.RAISED, bd=2)
        form_frame.pack(expand=True, padx=50, pady=50, fill=tk.BOTH)

        fields = [
            ("Հիվանդանոցի անուն:", "entry"),
            ("Հասցե:", "entry"),
            ("Հեռախոս:", "entry")
        ]

        entries = {}
        for i, (label_text, field_type) in enumerate(fields):
            tk.Label(form_frame, text=label_text, font=('Arial', 11), bg='white').grid(row=i, column=0, pady=10,
                                                                                       padx=20, sticky='e')
            entry = tk.Entry(form_frame, font=('Arial', 11), width=30)
            entry.grid(row=i, column=1, pady=10, padx=20)
            entries[label_text] = entry

        def do_add():
            data = {label: entry.get().strip() for label, entry in entries.items()}

            if not data["Հիվանդանոցի անուն:"]:
                messagebox.showerror("Սխալ", "Հիվանդանոցի անունը պարտադիր է")
                return

            if not databaseConnection.is_connected():
                messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
                return

            cursor = databaseConnection.get_cursor()
            try:
                cursor.execute("INSERT INTO hospitals (name, address, phone) VALUES (%s, %s, %s)",
                               (data["Հիվանդանոցի անուն:"], data["Հասցե:"], data["Հեռախոս:"]))
                databaseConnection.commit()
                messagebox.showinfo("Հաջողություն", f"'{data['Հիվանդանոցի անուն:']}' հիվանդանոցը ավելացվեց")
                self.show_admin_menu()
            except mysql.connector.Error as err:
                messagebox.showerror("Սխալ", f"Տվյալների բազայի սխալ: {err}")
            finally:
                cursor.close()

        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)

        btn_add = tk.Button(btn_frame, text="Ավելացնել", command=do_add,
                            bg='#27ae60', fg='white', font=('Arial', 12), width=15)
        btn_add.pack(side=tk.LEFT, padx=10)

        btn_back = tk.Button(btn_frame, text="Վերադառնալ", command=self.show_admin_menu,
                             bg='#95a5a6', fg='white', font=('Arial', 12), width=15)
        btn_back.pack(side=tk.LEFT, padx=10)

    def show_statistics(self):
        if not databaseConnection.is_connected():
            messagebox.showerror("Սխալ", "Տեխնիկական խնդիր")
            self.show_admin_menu()
            return

        cursor = databaseConnection.get_cursor()

        cursor.execute("SELECT COUNT(*) FROM patients")
        patients = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM doctors")
        doctors = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM hospitals")
        hospitals = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM diagnosis")
        diagnoses = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM doctor_patient")
        connections = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM appointments")
        appointments = cursor.fetchone()[0]

        cursor.close()

        display_window = tk.Toplevel(self.root)
        display_window.title("Վիճակագրություն")
        display_window.geometry("500x400")
        display_window.configure(bg='#f0f0f0')

        tk.Label(display_window, text="📊 ՎԻՃԱԿԱԳՐՈՒԹՅՈՒՆ",
                 font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=20)

        stats_frame = tk.Frame(display_window, bg='white', relief=tk.RAISED, bd=2)
        stats_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)

        stats = [
            ("👥 Հիվանդներ:", patients),
            ("👨‍⚕️ Բժիշկներ:", doctors),
            ("🏥 Հիվանդանոցներ:", hospitals),
            ("📝 Ախտորոշումներ:", diagnoses),
            ("🔗 Բժիշկ-Հիվանդ կապեր:", connections),
            ("📅 Հերթագրումներ:", appointments)
        ]

        for i, (label, value) in enumerate(stats):
            tk.Label(stats_frame, text=label, font=('Arial', 12, 'bold'),
                     bg='white').grid(row=i, column=0, pady=10, padx=20, sticky='w')
            tk.Label(stats_frame, text=str(value), font=('Arial', 12),
                     bg='white').grid(row=i, column=1, pady=10, padx=20, sticky='e')

        tk.Button(display_window, text="Փակել", command=display_window.destroy,
                  bg='#95a5a6', fg='white', font=('Arial', 12)).pack(pady=10)

    def load_admin_photo(self, size=(120, 120)):
        """Բեռնում է ադմինի նկարը"""
        photo_path = get_admin_photo()
        if not photo_path or not os.path.exists(photo_path):
            return None
        try:
            image = Image.open(photo_path)
            image = image.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(image)
        except Exception as e:
            print(f"Ադմինի նկարի բեռնման սխալ: {e}")
            return None

    def show_admin_photo(self, parent, size=(120, 120)):
        """Ցույց է տալիս ադմինի նկարը Label-ում"""
        photo = self.load_admin_photo(size)
        if photo:
            label = tk.Label(parent, image=photo, bg='white', relief=tk.RAISED, bd=2)
            label.image = photo
            return label
        else:
            label = tk.Label(parent, text="👤", font=('Arial', 50), bg='white', width=4, height=2, relief=tk.RAISED,
                             bd=2)
            return label

if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalApp(root)
    root.mainloop()