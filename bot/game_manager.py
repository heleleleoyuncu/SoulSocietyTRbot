import asyncio
from typing import Dict, Optional, List
from database import Database
from ban_system import BanSystem
from vote_system import VoteSystem
from games.rpg import MiniRPG
from games.kimimben import KimimBen
from games.emoji import EmojiAnlat
from games.bomb import BombayiPasla
from games.kelimeavi import KelimeAvi
from games.hizliyaz import HizliYaz
from utils.constants import *
import config

class GameManager:
    def __init__(self, db: Database):
        self.db = db
        self.ban_system = BanSystem(db)
        self.vote_system = VoteSystem()
        
        # Active games per chat
        self.active_games: Dict[int, Dict] = {}
        
        # Game classes
        self.game_classes = {
            GAME_RPG: MiniRPG,
            GAME_KIMIMBEN: KimimBen,
            GAME_EMOJI: EmojiAnlat,
            GAME_BOMB: BombayiPasla,
            GAME_KELIME: KelimeAvi,
            GAME_HIZLI: HizliYaz
        }
    
    def is_game_active(self, chat_id: int) -> bool:
        """Check if game is active in chat"""
        return chat_id in self.active_games and self.active_games[chat_id]['status'] != 'finished'
    
    async def start_game_lobby(self, chat_id: int, initiator_id: int, initiator_name: str) -> str:
        """Start game lobby for players to join"""
        if self.is_game_active(chat_id):
            return "⚠️ Bu grupta zaten aktif bir oyun var!"
        
        # Check if initiator is banned
        is_banned, ban_msg = self.ban_system.is_banned(initiator_id, chat_id)
        if is_banned:
            return ban_msg
        
        self.active_games[chat_id] = {
            'status': 'lobby',
            'players': {initiator_id: {'id': initiator_id, 'name': initiator_name, 'ready': False}},
            'game_type': None,
            'game_instance': None,
            'started_at': None
        }
        
        msg = "🎮 **Eğlence Merkezi**\n\n"
        msg += f"{initiator_name} oyun başlattı!\n\n"
        msg += "Oyun seçmek için aşağıdaki butonlardan birini seçin.\n\n"
        msg += "• Katılmak için: /katil\n"
        msg += "• Hazır olmak için: /hazir\n\n"
        msg += f"Minimum {config.MIN_PLAYERS} oyuncu gerekli."
        
        return msg
    
    def join_game(self, chat_id: int, user_id: int, username: str) -> str:
        """Join game lobby"""
        if chat_id not in self.active_games:
            return "⚠️ Aktif oyun yok!"
        
        game = self.active_games[chat_id]
        
        if game['status'] != 'lobby':
            return "⚠️ Oyun zaten başladı!"
        
        # Check if banned
        is_banned, ban_msg = self.ban_system.is_banned(user_id, chat_id)
        if is_banned:
            return ban_msg
        
        if user_id in game['players']:
            return "⚠️ Zaten katıldın!"
        
        if len(game['players']) >= config.MAX_PLAYERS:
            return f"⚠️ Oyun dolu! (Max {config.MAX_PLAYERS} oyuncu)"
        
        game['players'][user_id] = {'id': user_id, 'name': username, 'ready': False}
        
        return f"✅ {username} oyuna katıldı! ({len(game['players'])}/{config.MAX_PLAYERS})"
    
    def leave_game(self, chat_id: int, user_id: int) -> str:
        """Leave game"""
        if chat_id not in self.active_games:
            return "⚠️ Aktif oyun yok!"
        
        game = self.active_games[chat_id]
        
        if user_id not in game['players']:
            return "⚠️ Oyunda değilsin!"
        
        username = game['players'][user_id]['name']
        del game['players'][user_id]
        
        # If no players left, end game
        if len(game['players']) == 0:
            del self.active_games[chat_id]
            return f"{username} ayrıldı. Oyun iptal edildi."
        
        return f"{username} oyundan ayrıldı."
    
    def set_ready(self, chat_id: int, user_id: int) -> tuple[bool, str]:
        """Set player as ready"""
        if chat_id not in self.active_games:
            return False, "⚠️ Aktif oyun yok!"
        
        game = self.active_games[chat_id]
        
        if game['status'] != 'lobby':
            return False, "⚠️ Oyun zaten başladı!"
        
        if user_id not in game['players']:
            return False, "⚠️ Oyunda değilsin!"
        
        game['players'][user_id]['ready'] = True
        
        ready_count = sum(1 for p in game['players'].values() if p['ready'])
        total = len(game['players'])
        ready_percent = (ready_count / total) * 100
        
        msg = f"✅ Hazır! ({ready_count}/{total})\n"
        
        # Check if enough players ready
        if ready_percent >= config.READY_PERCENTAGE and total >= config.MIN_PLAYERS:
            return True, msg + "\n⏱️ Yeterli oyuncu hazır! Oyun başlıyor..."
        
        return False, msg
    
    def select_game(self, chat_id: int, game_type: str) -> str:
        """Select game type"""
        if chat_id not in self.active_games:
            return "⚠️ Aktif oyun yok!"
        
        game = self.active_games[chat_id]
        
        if game['status'] != 'lobby':
            return "⚠️ Oyun zaten başladı!"
        
        if game_type not in self.game_classes:
            return "⚠️ Geçersiz oyun tipi!"
        
        game['game_type'] = game_type
        
        # Create game instance and get description
        game_class = self.game_classes[game_type]
        game_instance = game_class()
        
        return f"✅ **{GAME_NAMES[game_type]}** seçildi!\n\n{game_instance.get_description()}"
    
    async def start_game(self, chat_id: int) -> str:
        """Start the selected game"""
        if chat_id not in self.active_games:
            return "⚠️ Aktif oyun yok!"
        
        game = self.active_games[chat_id]
        
        if game['status'] != 'lobby':
            return "⚠️ Oyun zaten başladı!"
        
        if not game['game_type']:
            return "⚠️ Önce bir oyun seçin!"
        
        if len(game['players']) < config.MIN_PLAYERS:
            return f"⚠️ En az {config.MIN_PLAYERS} oyuncu gerekli!"
        
        # Create game instance
        game_class = self.game_classes[game['game_type']]
        game_instance = game_class()
        
        game['game_instance'] = game_instance
        game['status'] = 'playing'
        
        # Start game
        players = list(game['players'].values())
        result = await game_instance.start(players)
        
        return result
    
    def get_game(self, chat_id: int) -> Optional[Dict]:
        """Get active game"""
        return self.active_games.get(chat_id)
    
    async def end_game(self, chat_id: int, cancelled: bool = False) -> str:
        """End game and calculate results"""
        if chat_id not in self.active_games:
            return "⚠️ Aktif oyun yok!"
        
        game = self.active_games[chat_id]
        game['status'] = 'finished'
        
        if cancelled:
            del self.active_games[chat_id]
            return "❌ Oyun iptal edildi."
        
        # Get results
        game_instance = game['game_instance']
        if game_instance:
            results = game_instance.get_results()
            
            # Update player stats
            for player_data in results['players']:
                pid = player_data['id']
                score = player_data.get('score', 0)
                is_winner = (pid == results.get('winner_id'))
                
                # Ensure user exists in DB
                if not self.db.get_user(pid):
                    self.db.create_user(pid, game['players'][pid]['name'])
                
                # Update stats
                xp_gain = config.XP_PARTICIPATION
                if is_winner:
                    xp_gain += config.XP_WIN
                else:
                    xp_gain += config.XP_LOSS
                
                self.db.update_user_stats(
                    pid,
                    xp_gain=xp_gain,
                    win=is_winner,
                    loss=not is_winner,
                    score=score
                )
            
            # Save game to database
            player_ids = list(game['players'].keys())
            self.db.save_game(chat_id, game['game_type'], player_ids, results.get('winner_id'))
            
            # Decrease ban counters
            self.ban_system.decrease_game_bans(chat_id)
        
        del self.active_games[chat_id]
        return "🏁 Oyun bitti!"
    
    def get_player_count(self, chat_id: int) -> int:
        """Get number of players in game"""
        if chat_id not in self.active_games:
            return 0
        return len(self.active_games[chat_id]['players'])