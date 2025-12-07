"""
База данных для хранения пользователей и настроек
"""
import aiosqlite
from pathlib import Path
from typing import Optional, List
import config


class Database:
    def __init__(self, db_path: Path = config.DB_PATH):
        self.db_path = db_path

    async def init_db(self):
        """Инициализация базы данных"""
        async with aiosqlite.connect(self.db_path) as db:
            # Таблица пользователей
            await db.execute(f"""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    is_admin INTEGER DEFAULT 0,
                    selected_model TEXT DEFAULT '{config.DEFAULT_MODEL}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Таблица истории генераций
            await db.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    action_type TEXT,
                    prompt TEXT,
                    result TEXT,
                    model_used TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            """)

            # Добавляем супер-админа
            await db.execute("""
                INSERT OR IGNORE INTO users (user_id, username, first_name, is_admin)
                VALUES (?, 'super_admin', 'Super Admin', 1)
            """, (config.ADMIN_ID,))

            await db.commit()

    async def is_user_allowed(self, user_id: int) -> bool:
        """Проверка доступа пользователя"""
        # Админ всегда имеет доступ, даже если его нет в базе
        if user_id == config.ADMIN_ID:
            return True
        
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT user_id FROM users WHERE user_id = ?",
                (user_id,)
            )
            result = await cursor.fetchone()
            return result is not None

    async def add_user(self, user_id: int, username: str = None,
                      first_name: str = None, is_admin: bool = False):
        """Добавление пользователя в whitelist"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO users (user_id, username, first_name, is_admin)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, first_name, 1 if is_admin else 0))
            await db.commit()

    async def remove_user(self, user_id: int) -> bool:
        """Удаление пользователя из whitelist"""
        if user_id == config.ADMIN_ID:
            return False  # Нельзя удалить супер-админа

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            await db.commit()
            return True

    async def get_all_users(self) -> List[dict]:
        """Получить список всех пользователей"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT user_id, username, first_name, is_admin, selected_model, created_at
                FROM users
                ORDER BY created_at DESC
            """)
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def set_user_model(self, user_id: int, model: str):
        """Установить выбранную модель для пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE users SET selected_model = ? WHERE user_id = ?
            """, (model, user_id))
            await db.commit()

    async def get_user_model(self, user_id: int) -> str:
        """Получить выбранную модель пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT selected_model FROM users WHERE user_id = ?",
                (user_id,)
            )
            result = await cursor.fetchone()
            return result[0] if result else config.DEFAULT_MODEL

    async def add_to_history(self, user_id: int, action_type: str,
                            prompt: str, result: str, model_used: str):
        """Добавить запись в историю"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO history (user_id, action_type, prompt, result, model_used)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, action_type, prompt, result, model_used))
            await db.commit()

    async def get_user_history(self, user_id: int, limit: int = 10) -> List[dict]:
        """Получить историю пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT action_type, prompt, result, model_used, created_at
                FROM history
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (user_id, limit))
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# Глобальный экземпляр БД
db = Database()
