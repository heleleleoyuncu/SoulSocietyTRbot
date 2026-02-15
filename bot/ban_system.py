from database import Database
from utils.constants import BAN_TEMPORARY, BAN_PERMANENT
import config

class BanSystem:
    def __init__(self, db: Database):
        self.db = db
    
    def ban_user_temporary(self, user_id: int, chat_id: int) -> bool:
        """Ban user for 5 games"""
        self.db.add_ban(user_id, chat_id, BAN_TEMPORARY, config.TEMP_BAN_GAMES)
        return True
    
    def ban_user_permanent(self, user_id: int, chat_id: int) -> bool:
        """Ban user permanently"""
        self.db.add_ban(user_id, chat_id, BAN_PERMANENT, 0)
        return True
    
    def unban_user(self, user_id: int, chat_id: int) -> bool:
        """Remove ban from user"""
        self.db.remove_ban(user_id, chat_id)
        return True
    
    def is_banned(self, user_id: int, chat_id: int) -> tuple[bool, str]:
        """Check if user is banned and return message"""
        ban = self.db.get_ban(user_id, chat_id)
        if not ban:
            return False, ""
        
        if ban['ban_type'] == BAN_PERMANENT:
            return True, "🚫 Kalıcı olarak banlandınız!"
        elif ban['ban_type'] == BAN_TEMPORARY:
            games = ban['games_remaining']
            return True, f"🚫 {games} oyun daha ban durumundasınız!"
        
        return False, ""
    
    def decrease_game_bans(self, chat_id: int):
        """Decrease ban counter for all temp banned users in chat"""
        self.db.decrease_ban_games(chat_id)