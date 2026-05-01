import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "books.json"


class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker")
        self.root.geometry("800x550")

        self.books = []

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        title_label = tk.Label(
            self.root,
            text="Book Tracker — Трекер прочитанных книг",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        form_frame = tk.LabelFrame(self.root, text="Добавление книги", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(form_frame, text="Название книги:").grid(row=0, column=0, sticky="w")
        tk.Label(form_frame, text="Автор:").grid(row=1, column=0, sticky="w")
        tk.Label(form_frame, text="Жанр:").grid(row=2, column=0, sticky="w")
        tk.Label(form_frame, text="Количество страниц:").grid(row=3, column=0, sticky="w")

        self.title_entry = tk.Entry(form_frame, width=40)
        self.author_entry = tk.Entry(form_frame, width=40)
        self.genre_entry = tk.Entry(form_frame, width=40)
        self.pages_entry = tk.Entry(form_frame, width=40)

        self.title_entry.grid(row=0, column=1, padx=10, pady=3)
        self.author_entry.grid(row=1, column=1, padx=10, pady=3)
        self.genre_entry.grid(row=2, column=1, padx=10, pady=3)
        self.pages_entry.grid(row=3, column=1, padx=10, pady=3)

        add_button = tk.Button(
            form_frame,
            text="Добавить книгу",
            command=self.add_book
        )
        add_button.grid(row=4, column=0, columnspan=2, pady=8)

        filter_frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(filter_frame, text="Жанр:").grid(row=0, column=0, sticky="w")
        self.filter_genre_entry = tk.Entry(filter_frame, width=25)
        self.filter_genre_entry.grid(row=0, column=1, padx=5)

        tk.Label(filter_frame, text="Страниц больше чем:").grid(row=0, column=2, sticky="w")
        self.filter_pages_entry = tk.Entry(filter_frame, width=15)
        self.filter_pages_entry.grid(row=0, column=3, padx=5)

        filter_button = tk.Button(
            filter_frame,
            text="Применить фильтр",
            command=self.apply_filter
        )
        filter_button.grid(row=0, column=4, padx=5)

        reset_button = tk.Button(
            filter_frame,
            text="Сбросить фильтр",
            command=lambda: self.update_table(self.books)
        )
        reset_button.grid(row=0, column=5, padx=5)

        self.tree = ttk.Treeview(
            self.root,
            columns=("title", "author", "genre", "pages"),
            show="headings"
        )

        self.tree.heading("title", text="Название")
        self.tree.heading("author", text="Автор")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("pages", text="Страницы")

        self.tree.column("title", width=250)
        self.tree.column("author", width=180)
        self.tree.column("genre", width=150)
        self.tree.column("pages", width=100, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

    def validate_book_input(self, title, author, genre, pages):
        if not title.strip() or not author.strip() or not genre.strip() or not pages.strip():
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены.")
            return False

        try:
            pages_number = int(pages)
            if pages_number <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Количество страниц должно быть положительным числом.")
            return False

        return True

    def add_book(self):
        title = self.title_entry.get()
        author = self.author_entry.get()
        genre = self.genre_entry.get()
        pages = self.pages_entry.get()

        if not self.validate_book_input(title, author, genre, pages):
            return

        book = {
            "title": title.strip(),
            "author": author.strip(),
            "genre": genre.strip(),
            "pages": int(pages)
        }

        self.books.append(book)
        self.update_table(self.books)
        self.save_data()
        self.clear_form()

    def clear_form(self):
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.pages_entry.delete(0, tk.END)

    def update_table(self, data):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for book in data:
            self.tree.insert(
                "",
                "end",
                values=(book["title"], book["author"], book["genre"], book["pages"])
            )

    def apply_filter(self):
        genre_filter = self.filter_genre_entry.get().strip().lower()
        pages_filter = self.filter_pages_entry.get().strip()

        min_pages = None
        if pages_filter:
            try:
                min_pages = int(pages_filter)
                if min_pages < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Фильтр по страницам должен быть числом.")
                return

        filtered_books = []

        for book in self.books:
            if genre_filter and genre_filter not in book["genre"].lower():
                continue

            if min_pages is not None and book["pages"] <= min_pages:
                continue

            filtered_books.append(book)

        self.update_table(filtered_books)

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(self.books, file, ensure_ascii=False, indent=4)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as file:
                    self.books = json.load(file)
                self.update_table(self.books)
            except json.JSONDecodeError:
                messagebox.showwarning(
                    "Предупреждение",
                    "Файл books.json повреждён. Список книг будет начат заново."
                )
                self.books = []


if __name__ == "__main__":
    root = tk.Tk()
    app = BookTracker(root)
    root.mainloop()
