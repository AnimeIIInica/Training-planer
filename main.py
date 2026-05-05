import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "data.json"

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("700x500")

        # Поля ввода
        tk.Label(root, text="Дата (ГГГГ-ММ-ДД):").pack(pady=5)
        self.date_entry = tk.Entry(root)
        self.date_entry.pack()

        tk.Label(root, text="Тип тренировки:").pack(pady=5)
        self.type_entry = tk.Entry(root)
        self.type_entry.pack()

        tk.Label(root, text="Длительность (мин):").pack(pady=5)
        self.duration_entry = tk.Entry(root)
        self.duration_entry.pack()

        tk.Button(root, text="Добавить тренировку", command=self.add_training).pack(pady=10)

        # Фильтры
        filter_frame = tk.Frame(root)
        filter_frame.pack(pady=10)

        tk.Label(filter_frame, text="Фильтр по типу:").grid(row=0, column=0)
        self.filter_type = tk.Entry(filter_frame)
        self.filter_type.grid(row=0, column=1)
        tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(row=0, column=2)

        tk.Label(filter_frame, text="Фильтр по дате:").grid(row=1, column=0)
        self.filter_date = tk.Entry(filter_frame)
        self.filter_date.grid(row=1, column=1)
        tk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filter).grid(row=1, column=2)

        # Таблица
        self.tree = ttk.Treeview(root, columns=("date", "type", "duration"), show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")
        self.tree.pack(expand=True, fill="both")

        self.trainings = []
        self.load_data()
        self.refresh_table()

    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def add_training(self):
        date = self.date_entry.get().strip()
        training_type = self.type_entry.get().strip()
        duration = self.duration_entry.get().strip()

        if not date or not training_type or not duration:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return

        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты. Используйте ГГГГ-ММ-ДД")
            return

        try:
            duration = float(duration)
            if duration <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом")
            return

        self.trainings.append({
            "date": date,
            "type": training_type,
            "duration": duration
        })

        self.save_data()
        self.refresh_table()
        self.clear_entries()

    def clear_entries(self):
        self.date_entry.delete(0, tk.END)
        self.type_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        filtered = self.apply_filter_logic()
        for t in filtered:
            self.tree.insert("", tk.END, values=(t["date"], t["type"], t["duration"]))

    def apply_filter_logic(self):
        filter_type = self.filter_type.get().strip().lower()
        filter_date = self.filter_date.get().strip()

        filtered = self.trainings
        if filter_type:
            filtered = [t for t in filtered if filter_type in t["type"].lower()]
        if filter_date:
            filtered = [t for t in filtered if t["date"] == filter_date]

        return filtered

    def apply_filter(self):
        self.refresh_table()

    def reset_filter(self):
        self.filter_type.delete(0, tk.END)
        self.filter_date.delete(0, tk.END)
        self.refresh_table()

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.trainings, f, indent=4, ensure_ascii=False)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.trainings = json.load(f)

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()
