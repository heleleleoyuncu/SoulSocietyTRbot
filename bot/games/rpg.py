import random
import asyncio
from typing import Dict, List
from telegram import Update
from telegram.ext import ContextTypes

class MiniRPG:
    def __init__(self):
        self.game_active = False
        self.players: Dict[int, Dict] = {}
        self.current_turn = 0
        self.turn_order = []
        self.monsters = []
        
    def get_description(self) -> str:
        return (
            "🎮 **Mini RPG**\n\n"
            "🛡️ Sıra tabanlı RPG savaşı!\n\n"
            "**Kurallar:**\n"
            "• Her oyuncu bir karakter seçer (Savaşçı, Büyücü, Okçu)\n"
            "• Sırayla canavar ordusuna karşı saldırırsın\n"
            "• Saldırı, Savunma veya Ability kullanabilirsin\n"
            "• Tüm canavarları yenersen kazanacaksın!\n"
            "• Canın 0'a düşerse elenecesin\n\n"
            "**Karakterler:**\n"
            "⚔️ Savaşçı: Yüksek can, orta hasar\n"
            "🧙 Büyücü: Düşük can, yüksek hasar\n"
            "🎯 Okçu: Orta can, hızlı saldırı\n"
        )
    
    async def start(self, players: List[Dict]) -> str:
        """Start RPG game"""
        self.game_active = True
        self.players = {}
        
        # Initialize players
        for player in players:
            self.players[player['id']] = {
                'name': player['name'],
                'class': None,
                'hp': 0,
                'max_hp': 0,
                'attack': 0,
                'defense': 0,
                'score': 0,
                'alive': True
            }
        
        return "🎮 **Mini RPG Başladı!**\n\nLütfen karakterinizi seçin:\n⚔️ Savaşçı\n🧙 Büyücü\n🎯 Okçu\n\n'1', '2' veya '3' yazın."
    
    def select_class(self, user_id: int, class_choice: str) -> str:
        """Select character class"""
        if user_id not in self.players:
            return "⚠️ Oyunda değilsiniz!"
        
        if self.players[user_id]['class']:
            return "⚠️ Zaten karakter seçtiniz!"
        
        classes = {
            '1': {'name': 'Savaşçı', 'hp': 150, 'attack': 25, 'defense': 15, 'icon': '⚔️'},
            '2': {'name': 'Büyücü', 'hp': 100, 'attack': 40, 'defense': 5, 'icon': '🧙'},
            '3': {'name': 'Okçu', 'hp': 120, 'attack': 30, 'defense': 10, 'icon': '🎯'}
        }
        
        if class_choice not in classes:
            return "⚠️ Geçersiz seçim! 1, 2 veya 3 yazın."
        
        char = classes[class_choice]
        self.players[user_id].update({
            'class': char['name'],
            'hp': char['hp'],
            'max_hp': char['hp'],
            'attack': char['attack'],
            'defense': char['defense'],
            'icon': char['icon']
        })
        
        return f"{char['icon']} {self.players[user_id]['name']} {char['name']} seçti!"
    
    def all_selected(self) -> bool:
        """Check if all players selected class"""
        return all(p['class'] is not None for p in self.players.values())
    
    async def start_combat(self) -> str:
        """Start combat phase"""
        # Create monsters
        monster_count = len(self.players) * 2
        self.monsters = []
        for i in range(monster_count):
            self.monsters.append({
                'name': f'Canavar #{i+1}',
                'hp': 50 + random.randint(0, 30),
                'attack': 15 + random.randint(0, 10),
                'alive': True
            })
        
        self.turn_order = list(self.players.keys())
        random.shuffle(self.turn_order)
        self.current_turn = 0
        
        status = "🔥 **Savaş Başladı!**\n\n"
        status += self._get_status()
        status += f"\n\n🎯 Sıra: {self.players[self.turn_order[0]]['name']}\n"
        status += "Saldır, Savun veya Yetenek yazın."
        return status
    
    def _get_status(self) -> str:
        """Get current game status"""
        status = "👥 **Oyuncular:**\n"
        for pid, player in self.players.items():
            if player['alive']:
                status += f"{player['icon']} {player['name']}: {player['hp']}/{player['max_hp']} HP\n"
        
        alive_monsters = [m for m in self.monsters if m['alive']]
        status += f"\n👾 **Canavarlar:** {len(alive_monsters)} canlı\n"
        
        return status
    
    async def process_action(self, user_id: int, action: str) -> str:
        """Process player action"""
        if user_id != self.turn_order[self.current_turn]:
            return "⚠️ Sizin sıranız değil!"
        
        player = self.players[user_id]
        result = ""
        
        action = action.lower()
        
        if action in ['saldır', 'saldir', 'attack']:
            # Attack random monster
            alive_monsters = [m for m in self.monsters if m['alive']]
            if alive_monsters:
                target = random.choice(alive_monsters)
                damage = player['attack'] + random.randint(-5, 10)
                target['hp'] -= damage
                result = f"⚔️ {player['name']} {target['name']}'e {damage} hasar verdi!\n"
                
                if target['hp'] <= 0:
                    target['alive'] = False
                    player['score'] += 50
                    result += f"💀 {target['name']} yenildi! +50 puan\n"
        
        elif action in ['savun', 'defend']:
            # Defend
            player['defense'] += 10
            result = f"🛡️ {player['name']} savunma yaptı! Savunma +10\n"
        
        elif action in ['yetenek', 'ability', 'skill']:
            # Use special ability
            if player['class'] == 'Savaşçı':
                # AOE attack
                damage = player['attack'] // 2
                for monster in self.monsters:
                    if monster['alive']:
                        monster['hp'] -= damage
                        if monster['hp'] <= 0:
                            monster['alive'] = False
                result = f"💥 {player['name']} alan hasarlı saldırı yaptı!\n"
            
            elif player['class'] == 'Büyücü':
                # High damage single target
                alive_monsters = [m for m in self.monsters if m['alive']]
                if alive_monsters:
                    target = random.choice(alive_monsters)
                    damage = player['attack'] * 2
                    target['hp'] -= damage
                    result = f"✨ {player['name']} güçlü büyü yaptı! {damage} hasar!\n"
                    if target['hp'] <= 0:
                        target['alive'] = False
                        player['score'] += 50
            
            elif player['class'] == 'Okçu':
                # Multiple arrows
                for _ in range(3):
                    alive_monsters = [m for m in self.monsters if m['alive']]
                    if alive_monsters:
                        target = random.choice(alive_monsters)
                        damage = player['attack'] // 2
                        target['hp'] -= damage
                        if target['hp'] <= 0:
                            target['alive'] = False
                result = f"🎯 {player['name']} üçlü ok attı!\n"
        else:
            return "⚠️ Geçersiz aksiyon! 'Saldır', 'Savun' veya 'Yetenek' yazın."
        
        # Monster attacks
        alive_monsters = [m for m in self.monsters if m['alive']]
        if alive_monsters and player['alive']:
            attacker = random.choice(alive_monsters)
            damage = max(0, attacker['attack'] - player['defense'])
            player['hp'] -= damage
            result += f"👾 {attacker['name']} saldırdı! -{damage} HP\n"
            
            if player['hp'] <= 0:
                player['alive'] = False
                result += f"☠️ {player['name']} elendi!\n"
        
        # Reset defense bonus
        if action not in ['savun', 'defend']:
            player['defense'] = player['defense'] - 10 if player['defense'] > 0 else player['defense']
        
        # Check win/lose
        if not any(m['alive'] for m in self.monsters):
            result += "\n🏆 **ZAFER!** Tüm canavarlar yenildi!\n"
            return result
        
        if not any(p['alive'] for p in self.players.values()):
            result += "\n☠️ **YENILGİ!** Tüm oyuncular elendi!\n"
            return result
        
        # Next turn
        self.current_turn = (self.current_turn + 1) % len(self.turn_order)
        while not self.players[self.turn_order[self.current_turn]]['alive']:
            self.current_turn = (self.current_turn + 1) % len(self.turn_order)
        
        result += "\n" + self._get_status()
        result += f"\n🎯 Sıra: {self.players[self.turn_order[self.current_turn]]['name']}"
        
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
        
        # Winner is player with highest score
        if results['players']:
            winner = max(results['players'], key=lambda x: x['score'])
            results['winner_id'] = winner['id']
        
        return results
    
    def stop(self):
        """Stop game"""
        self.game_active = False