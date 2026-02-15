import random
import asyncio
from typing import Dict, List

class KimimBen:
    def __init__(self):
        self.game_active = False
        self.players: Dict[int, Dict] = {}
        self.current_word = ""
        self.hints_given = 0
        self.max_hints = 3
        self.guesses = {}
        
        self.words = [
            {"word": "Telefon", "hints": ["Elektronik bir cihaz", "Her gün kullanırsın", "Cebin de taşırsın"]},
            {"word": "Kedi", "hints": ["Evcil hayvan", "Mırıldar", "Fare yakalar"]},
            {"word": "Piĝe", "hints": ["Yemek", "Fırında pişer", "Peynirli olabilir"]},
            {"word": "Kitap", "hints": ["Okursun", "Kağıttan", "Kütüphanede bulunur"]},
            {"word": "Araba", "hints": ["Taşıt", "4 tekerleği var", "Benzin veya elektrikle çalışır"]},
            {"word": "Güneş", "hints": ["İşık verir", "Gökyüzünde", "Sarı renkte"]},
            {"word": "Deniz", "hints": ["Su", "Tuzlu", "Balıklar yaşar"]},
            {"word": "Bilgisayar", "hints": ["Elektronik", "Klavye fare var", "İnternete girebilirsin"]},
            {"word": "Pizza", "hints": ["Yemek", "İtalyan", "Daire şeklinde"]},
            {"word": "Futbol", "hints": ["Spor", "Top oyunu", "11 kişi"]}
        ]
    
    def get_description(self) -> str:
        return (
            "🤔 **Kimim Ben**\n\n"
            "🕵️ Tahmin oyunu!\n\n"
            "**Kurallar:**\n"
            "• Bot bir kelime seçer\n"
            "• Sana ipucu verir\n"
            "• Kelimeyi tahmin etmeye çalış\n"
            "• İlk doğru tahmin eden kazanacak!\n"
            "• 3 ipucu verilir\n"
            "• Her ipucu sonrası 1 tahmin hakkın var\n\n"
            "🏆 **Puanlama:**\n"
            "1. ipucuda bilirsen: 100 puan\n"
            "2. ipucuda bilirsen: 60 puan\n"
            "3. ipucuda bilirsen: 30 puan\n"
        )
    
    async def start(self, players: List[Dict]) -> str:
        """Start game"""
        self.game_active = True
        self.players = {}
        
        for player in players:
            self.players[player['id']] = {
                'name': player['name'],
                'score': 0
            }
        
        # Select random word
        word_data = random.choice(self.words)
        self.current_word = word_data['word']
        self.hints = word_data['hints']
        self.hints_given = 0
        self.guesses = {pid: 0 for pid in self.players.keys()}
        
        return await self._give_hint()
    
    async def _give_hint(self) -> str:
        """Give next hint"""
        if self.hints_given >= len(self.hints):
            result = f"⌛ **Süre Doldu!**\n\nDoğru cevap: **{self.current_word}**\n\nKimse bilemedi!"
            self.game_active = False
            return result
        
        hint = self.hints[self.hints_given]
        self.hints_given += 1
        
        msg = f"💡 **İpucu {self.hints_given}/{len(self.hints)}:**\n\n{hint}\n\nKelime {len(self.current_word)} harfli.\n\nCevabınızı yazın!"
        return msg
    
    async def guess(self, user_id: int, guess: str) -> tuple[bool, str]:
        """Process a guess"""
        if not self.game_active:
            return False, "⚠️ Oyun aktif değil!"
        
        if user_id not in self.players:
            return False, "⚠️ Oyunda değilsiniz!"
        
        # Check if correct
        if guess.lower().strip() == self.current_word.lower().strip():
            # Winner!
            points = [100, 60, 30][min(self.hints_given - 1, 2)]
            self.players[user_id]['score'] = points
            
            result = f"🏆 **TEBRİKLER!**\n\n{self.players[user_id]['name']} doğru bildi!\n"
            result += f"Cevap: **{self.current_word}**\n"
            result += f"Puan: +{points}\n"
            
            self.game_active = False
            return True, result
        else:
            # Wrong guess
            self.guesses[user_id] += 1
            
            # Give next hint if available
            if self.hints_given < len(self.hints):
                await asyncio.sleep(2)
                next_hint = await self._give_hint()
                return False, f"❌ Yanlış!\n\n{next_hint}"
            else:
                # No more hints
                result = f"⌛ **Süre Doldu!**\n\nDoğru cevap: **{self.current_word}**\n\nKimse bilemedi!"
                self.game_active = False
                return True, result
    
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
            if winner['score'] > 0:
                results['winner_id'] = winner['id']
        
        return results
    
    def stop(self):
        """Stop game"""
        self.game_active = False