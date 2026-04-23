import sqlite3
from typing import List, Dict, Optional

class Database:
    """Класс для работы с базой данных SQLite"""
    
    def __init__(self, db_path: str = "igroteka.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Инициализирует базу данных и создаёт таблицу"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Таблица для игр с новыми полями
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    genre TEXT NOT NULL,
                    players TEXT NOT NULL,
                    rating REAL NOT NULL,
                    completed BOOLEAN DEFAULT 0,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Проверяем, есть ли уже столбцы completed и description
            cursor.execute("PRAGMA table_info(games)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'completed' not in columns:
                cursor.execute("ALTER TABLE games ADD COLUMN completed BOOLEAN DEFAULT 0")
            
            if 'description' not in columns:
                cursor.execute("ALTER TABLE games ADD COLUMN description TEXT")
            
            conn.commit()
            conn.close()
            
        except sqlite3.Error as e:
            print(f"Ошибка при инициализации базы данных: {e}")
            raise
    
    def load_all_games(self) -> List[Dict]:
        """Загружает все игры из БД"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, name, genre, players, rating, completed, description FROM games ORDER BY name")
            games = cursor.fetchall()
            
            conn.close()
            
            return [
                {
                    'id': game[0],
                    'name': game[1],
                    'genre': game[2],
                    'players': game[3],
                    'rating': game[4],
                    'completed': bool(game[5]),
                    'description': game[6] or ""
                }
                for game in games
            ]
            
        except sqlite3.Error as e:
            print(f"Ошибка при загрузке игр: {e}")
            return []
    
    def save_game(self, game_data: Dict) -> int:
        """Сохраняет новую игру в БД"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                """INSERT INTO games (name, genre, players, rating, completed, description) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (game_data['name'], game_data['genre'], 
                 game_data['players'], game_data['rating'],
                 game_data.get('completed', False),
                 game_data.get('description', ''))
            )
            
            game_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return game_id
            
        except sqlite3.Error as e:
            print(f"Ошибка при сохранении игры: {e}")
            raise
    
    def update_game(self, game_id: int, game_data: Dict):
        """Обновляет данные игры в БД"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                """UPDATE games 
                   SET name = ?, genre = ?, players = ?, rating = ?, completed = ?, description = ?
                   WHERE id = ?""",
                (game_data['name'], game_data['genre'], 
                 game_data['players'], game_data['rating'],
                 game_data.get('completed', False),
                 game_data.get('description', ''), game_id)
            )
            
            conn.commit()
            conn.close()
            
        except sqlite3.Error as e:
            print(f"Ошибка при обновлении игры: {e}")
            raise
    
    def delete_game(self, game_id: int):
        """Удаляет игру из БД"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM games WHERE id = ?", (game_id,))
            
            conn.commit()
            conn.close()
            
        except sqlite3.Error as e:
            print(f"Ошибка при удалении игры: {e}")
            raise
    
    def get_statistics(self) -> Dict:
        """Получает статистику из БД"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Общее количество игр
            cursor.execute("SELECT COUNT(*) FROM games")
            total_games = cursor.fetchone()[0]
            
            # Пройденные игры
            cursor.execute("SELECT COUNT(*) FROM games WHERE completed = 1")
            completed_games = cursor.fetchone()[0]
            
            # Непройденные игры
            not_completed_games = total_games - completed_games
            
            # Средний рейтинг
            cursor.execute("SELECT AVG(rating) FROM games")
            avg_rating = cursor.fetchone()[0] or 0
            
            # Количество игр по жанрам
            cursor.execute("SELECT genre, COUNT(*) FROM games GROUP BY genre")
            games_by_genre = dict(cursor.fetchall())
            
            # Минимальный и максимальный рейтинг
            cursor.execute("SELECT MIN(rating), MAX(rating) FROM games")
            min_rating, max_rating = cursor.fetchone()
            
            conn.close()
            
            return {
                'total_games': total_games,
                'completed_games': completed_games,
                'not_completed_games': not_completed_games,
                'completion_rate': round((completed_games / total_games * 100) if total_games > 0 else 0, 1),
                'avg_rating': round(avg_rating, 1),
                'games_by_genre': games_by_genre,
                'min_rating': min_rating or 0,
                'max_rating': max_rating or 0
            }
            
        except sqlite3.Error as e:
            print(f"Ошибка при получении статистики: {e}")
            return {
                'total_games': 0,
                'completed_games': 0,
                'not_completed_games': 0,
                'completion_rate': 0,
                'avg_rating': 0,
                'games_by_genre': {},
                'min_rating': 0,
                'max_rating': 0
            }
    
    def search_games(self, query: str) -> List[Dict]:
        """Поиск игр только по названию"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Поиск только по названию (регистронезависимый)
            cursor.execute(
                """SELECT id, name, genre, players, rating, completed, description 
                   FROM games 
                   WHERE name LIKE ?
                   ORDER BY name""",
                (f'%{query}%',)
            )
            games = cursor.fetchall()
            
            conn.close()
            
            return [
                {
                    'id': game[0],
                    'name': game[1],
                    'genre': game[2],
                    'players': game[3],
                    'rating': game[4],
                    'completed': bool(game[5]),
                    'description': game[6] or ""
                }
                for game in games
            ]
            
        except sqlite3.Error as e:
            print(f"Ошибка при поиске: {e}")
            return []