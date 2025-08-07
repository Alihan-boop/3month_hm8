import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLineEdit, QSpinBox, QComboBox, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QLabel, QMessageBox)
from PyQt6.QtCore import Qt
import sqlite3

class LibraryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Личная библиотека")
        self.setGeometry(100, 100, 800, 600)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)
        
        self.init_db()
        self.init_ui()
        self.load_books()
        
    def init_db(self):
        self.conn = sqlite3.connect('books.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER,
                genre TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        
    def init_ui(self):
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Название")
        
        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("Автор")
        
        self.year_input = QSpinBox()
        self.year_input.setRange(0, 9999)
        self.year_input.setValue(2023)
        
        self.genre_input = QComboBox()
        self.genre_input.addItems(["Роман", "Фантастика", "Детектив", "Фэнтези", "Научная", "Биография", "История", "Другое"])
        
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.title_input)
        input_layout.addWidget(self.author_input)
        input_layout.addWidget(self.year_input)
        input_layout.addWidget(self.genre_input)
        
        self.add_button = QPushButton("Добавить")
        self.add_button.clicked.connect(self.add_book)
        
        self.edit_button = QPushButton("Редактировать")
        self.edit_button.clicked.connect(self.edit_book)
        self.edit_button.setEnabled(False)
        
        self.delete_button = QPushButton("Удалить")
        self.delete_button.clicked.connect(self.delete_book)
        self.delete_button.setEnabled(False)
        
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по названию или автору")
        self.search_input.textChanged.connect(self.search_books)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Название", "Автор", "Год", "Жанр"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.cellClicked.connect(self.select_book)
        
        self.layout.addLayout(input_layout)
        self.layout.addLayout(button_layout)
        self.layout.addWidget(self.search_input)
        self.layout.addWidget(self.table)
        
    def load_books(self):
        self.table.setRowCount(0)
        self.cursor.execute("SELECT id, title, author, year, genre FROM books")
        books = self.cursor.fetchall()
        
        for row_num, book in enumerate(books):
            self.table.insertRow(row_num)
            for col_num, data in enumerate(book):
                item = QTableWidgetItem(str(data))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_num, col_num, item)
                
    def add_book(self):
        title = self.title_input.text().strip()
        author = self.author_input.text().strip()
        
        if not title or not author:
            QMessageBox.warning(self, "Ошибка", "Название и автор обязательны")
            return
            
        year = self.year_input.value()
        genre = self.genre_input.currentText()
        
        self.cursor.execute(
            "INSERT INTO books (title, author, year, genre) VALUES (?, ?, ?, ?)",
            (title, author, year, genre)
        )
        self.conn.commit()
        
        self.title_input.clear()
        self.author_input.clear()
        self.year_input.setValue(2023)
        self.genre_input.setCurrentIndex(0)
        
        self.load_books()
        
    def select_book(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            self.edit_button.setEnabled(True)
            self.delete_button.setEnabled(True)
            
            title = self.table.item(selected_row, 1).text()
            author = self.table.item(selected_row, 2).text()
            year = int(self.table.item(selected_row, 3).text())
            genre = self.table.item(selected_row, 4).text()
            
            self.title_input.setText(title)
            self.author_input.setText(author)
            self.year_input.setValue(year)
            self.genre_input.setCurrentText(genre)
            
    def edit_book(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            return
            
        book_id = int(self.table.item(selected_row, 0).text())
        title = self.title_input.text().strip()
        author = self.author_input.text().strip()
        
        if not title or not author:
            QMessageBox.warning(self, "Ошибка", "Название и автор обязательны")
            return
            
        year = self.year_input.value()
        genre = self.genre_input.currentText()
        
        self.cursor.execute(
            "UPDATE books SET title=?, author=?, year=?, genre=? WHERE id=?",
            (title, author, year, genre, book_id)
        )
        self.conn.commit()
        
        self.load_books()
        self.title_input.clear()
        self.author_input.clear()
        self.year_input.setValue(2023)
        self.genre_input.setCurrentIndex(0)
        self.edit_button.setEnabled(False)
        self.delete_button.setEnabled(False)
        
    def delete_book(self):
        selected_row = self.table.currentRow()
        if selected_row < 0:
            return
            
        book_id = int(self.table.item(selected_row, 0).text())
        
        reply = QMessageBox.question(
            self, 'Подтверждение', 
            'Вы уверены, что хотите удалить эту книгу?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.cursor.execute("DELETE FROM books WHERE id=?", (book_id,))
            self.conn.commit()
            self.load_books()
            self.title_input.clear()
            self.author_input.clear()
            self.year_input.setValue(2023)
            self.genre_input.setCurrentIndex(0)
            self.edit_button.setEnabled(False)
            self.delete_button.setEnabled(False)
            
    def search_books(self):
        search_text = self.search_input.text().strip()
        
        if not search_text:
            self.load_books()
            return
            
        self.table.setRowCount(0)
        self.cursor.execute(
            "SELECT id, title, author, year, genre FROM books WHERE title LIKE ? OR author LIKE ?",
            (f"%{search_text}%", f"%{search_text}%")
        )
        books = self.cursor.fetchall()
        
        for row_num, book in enumerate(books):
            self.table.insertRow(row_num)
            for col_num, data in enumerate(book):
                item = QTableWidgetItem(str(data))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_num, col_num, item)
                
    def closeEvent(self, event):
        self.conn.close()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LibraryApp()
    window.show()
    sys.exit(app.exec())