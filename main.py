import tkinter as tk
from tkinter import ttk, messagebox
import oracledb

# ============= DATABASE CONNECTION =============
def get_connection():
    try:
        connection = oracledb.connect(
            user="streetlight_admin",
            password="Password123!",
            host="127.0.0.1",
            port=1521,
            service_name="xe"
        )
        return connection
    except Exception as e:
        messagebox.showerror("Database Error", f"Connection failed: {e}")
        return None

# ============= STREET LIGHT CRUD =============
class StreetLightTab:
    def __init__(self, parent):
        self.parent = parent
        self.create_widgets()
        self.read_records()
    
    def create_widgets(self):
        # حقول الإدخال
        tk.Label(self.parent, text="Pole Number", font=("Arial", 10, "bold")).grid(row=0, column=0, pady=5, padx=5)
        self.entry_pole = tk.Entry(self.parent, width=30)
        self.entry_pole.grid(row=0, column=1, pady=5)
        
        tk.Label(self.parent, text="Location", font=("Arial", 10, "bold")).grid(row=1, column=0, pady=5, padx=5)
        self.entry_location = tk.Entry(self.parent, width=30)
        self.entry_location.grid(row=1, column=1, pady=5)
        
        tk.Label(self.parent, text="Status", font=("Arial", 10, "bold")).grid(row=2, column=0, pady=5, padx=5)
        self.entry_status = tk.Entry(self.parent, width=30)
        self.entry_status.grid(row=2, column=1, pady=5)
        
        # أزرار
        btn_frame = tk.Frame(self.parent)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        tk.Button(btn_frame, text="Create", bg="green", fg="white", command=self.create_record).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Update", bg="blue", fg="white", command=self.update_record).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Delete", bg="red", fg="white", command=self.delete_record).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Refresh", bg="gray", fg="white", command=self.read_records).pack(side=tk.LEFT, padx=5)
        
        # قائمة العرض
        tk.Label(self.parent, text="Street Lights List:", font=("Arial", 10, "bold")).grid(row=4, column=0, columnspan=2, pady=5)
        
        frame_list = tk.Frame(self.parent)
        frame_list.grid(row=5, column=0, columnspan=2, pady=5)
        
        scrollbar = tk.Scrollbar(frame_list)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(frame_list, width=80, height=15, yscrollcommand=scrollbar.set)
        self.listbox.pack(side=tk.LEFT)
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<<ListboxSelect>>", self.select_record)
    
    def create_record(self):
        pole = self.entry_pole.get()
        location = self.entry_location.get()
        status = self.entry_status.get()
        
        if not pole or not location:
            messagebox.showerror("Error", "Pole Number and Location are required")
            return
        
        try:
            conn = get_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT MAX(LIGHT_ID) FROM STREET_LIGHT")
                result = cursor.fetchone()
                new_id = (result[0] or 0) + 1
                
                cursor.execute("""
                    INSERT INTO STREET_LIGHT (LIGHT_ID, POLE_NUMBER, LOCATION, INSTALLATION_DATE, STATUS)
                    VALUES (:1, :2, :3, SYSDATE, :4)
                """, (new_id, pole, location, status))
                conn.commit()
                messagebox.showinfo("Success", "Record Added!")
                self.clear_fields()
                self.read_records()
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def read_records(self):
        self.listbox.delete(0, tk.END)
        try:
            conn = get_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT LIGHT_ID, POLE_NUMBER, LOCATION, STATUS FROM STREET_LIGHT")
                for row in cursor.fetchall():
                    self.listbox.insert(tk.END, f"ID: {row[0]}, Pole: {row[1]}, Location: {row[2]}, Status: {row[3]}")
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def update_record(self):
        selected = self.listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Select a record to update")
            return
        
        text = self.listbox.get(selected[0])
        light_id = int(text.split(",")[0].split(": ")[1])
        
        try:
            conn = get_connection()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE STREET_LIGHT SET POLE_NUMBER=:1, LOCATION=:2, STATUS=:3 WHERE LIGHT_ID=:4
                """, (self.entry_pole.get(), self.entry_location.get(), self.entry_status.get(), light_id))
                conn.commit()
                messagebox.showinfo("Success", "Record Updated!")
                self.clear_fields()
                self.read_records()
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def delete_record(self):
        selected = self.listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Select a record to delete")
            return
        
        text = self.listbox.get(selected[0])
        light_id = int(text.split(",")[0].split(": ")[1])
        
        if messagebox.askyesno("Confirm", "Delete this record?"):
            try:
                conn = get_connection()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM STREET_LIGHT WHERE LIGHT_ID=:1", (light_id,))
                    conn.commit()
                    messagebox.showinfo("Success", "Record Deleted!")
                    self.clear_fields()
                    self.read_records()
                    conn.close()
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def select_record(self, event):
        selected = self.listbox.curselection()
        if selected:
            text = self.listbox.get(selected[0])
            parts = text.split(", ")
            self.clear_fields()
            self.entry_pole.insert(0, parts[1].split(": ")[1])
            self.entry_location.insert(0, parts[2].split(": ")[1])
            self.entry_status.insert(0, parts[3].split(": ")[1])
    
    def clear_fields(self):
        self.entry_pole.delete(0, tk.END)
        self.entry_location.delete(0, tk.END)
        self.entry_status.delete(0, tk.END)


# ============= MAIN APPLICATION WITH TABS =============
class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Street Light Management System - Complete")
        self.root.geometry("800x600")
        
        # إنشاء التبويبات
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # تبويب أعمدة الإنارة
        self.street_light_tab = tk.Frame(self.notebook)
        self.notebook.add(self.street_light_tab, text="💡 Street Lights")
        self.street_light = StreetLightTab(self.street_light_tab)
        
        # تبويب المصابيح
        self.bulb_tab = tk.Frame(self.notebook)
        self.notebook.add(self.bulb_tab, text="💎 Bulbs")
        tk.Label(self.bulb_tab, text="Bulb Management - قريباً", font=("Arial", 16)).pack(pady=50)
        
        # تبويب الفنيين
        self.tech_tab = tk.Frame(self.notebook)
        self.notebook.add(self.tech_tab, text="👨‍🔧 Technicians")
        tk.Label(self.tech_tab, text="Technician Management - قريباً", font=("Arial", 16)).pack(pady=50)
        
        # تبويب تذاكر الصيانة
        self.repair_tab = tk.Frame(self.notebook)
        self.notebook.add(self.repair_tab, text="🎫 Repair Tickets")
        tk.Label(self.repair_tab, text="Repair Tickets - قريباً", font=("Arial", 16)).pack(pady=50)

# ============= RUN APPLICATION =============
if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()
