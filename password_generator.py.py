import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
import json
import os
from datetime import datetime

class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("650x550")
        self.root.resizable(False, False)

        # Настройки по умолчанию
        self.password_length = tk.IntVar(value=12)
        self.use_lowercase = tk.BooleanVar(value=True)
        self.use_uppercase = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_special = tk.BooleanVar(value=True)

        # История
        self.history_file = "history.json"
        self.history = self.load_history()

        # Создание интерфейса
        self.create_widgets()
        self.update_history_table()

    def create_widgets(self):
        # Рамка настроек
        frame_settings = tk.LabelFrame(self.root, text="Настройки пароля", padx=15, pady=15)
        frame_settings.pack(fill="x", padx=10, pady=5)

        # Ползунок длины пароля
        tk.Label(frame_settings, text="Длина пароля:").grid(row=0, column=0, sticky="w", pady=5)
        self.length_scale = tk.Scale(frame_settings, from_=4, to=32, orient="horizontal",
                                      variable=self.password_length, length=300)
        self.length_scale.grid(row=0, column=1, padx=10, pady=5)
        self.length_label = tk.Label(frame_settings, text="12")
        self.length_label.grid(row=0, column=2, padx=5)
        self.length_scale.configure(command=lambda x: self.length_label.config(text=str(int(float(x)))))

        # Чекбоксы
        tk.Checkbutton(frame_settings, text="Строчные буквы (a-z)", variable=self.use_lowercase).grid(row=1, column=0, sticky="w", pady=2)
        tk.Checkbutton(frame_settings, text="Заглавные буквы (A-Z)", variable=self.use_uppercase).grid(row=2, column=0, sticky="w", pady=2)
        tk.Checkbutton(frame_settings, text="Цифры (0-9)", variable=self.use_digits).grid(row=3, column=0, sticky="w", pady=2)
        tk.Checkbutton(frame_settings, text="Спецсимволы (!@#$%^&*)", variable=self.use_special).grid(row=4, column=0, sticky="w", pady=2)

        # Кнопка генерации
        self.generate_btn = tk.Button(frame_settings, text="Сгенерировать пароль", command=self.generate_password,
                                       bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.generate_btn.grid(row=5, column=0, columnspan=3, pady=15)

        # Поле с паролем
        self.password_var = tk.StringVar()
        self.password_entry = tk.Entry(frame_settings, textvariable=self.password_var, font=("Courier", 12), width=35)
        self.password_entry.grid(row=6, column=0, columnspan=3, pady=5)

        # Кнопка копирования
        self.copy_btn = tk.Button(frame_settings, text="Копировать в буфер", command=self.copy_to_clipboard)
        self.copy_btn.grid(row=7, column=0, columnspan=3, pady=5)

        # Таблица истории
        frame_history = tk.LabelFrame(self.root, text="История паролей", padx=10, pady=10)
        frame_history.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("Дата", "Длина", "Пароль")
        self.history_tree = ttk.Treeview(frame_history, columns=columns, show="headings", height=10)

        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=150)

        scrollbar = ttk.Scrollbar(frame_history, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)

        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка очистки истории
        self.clear_btn = tk.Button(self.root, text="Очистить историю", command=self.clear_history, bg="#ffcccc")
        self.clear_btn.pack(pady=5)

    def generate_password(self):
        """Генерация пароля на основе выбранных опций"""
        length = self.password_length.get()

        # Проверка корректности ввода
        if length < 4:
            messagebox.showwarning("Слишком короткий", "Минимальная длина пароля: 4 символа")
            return
        if length > 32:
            messagebox.showwarning("Слишком длинный", "Максимальная длина пароля: 32 символа")
            return

        # Сбор символов для генерации
        characters = ""
        if self.use_lowercase.get():
            characters += string.ascii_lowercase
        if self.use_uppercase.get():
            characters += string.ascii_uppercase
        if self.use_digits.get():
            characters += string.digits
        if self.use_special.get():
            characters += "!@#$%^&*"

        # Проверка, что выбран хотя бы один тип символов
        if not characters:
            messagebox.showwarning("Нет символов", "Выберите хотя бы один тип символов")
            return

        # Генерация пароля
        password = ''.join(random.choice(characters) for _ in range(length))

        # Отображение пароля
        self.password_var.set(password)

        # Сохранение в историю
        self.add_to_history(password, length)

    def add_to_history(self, password, length):
        """Добавление пароля в историю"""
        record = {
            "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "length": length,
            "password": password
        }
        self.history.append(record)
        self.save_history()
        self.update_history_table()

    def update_history_table(self):
        """Обновление таблицы истории"""
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)

        # Показать последние 20 паролей (новые сверху)
        for record in reversed(self.history[-20:]):
            # Маскируем пароль для отображения (показываем только первые 4 и последние 4 символа)
            pwd = record["password"]
            if len(pwd) > 8:
                masked = pwd[:4] + "..." + pwd[-4:]
            else:
                masked = "*" * len(pwd)

            self.history_tree.insert("", "end", values=(
                record["datetime"],
                record["length"],
                masked
            ))

    def save_history(self):
        """Сохранение истории в JSON"""
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=4, ensure_ascii=False)

    def load_history(self):
        """Загрузка истории из JSON"""
        if os.path.exists(self.history_file):
            with open(self.history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def clear_history(self):
        """Очистка истории"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history()
            self.update_history_table()

    def copy_to_clipboard(self):
        """Копирование пароля в буфер обмена"""
        password = self.password_var.get()
        if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена!")
        else:
            messagebox.showwarning("Нет пароля", "Сначала сгенерируйте пароль")

# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGenerator(root)
    root.mainloop()
