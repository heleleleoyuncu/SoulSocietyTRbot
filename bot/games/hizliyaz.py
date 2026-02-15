import random
import asyncio
import time
from typing import Dict, List

class HizliYaz:
    def __init__(self):
        self.game_active = False
        self.players: Dict[int, Dict] = {}
        self.rounds = []
        self.current_round = 0
        self.round_active = False
        self.round_text = ""
        self.round_start_time = 0
        
        self.texts = [
            "Hızlı kahverengi tilki tembel köpeğin üzerinden atlar",
            "Yazılmış kod kadar güçlü bir şey yoktur",
            "Pratik mükemmelleştirir",
            "Hayal gücü bilgiden daha önemlidir",
            "Başarı sadece çalışmayla gelir",
            "Her gün yeni bir fırsattır",
            "Hayat kısa sanat uzundur",
            "Bilgi güçtür",
            "Gelecek bugün başlar yarın değil",
            "Yıldızlar karanlıkta parlar"
        ]
    
    def get_description(self) -> str:
        return (
            "⌨️ **Hızlı Yaz**\n\n"
            "⚡ Yazı hızı testi!\n\n"
            "**Kurallar:**\n"
            "• Bot bir metin gösterir\n"
            "• Aynısını hızlıca yazacaksın\n"
            "• 5 tur oynanacak\n"
            "• İlk doğru yazan o turu kazanacak!\n"
            "• Hız ve doğruluk önemli\n\n"
            "🏆 **Puanlama:**\n"
            "Tur kazanma: +100 puan\n"
            "Hız bonusu: <5 saniye +50 puan\n"
            "En yüksek puan kazanacak!"
        )
    
    async def start(self, players: List[Dict]) -> str:
        """Start game"""
        self.game_active = True
        self.players = {}
        
        for player in players:
            self.players[player['id']] = {
                'name': player['name'],
                'score': 0,
                'rounds_won': 0
            }
        
        # Select 5 random texts
        self.rounds = random.sample(self.texts, min(5, len(self.texts)))
        self.current_round = 0
        
        return await self._start_round()
    
    async def _start_round(self) -> str:
        """Start a new round"""
        if self.current_round >= len(self.rounds):
            return self._end_game()
        
        self.round_active = True
        self.round_text = self.rounds[self.current_round]
        self.round_start_time = time.time()
        
        msg = f"⚡ **TUR {self.current_round + 1}/{len(self.rounds)}**\n\n"
        msg += f"📝 Metni aynen yazın:\n\n"
        msg += f"**{self.round_text}**\n\n"
        msg += "🏁 Başla!"
        
        return msg
    
    async def submit_text(self, user_id: int, text: str) -> tuple[bool, str]:
        """Submit typed text"""
        if not self.game_active or not self.round_active:
            return False, "⚠️ Oyun aktif değil!"
        
        if user_id not in self.players:
            return False, "⚠️ Oyunda değilsiniz!"
        
        # Calculate time
        elapsed = time.time() - self.round_start_time
        
        # Check if correct
        if text.strip() == self.round_text.strip():
            self.round_active = False
            player = self.players[user_id]
            
            # Award points
            points = 100
            if elapsed < 5:
                points += 50
            
            player['score'] += points
            player['rounds_won'] += 1
            
            result = f"✅ **DOĞRU!**\n\n"
            result += f"{player['name']} kazandı!\n"
            result += f"⏱️ Süre: {elapsed:.2f} saniye\n"
            result += f"🎯 Puan: +{points}\n\n"
            result += self._get_scoreboard()
            
            self.current_round += 1
            
            if self.current_round < len(self.rounds):
                await asyncio.sleep(3)
                result += "\n\n" + await self._start_round()
            else:
                result += "\n\n" + self._end_game()
            
            return True, result
        else:
            # Show hint about error
            return False, "❌ Yanlış! Dikkatli yaz."
    
    def _get_scoreboard(self) -> str:
        """Get current scoreboard"""
        scores = sorted(self.players.items(), key=lambda x: x[1]['score'], reverse=True)
        board = "🏆 **SKOR TABLOSU:**\n"
        for i, (pid, player) in enumerate(scores, 1):
            board += f"{i}. {player['name']}: {player['score']} puan ({player['rounds_won']} tur)\n"
        return board
    
    def _end_game(self) -> str:
        """End game and show results"""
        self.game_active = False
        self.round_active = False
        
        result = "🏁 **OYUN BİTTİ!**\n\n"
        result += self._get_scoreboard()
        
        # Find winner
        winner = max(self.players.items(), key=lambda x: x[1]['score'])
        result += f"\n🥇 Kazanan: {winner[1]['name']}!"
        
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
        self.round_active = False