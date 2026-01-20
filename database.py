import sqlite3
import os
from typing import List, Dict, Optional, Tuple

class TravelWalletDB:
    def __init__(self, db_path: str = "travel_wallet.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных и создание таблиц"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Таблица пользователей
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Таблица путешествий
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    home_currency TEXT NOT NULL,
                    destination_currency TEXT NOT NULL,
                    exchange_rate REAL NOT NULL,
                    initial_amount_home REAL NOT NULL,
                    initial_amount_dest REAL NOT NULL,
                    current_balance_home REAL NOT NULL,
                    current_balance_dest REAL NOT NULL,
                    is_active BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Таблица расходов
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trip_id INTEGER NOT NULL,
                    amount_dest REAL NOT NULL,
                    amount_home REAL NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (trip_id) REFERENCES trips (id)
                )
            """)
            
            conn.commit()
    
    def add_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None):
        """Добавление нового пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, first_name, last_name))
            conn.commit()
    
    def create_trip(self, user_id: int, name: str, home_currency: str, destination_currency: str,
                   exchange_rate: float, initial_amount_home: float, initial_amount_dest: float) -> int:
        """Создание нового путешествия"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Деактивируем все предыдущие путешествия пользователя
            cursor.execute("""
                UPDATE trips SET is_active = FALSE WHERE user_id = ?
            """, (user_id,))
            
            # Создаем новое путешествие
            cursor.execute("""
                INSERT INTO trips (user_id, name, home_currency, destination_currency, exchange_rate,
                                 initial_amount_home, initial_amount_dest, current_balance_home,
                                 current_balance_dest, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, TRUE)
            """, (user_id, name, home_currency, destination_currency, exchange_rate,
                  initial_amount_home, initial_amount_dest, initial_amount_home, initial_amount_dest))
            
            trip_id = cursor.lastrowid
            conn.commit()
            return trip_id
    
    def get_user_trips(self, user_id: int) -> List[Dict]:
        """Получение всех путешествий пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM trips WHERE user_id = ? ORDER BY created_at DESC
            """, (user_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_active_trip(self, user_id: int) -> Optional[Dict]:
        """Получение активного путешествия пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM trips WHERE user_id = ? AND is_active = TRUE
            """, (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def set_active_trip(self, user_id: int, trip_id: int) -> bool:
        """Установка активного путешествия"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Проверяем, принадлежит ли путешествие пользователю
            cursor.execute("""
                SELECT id FROM trips WHERE id = ? AND user_id = ?
            """, (trip_id, user_id))
            
            if not cursor.fetchone():
                return False
            
            # Деактивируем все путешествия пользователя
            cursor.execute("""
                UPDATE trips SET is_active = FALSE WHERE user_id = ?
            """, (user_id,))
            
            # Активируем выбранное путешествие
            cursor.execute("""
                UPDATE trips SET is_active = TRUE WHERE id = ?
            """, (trip_id,))
            
            conn.commit()
            return True
    
    def add_expense(self, trip_id: int, amount_dest: float, amount_home: float, description: str = None) -> bool:
        """Добавление расхода"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Проверяем, достаточно ли средств на балансе
            cursor.execute("""
                SELECT current_balance_dest, current_balance_home FROM trips WHERE id = ?
            """, (trip_id,))
            result = cursor.fetchone()
            
            if not result:
                return False  # Путешествие не существует
                
            current_dest_balance, current_home_balance = result
            
            if current_dest_balance < amount_dest or current_home_balance < amount_home:
                return False  # Недостаточно средств
            
            # Добавляем расход
            cursor.execute("""
                INSERT INTO expenses (trip_id, amount_dest, amount_home, description)
                VALUES (?, ?, ?, ?)
            """, (trip_id, amount_dest, amount_home, description))
            
            # Обновляем баланс путешествия
            cursor.execute("""
                UPDATE trips
                SET current_balance_dest = current_balance_dest - ?,
                    current_balance_home = current_balance_home - ?
                WHERE id = ?
            """, (amount_dest, amount_home, trip_id))
            
            conn.commit()
            return True
    
    def get_trip_expenses(self, trip_id: int) -> List[Dict]:
        """Получение всех расходов по путешествию"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM expenses WHERE trip_id = ? ORDER BY created_at DESC
            """, (trip_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def update_exchange_rate(self, trip_id: int, new_rate: float) -> bool:
        """Обновление курса обмена для путешествия"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE trips SET exchange_rate = ? WHERE id = ?
            """, (new_rate, trip_id))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_trip_by_id(self, trip_id: int) -> Optional[Dict]:
        """Получение путешествия по ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM trips WHERE id = ?
            """, (trip_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
