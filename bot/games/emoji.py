import random
import asyncio
from typing import Dict, List

class EmojiAnlat:
    def __init__(self):
        self.game_active = False
        self.players: Dict[int, Dict] = {}
        self.rounds = []
        self.current_round = 0
        self.round_active = False
        
        self.challenges = [
            {"emojis": "🍕🍟🍔", "answer": "fast food", "variants": ["fastfood", "hızlı yemek"]},
            {"emojis": "✈️🌍🏝️", "answer": "tatil", "variants": ["seyahat", "gezi"]},
            {"emojis": "📚✍️🏫", "answer": "okul", "variants": ["ders", "eğitim"]},
            {"emojis": "⚽🏆🏟️", "answer": "futbol", "variants": ["maç", "spor"]},
            {"emojis": "🎂🎉🎁", "answer": "doğum günü", "variants": ["dogum gunu", "party", "kutlama"]},
            {"emojis": "🚗🚦🚪", "answer": "trafik", "variants": ["yol", "araba"]},
            {"emojis": "🎬🍿🎥", "answer": "sinema", "variants": ["film", "movie"]},
            {"emojis": "☕🥐🍞", "answer": "kahvaltı", "variants": ["kahvalti", "breakfast"]},
            {"emojis": "🎵🎤🎸", "answer": "müzik", "variants": ["muzik", "şarkı", "sarki", "konser"]},
            {"emojis": "💏❤️💑", "answer": "aşk", "variants": ["ask", "sevgi", "love"]}
        ]
    
    def get_description(self) -> str:
        return (
            "🎭 **Emoji ile Anlat**\n\n"
            "😀 Emoji bulmacası!\n\n"
            "**Kurallar:**\n"
            "• Bot emoji kombinasyonu gösterir\n"
            "• Ne anlattığını tahmin et\n"
            "• İlk doğru tahmin eden puan kazanır\n"
            "• 5 tur oynanır\n"
            "• Her tur 20 saniye\n\n"
            "🏆 **Puanlama:**\n"
            "Doğru tahmin: +50 puan\n"
            "En yüksek puan kazanacak!"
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
        
        # Select 5 random challenges
        self.rounds = random.sample(self.challenges, min(5, len(self.challenges)))
        self.current_round = 0
        
        return await self._start_round()
    
    async def _start_round(self) -> str:
        """Start a new round"""
        if self.current_round >= len(self.rounds):
            return self._end_game()
        
        self.round_active = True
        challenge = self.rounds[self.current_round]
        
        msg = f"🎯 **TUR {self.current_round + 1}/{len(self.rounds)}**\n\n"
        msg += f"🕹️ Emoji: {challenge['emojis']}\n\n"
        msg += "Ne anlatıyor? (20 saniye)"
        
        return msg
    
    async def guess(self, user_id: int, guess: str) -> tuple[bool, str]:
        """Process guess"""
        if not self.game_active or not self.round_active:
            return False, "⚠️ Oyun aktif değil!"
        
        if user_id not in self.players:
            return False, "⚠️ Oyunda değilsiniz!"
        
        challenge = self.rounds[self.current_round]
        guess_clean = guess.lower().strip()
        
        # Check if correct
        if guess_clean == challenge['answer'].lower() or guess_clean in challenge['variants']:
            self.players[user_id]['score'] += 50
            self.round_active = False
            
            result = f"✅ **DOĞRU!**\n\n{self.players[user_id]['name']} bildi!\n"
            result += f"Cevap: {challenge['answer']}\n"
            result += f"+50 puan\n\n"
            result += self._get_scoreboard()
            
            self.current_round += 1
            
            if self.current_round < len(self.rounds):
                await asyncio.sleep(3)
                result += "\n\n" + await self._start_round()
            else:
                result += "\n\n" + self._end_game()
            
            return True, result
        
        return False, ""
    
    def _get_scoreboard(self) -> str:
        """Get current scoreboard"""
        scores = sorted(self.players.items(), key=lambda x: x[1]['score'], reverse=True)
        board = "🏆 **SKOR TABLOSU:**\n"
        for i, (pid, player) in enumerate(scores, 1):
            board += f"{i}. {player['name']}: {player['score']} puan\n"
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
    
    async def timeout_round(self) -> str:
        """Handle round timeout"""
        if not self.round_active:
            return ""
        
        self.round_active = False
        challenge = self.rounds[self.current_round]
        
        result = f"⌛ **Süre Doldu!**\n\nCevap: {challenge['answer']}\n\n"
        result += self._get_scoreboard()
        
        self.current_round += 1
        
        if self.current_round < len(self.rounds):
            await asyncio.sleep(2)
            result += "\n\n" + await self._start_round()
        else:
            result += "\n\n" + self._end_game()
        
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