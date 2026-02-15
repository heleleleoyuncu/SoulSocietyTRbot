import sqlite3
import json
from datetime import datetime
from typing import Optional, Dict, List
import config

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(config.DATABASE_PATH, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_tables()
    
    def _create_tables(self):
        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                level INTEGER DEFAULT 1,
                xp INTEGER DEFAULT 0,
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                total_score INTEGER DEFAULT 0,
                created_at TEXT
            )
        ''')
        
        # Bans table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS bans (
                user_id INTEGER,
                chat_id INTEGER,
                ban_type TEXT,
                games_remaining INTEGER,
                banned_at TEXT,
                PRIMARY KEY (user_id, chat_id)
            )
        ''')
        
        # Games table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                game_id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                game_type TEXT,
                players TEXT,
                winner_id INTEGER,
                started_at TEXT,
                ended_at TEXT
            )
        ''')
        
        self.conn.commit()
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        self.cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        row = self.cursor.fetchone()
        if row:
            return {
                'user_id': row[0],
                'username': row[1],
                'level': row[2],
                'xp': row[3],
                'wins': row[4],
                'losses': row[5],
                'total_score': row[6],
                'created_at': row[7]
            }
        return None
    
    def create_user(self, user_id: int, username: str):
        try:
            self.cursor.execute('''
                INSERT INTO users (user_id, username, created_at)
                VALUES (?, ?, ?)
            ''', (user_id, username, datetime.now().isoformat()))
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass
    
    def update_user_stats(self, user_id: int, xp_gain: int = 0, win: bool = False, loss: bool = False, score: int = 0):
        user = self.get_user(user_id)
        if not user:
            return
        
        new_xp = user['xp'] + xp_gain
        new_level = user['level']
        
        # Calculate level up
        xp_needed = config.LEVEL_UP_BASE * new_level
        while new_xp >= xp_needed:
            new_xp -= xp_needed
            new_level += 1
            xp_needed = config.LEVEL_UP_BASE * new_level
        
        wins = user['wins'] + (1 if win else 0)
        losses = user['losses'] + (1 if loss else 0)
        total_score = user['total_score'] + score
        
        self.cursor.execute('''
            UPDATE users SET xp = ?, level = ?, wins = ?, losses = ?, total_score = ?
            WHERE user_id = ?
        ''', (new_xp, new_level, wins, losses, total_score, user_id))
        self.conn.commit()
    
    def add_ban(self, user_id: int, chat_id: int, ban_type: str, games_remaining: int = 0):
        self.cursor.execute('''
            INSERT OR REPLACE INTO bans (user_id, chat_id, ban_type, games_remaining, banned_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, chat_id, ban_type, games_remaining, datetime.now().isoformat()))
        self.conn.commit()
    
    def remove_ban(self, user_id: int, chat_id: int):
        self.cursor.execute('DELETE FROM bans WHERE user_id = ? AND chat_id = ?', (user_id, chat_id))
        self.conn.commit()
    
    def get_ban(self, user_id: int, chat_id: int) -> Optional[Dict]:
        self.cursor.execute('SELECT * FROM bans WHERE user_id = ? AND chat_id = ?', (user_id, chat_id))
        row = self.cursor.fetchone()
        if row:
            return {
                'user_id': row[0],
                'chat_id': row[1],
                'ban_type': row[2],
                'games_remaining': row[3],
                'banned_at': row[4]
            }
        return None
    
    def decrease_ban_games(self, chat_id: int):
        # Decrease games_remaining for temp bans
        self.cursor.execute('''
            UPDATE bans SET games_remaining = games_remaining - 1
            WHERE chat_id = ? AND ban_type = 'temporary' AND games_remaining > 0
        ''', (chat_id,))
        
        # Remove expired temp bans
        self.cursor.execute('''
            DELETE FROM bans WHERE ban_type = 'temporary' AND games_remaining <= 0
        ''')
        self.conn.commit()
    
    def save_game(self, chat_id: int, game_type: str, players: List[int], winner_id: Optional[int] = None):
        self.cursor.execute('''
            INSERT INTO games (chat_id, game_type, players, winner_id, started_at, ended_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (chat_id, game_type, json.dumps(players), winner_id, datetime.now().isoformat(), datetime.now().isoformat()))
        self.conn.commit()
    
    def close(self):
        self.conn.close()