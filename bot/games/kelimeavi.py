import random
import asyncio
from typing import Dict, List

class KelimeAvi:
    def __init__(self):
        self.game_active = False
        self.players: Dict[int, Dict] = {}
        self.target_letter = ""
        self.time_limit = 30
        self.submissions = {}
        
    def get_description(self) -> str:
        return (
            "🎯 **Kelime Avı**\n\n"
            "🔤 Harf avcılığı!\n\n"
            "**Kurallar:**\n"
            "• Bot bir harf verir\n"
            "• O harfle başlayan kelimeler yazacaksın\n"
            "• 30 saniye içinde en çok kelime yazan kazanacak!\n"
            "• Her geçerli kelime 10 puan\n"
            "• Tekrar eden kelimeler geçersiz\n"
            "• Minimum 3 harfli kelime olmalı\n\n"
            "🏆 **Puanlama:**\n"
            "Geçerli kelime: +10 puan\n"
            "Bonus (10+ kelime): +50 puan\n"
            "En çok kelime yazan kazanacak!"
        )
    
    async def start(self, players: List[Dict]) -> str:
        """Start game"""
        self.game_active = True
        self.players = {}
        
        for player in players:
            self.players[player['id']] = {
                'name': player['name'],
                'score': 0,
                'words': set()
            }
        
        # Select random letter
        common_letters = ['a', 'b', 'k', 'm', 's', 't', 'y', 'd', 'e', 'i']
        self.target_letter = random.choice(common_letters).upper()
        self.submissions = {pid: set() for pid in self.players.keys()}
        
        msg = f"🎯 **KELIME AVI BAŞLADI!**\n\n"
        msg += f"🔤 Hedef Harf: **{self.target_letter}**\n\n"
        msg += f"Bu harfle başlayan kelimeleri yazın!\n"
        msg += f"Süre: {self.time_limit} saniye\n\n"
        msg += "Her kelimeyi ayrı mesaj olarak yazın."
        
        return msg
    
    async def submit_word(self, user_id: int, word: str) -> tuple[bool, str]:
        """Submit a word"""
        if not self.game_active:
            return False, "⚠️ Oyun aktif değil!"
        
        if user_id not in self.players:
            return False, "⚠️ Oyunda değilsiniz!"
        
        word_clean = word.strip().lower()
        
        # Validate word
        if len(word_clean) < 3:
            return False, "⚠️ En az 3 harfli olmalı!"
        
        if not word_clean[0].upper() == self.target_letter:
            return False, f"⚠️ {self.target_letter} harfi ile başlamalı!"
        
        # Check if already used by this player
        if word_clean in self.submissions[user_id]:
            return False, "⚠️ Bu kelimeyi zaten yazdın!"
        
        # Check if already used by another player
        for pid, words in self.submissions.items():
            if pid != user_id and word_clean in words:
                return False, "⚠️ Bu kelime başkası tarafından kullanıldı!"
        
        # Accept word
        self.submissions[user_id].add(word_clean)
        self.players[user_id]['words'].add(word_clean)
        self.players[user_id]['score'] += 10
        
        return True, f"✅ '{word_clean}' kabul edildi! (+10 puan)"
    
    async def end_game(self) -> str:
        """End game and calculate results"""
        self.game_active = False
        
        # Apply bonus for 10+ words
        for pid, player in self.players.items():
            if len(player['words']) >= 10:
                player['score'] += 50
        
        result = "🏁 **SÜRE DOLDU!**\n\n"
        result += "🏆 **SONUQLAR:**\n\n"
        
        # Sort by score
        scores = sorted(self.players.items(), key=lambda x: x[1]['score'], reverse=True)
        
        for i, (pid, player) in enumerate(scores, 1):
            medal = ["🥇", "🥈", "🥉"][i-1] if i <= 3 else "🔹"
            result += f"{medal} {player['name']}: {player['score']} puan ({len(player['words'])} kelime)\n"
        
        # Show winner
        if scores:
            winner = scores[0][1]
            result += f"\n🏆 Kazanan: {winner['name']}!"
        
        return result
    
    def get_results(self) -> Dict:
        """Get game results"""
        results = {
            'players': [],
            'winner_id': None
        }
        
        for pid, player in self.players.items():
            results['players'].append({
                'id': pid,
                'name': player['name'],
                'score': player['score']
            })
        
        if results['players']:
            winner = max(results['players'], key=lambda x: x['score'])
            results['winner_id'] = winner['id']
        
        return results
    
    def stop(self):
        """Stop game"""
        self.game_active = False