import random
import asyncio
from typing import Dict, List

class BombayiPasla:
    def __init__(self):
        self.game_active = False
        self.players: Dict[int, Dict] = {}
        self.player_order = []
        self.current_holder = 0
        self.bomb_timer = 0
        self.explode_time = 0
        self.used_words = set()
        
        self.categories = [
            {"name": "Şehirler", "words": ["istanbul", "ankara", "izmir", "bursa", "antalya", "trabzon", "konya", "adana"]},
            {"name": "Hayvanlar", "words": ["kedi", "köpek", "kuş", "balık", "at", "tavuk", "koyun", "inek"]},
            {"name": "Meyveler", "words": ["elma", "armut", "muz", "portakal", "kişniş", "üzüm", "karpuz", "kavun"]},
            {"name": "Renkler", "words": ["kırmızı", "mavi", "yeşil", "sarı", "mor", "turuncu", "siyah", "beyaz"]},
            {"name": "Meslekler", "words": ["doktor", "öğretmen", "mühendis", "avukat", "hemşire", "polis", "itfaiyeci"]},
        ]
    
    def get_description(self) -> str:
        return (
            "💣 **Bombayı Pasla**\n\n"
            "⏱️ Zamana karşı kelime oyunu!\n\n"
            "**Kurallar:**\n"
            "• Bomba oyuncudan oyuncuya geçer\n"
            "• Elinde bomba varken bir kategori verilir\n"
            "• O kategoriden bir kelime yazmalısın\n"
            "• Doğru kelime yazarsan bomba sonraki kişiye geçer\n"
            "• Yanlış kelime veya süre dolunca bomba patlar!\n"
            "• Bomba elinde patlarsa eleneceksin\n\n"
            "🏆 Son kalan oyuncu kazanacak!\n\n"
            "Her tur için 15 saniye süren var."
        )
    
    async def start(self, players: List[Dict]) -> str:
        """Start game"""
        self.game_active = True
        self.players = {}
        self.player_order = []
        
        for player in players:
            self.players[player['id']] = {
                'name': player['name'],
                'alive': True,
                'score': 0
            }
            self.player_order.append(player['id'])
        
        random.shuffle(self.player_order)
        self.current_holder = 0
        self.used_words = set()
        self.bomb_timer = random.randint(3, 6)  # Bomb will explode after 3-6 passes
        self.explode_time = self.bomb_timer
        
        return await self._next_turn()
    
    async def _next_turn(self) -> str:
        """Start next turn"""
        # Find next alive player
        alive_players = [pid for pid in self.player_order if self.players[pid]['alive']]
        
        if len(alive_players) <= 1:
            return self._end_game()
        
        # Get current holder
        current_pid = alive_players[self.current_holder % len(alive_players)]
        player = self.players[current_pid]
        
        # Select random category
        category = random.choice(self.categories)
        self.current_category = category
        
        msg = f"💣 **BOMBA!**\n\n"
        msg += f"🎯 {player['name']} elinde bomba!\n\n"
        msg += f"📝 Kategori: **{category['name']}**\n\n"
        msg += f"Bu kategoriden bir kelime yaz! (15 saniye)\n"
        msg += f"🔥 Patlama: {self.bomb_timer} tur sonra"
        
        return msg
    
    async def submit_word(self, user_id: int, word: str) -> tuple[bool, str]:
        """Submit word"""
        if not self.game_active:
            return False, "⚠️ Oyun aktif değil!"
        
        # Find current holder
        alive_players = [pid for pid in self.player_order if self.players[pid]['alive']]
        current_pid = alive_players[self.current_holder % len(alive_players)]
        
        if user_id != current_pid:
            return False, "⚠️ Bomba sende değil!"
        
        word_clean = word.lower().strip()
        
        # Check if word already used
        if word_clean in self.used_words:
            return False, "⚠️ Bu kelime zaten kullanıldı!"
        
        # Check if word is in category
        if word_clean not in self.current_category['words']:
            # Wrong word - explode!
            return True, await self._explode(current_pid)
        
        # Correct word!
        self.used_words.add(word_clean)
        self.players[current_pid]['score'] += 10
        
        result = f"✅ Doğru! {word} geçerli.\n\n"
        result += f"💨 Bomba sonraki oyuncuya geçti!\n\n"
        
        # Decrease bomb timer
        self.bomb_timer -= 1
        
        if self.bomb_timer <= 0:
            # Bomb explodes!
            self.current_holder = (self.current_holder + 1) % len(alive_players)
            next_pid = alive_players[self.current_holder % len(alive_players)]
            result += await self._explode(next_pid)
            return True, result
        
        # Next player
        self.current_holder = (self.current_holder + 1) % len(alive_players)
        
        await asyncio.sleep(2)
        result += await self._next_turn()
        
        return True, result
    
    async def _explode(self, victim_id: int) -> str:
        """Bomb explodes"""
        victim = self.players[victim_id]
        victim['alive'] = False
        
        result = f"💥💥💥 **BOOM!**\n\n"
        result += f"{victim['name']} elendi!\n\n"
        
        # Check if game over
        alive_players = [pid for pid in self.player_order if self.players[pid]['alive']]
        if len(alive_players) <= 1:
            result += self._end_game()
            return result
        
        # Reset bomb
        self.bomb_timer = random.randint(3, 6)
        self.explode_time = self.bomb_timer
        self.current_holder = 0
        
        await asyncio.sleep(3)
        result += "\n" + await self._next_turn()
        
        return result
    
    async def timeout(self) -> str:
        """Handle timeout"""
        alive_players = [pid for pid in self.player_order if self.players[pid]['alive']]
        if not alive_players:
            return ""
        
        current_pid = alive_players[self.current_holder % len(alive_players)]
        return await self._explode(current_pid)
    
    def _end_game(self) -> str:
        """End game"""
        self.game_active = False
        
        alive_players = [pid for pid in self.player_order if self.players[pid]['alive']]
        
        result = "🏁 **OYUN BİTTİ!**\n\n"
        
        if alive_players:
            winner = self.players[alive_players[0]]
            result += f"🏆 Kazanan: {winner['name']}!\n\n"
        
        # Scoreboard
        scores = sorted(self.players.items(), key=lambda x: (x[1]['alive'], x[1]['score']), reverse=True)
        result += "🏆 **SİRALAMA:**\n"
        for i, (pid, player) in enumerate(scores, 1):
            status = "✅" if player['alive'] else "❌"
            result += f"{i}. {status} {player['name']}: {player['score']} puan\n"
        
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
                'score': player['score'],
                'alive': player['alive']
            })
        
        alive_players = [p for p in results['players'] if p['alive']]
        if alive_players:
            results['winner_id'] = alive_players[0]['id']
        
        return results
    
    def stop(self):
        """Stop game"""
        self.game_active = False