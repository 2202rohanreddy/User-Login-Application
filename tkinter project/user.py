import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import mysql.connector  # Import the necessary library

# --- Database Configuration ---
DB_CONFIG = {
    "host": "localhost",
    "user": "your_mysql_user",  # <-- CHANGE THIS
    "password": "your_mysql_password",  # <-- CHANGE THIS
    "database": "user_data_db"
}


# -----------------------------

class MyApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("User Login with DB")
        self.geometry("800x600")
        self.resizable(False, False)

        # Initialize DB connection (will connect later in a method)
        self.db_conn = None
        self.connect_db()

        # Load and resize the background image (Ensure 'background.png' exists)
        self.bg_image = self.load_image("background.png", (800, 600))

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (FirstPage, SecondPage, ThirdPage):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("FirstPage")

        # Ensure database connection is closed when app exits
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def connect_db(self):
        try:
            self.db_conn = mysql.connector.connect(**DB_CONFIG)
            print("Successfully connected to MySQL database!")
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Failed to connect to MySQL: {err}")
            self.db_conn = None

    def on_closing(self):
        if self.db_conn and self.db_conn.is_connected():
            self.db_conn.close()
            print("MySQL connection closed.")
        self.destroy()

    def load_image(self, path, size):
        try:
            image = Image.open(path)
            image = image.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(image)
        except FileNotFoundError:
            # Fallback if image not found
            print(f"Image file not found: {path}. Using default color.")
            return None

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()


# --- FirstPage, SecondPage, ThirdPage classes follow ---

class FirstPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Set background
        bg_label = tk.Label(self, image=controller.bg_image, bg='lightgray')
        if controller.bg_image:
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.config(bg='lightgray')  # Default background color

        ui_frame = tk.Frame(self, bg='white', bd=2, relief='flat')
        ui_frame.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.4, relheight=0.3)

        title_label = tk.Label(ui_frame, text="User Login", font=("Arial", 24, "bold"), bg="white")
        title_label.pack(pady=10)

        label_id = tk.Label(ui_frame, text="Enter User ID:", font=("Arial", 12), bg="white")
        label_id.pack(pady=(0, 5))
        self.entry_id = tk.Entry(ui_frame, width=30, font=("Arial", 12))
        self.entry_id.pack(pady=(0, 10))

        next_button = tk.Button(ui_frame, text="Next", command=self.go_to_next, font=("Arial", 12))
        next_button.pack()

    def go_to_next(self):
        user_id = self.entry_id.get().strip()
        if user_id:
            # Store the ID temporarily for the next page to use
            self.controller.user_id_temp = user_id
            self.controller.show_frame("SecondPage")
        else:
            messagebox.showwarning("Input Error", "User ID cannot be empty.")


class SecondPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        bg_label = tk.Label(self, image=controller.bg_image, bg='lightgray')
        if controller.bg_image:
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.config(bg='lightgray')

        ui_frame = tk.Frame(self, bg='white', bd=2, relief='flat')
        ui_frame.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.4, relheight=0.6)

        title_label = tk.Label(ui_frame, text="User Details", font=("Arial", 24, "bold"), bg="white")
        title_label.pack(pady=10)

        # Input fields for name, contact, age, sex
        fields = ["Name:", "Contact No:", "Age:", "Sex:"]
        self.entries = {}
        for field in fields:
            label = tk.Label(ui_frame, text=field, font=("Arial", 10), bg="white")
            label.pack(anchor='w', padx=40, pady=(5, 0))
            if field == "Sex:":
                self.sex_var = tk.StringVar(self)
                self.sex_var.set("Select")
                sex_options = ["Select", "Male", "Female", "Other"]
                entry = tk.OptionMenu(ui_frame, self.sex_var, *sex_options)
                entry.config(font=("Arial", 10))
                entry.pack(fill='x', padx=40)
                self.entries[field] = self.sex_var
            else:
                entry = tk.Entry(ui_frame, width=30, font=("Arial", 10))
                entry.pack(fill='x', padx=40)
                self.entries[field] = entry

        submit_button = tk.Button(ui_frame, text="Submit", command=self.validate_and_submit, font=("Arial", 12, "bold"))
        submit_button.pack(pady=20)

    def save_user_data(self, user_id, name, contact, age, sex):
        if not self.controller.db_conn or not self.controller.db_conn.is_connected():
            messagebox.showerror("DB Error", "Database connection lost. Cannot save data.")
            return False

        cursor = self.controller.db_conn.cursor()
        query = """
        INSERT INTO user_info (user_id, name, contact_no, age, sex)
        VALUES (%s, %s, %s, %s, %s)
        """
        values = (user_id, name, contact, age, sex)

        try:
            cursor.execute(query, values)
            self.controller.db_conn.commit()
            cursor.close()
            return True
        except mysql.connector.Error as err:
            messagebox.showerror("Database Insert Error", f"Failed to insert data: {err}")
            cursor.close()
            return False

    def validate_and_submit(self):
        user_id = getattr(self.controller, 'user_id_temp', None)
        if not user_id:
            messagebox.showerror("Error", "User ID not set. Please go back to the first page.")
            self.controller.show_frame("FirstPage")
            return

        name = self.entries["Name:"].get().strip()
        contact = self.entries["Contact No:"].get().strip()
        age = self.entries["Age:"].get().strip()
        sex = self.sex_var.get()

        # Validation checks
        if not all([name, contact, age]) or sex == "Select":
            messagebox.showerror("Input Error", "All fields are required.")
            return

        if not contact.isdigit() or len(contact) != 10:
            messagebox.showerror("Input Error", "Contact number must be exactly 10 digits.")
            return

        if not age.isdigit() or not (10 <= int(age) <= 99):
            messagebox.showerror("Input Error", "Age must be a 2-digit number (10-99).")
            return

        # Attempt to save data to MySQL
        if self.save_user_data(user_id, name, contact, age, sex):
            messagebox.showinfo("Success", "User data saved successfully!")
            self.controller.show_frame("ThirdPage")


class ThirdPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        bg_label = tk.Label(self, image=controller.bg_image, bg='lightgray')
        if controller.bg_image:
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            self.config(bg='lightgray')

        ui_frame = tk.Frame(self, bg='white', bd=2, relief='flat')
        ui_frame.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.4, relheight=0.3)

        message_label = tk.Label(ui_frame, text="Login Successful!", font=("Arial", 18, "bold"), bg="white", fg="green")
        message_label.pack(pady=10)

        congratulations_label = tk.Label(ui_frame, text="Data Saved to MySQL!", font=("Arial", 14), bg="white")
        congratulations_label.pack(pady=5)

        restart_button = tk.Button(ui_frame, text="Restart", command=self.restart_app, font=("Arial", 12, "bold"))
        restart_button.pack(pady=20)

    def restart_app(self):
        # Return to the first page and clear all entry fields
        self.controller.show_frame("FirstPage")

        # Clear entries on Page 1
        self.controller.frames["FirstPage"].entry_id.delete(0, tk.END)

        # Clear entries on Page 2
        second_page = self.controller.frames["SecondPage"]
        second_page.entries["Name:"].delete(0, tk.END)
        second_page.entries["Contact No:"].delete(0, tk.END)
        second_page.entries["Age:"].delete(0, tk.END)
        second_page.sex_var.set("Select")


if __name__ == "__main__":
    app = MyApp()
    app.mainloop()