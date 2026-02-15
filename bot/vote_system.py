import asyncio
from typing import Dict, Set
from telegram import Update
from telegram.ext import ContextTypes
import config
from utils.helpers import add_footer, calculate_percentage
from utils.constants import VOTE_CANCEL, VOTE_KICK

class VoteSystem:
    def __init__(self):
        self.active_votes: Dict[int, Dict] = {}
    
    async def start_vote(self, chat_id: int, vote_type: str, initiator_id: int, 
                        initiator_name: str, target_id: int = None, target_name: str = None,
                        total_players: int = 0) -> Dict:
        """Start a new vote"""
        if chat_id in self.active_votes:
            return {'success': False, 'message': '⚠️ Zaten aktif bir oylama var!'}
        
        vote_data = {
            'type': vote_type,
            'initiator_id': initiator_id,
            'target_id': target_id,
            'votes_yes': {initiator_id},
            'votes_no': set(),
            'total_players': total_players,
            'message': ''
        }
        
        if vote_type == VOTE_CANCEL:
            vote_data['message'] = f"🗳️ **Oyun İptal Oylaması**\n\n{initiator_name} oyunu bitirmek istiyor.\n\n✅ Kabul: 1/{total_players}\n❌ Ret: 0/{total_players}\n\n%{config.VOTE_PERCENTAGE} çoğunluk gerekli. ({config.VOTE_TIMEOUT} saniye)"
        elif vote_type == VOTE_KICK:
            vote_data['message'] = f"🗳️ **Oyuncu Atma Oylaması**\n\n{initiator_name}, {target_name} oyuncusunu atmak istiyor.\n\n✅ Kabul: 1/{total_players}\n❌ Ret: 0/{total_players}\n\n%{config.VOTE_PERCENTAGE} çoğunluk gerekli. ({config.VOTE_TIMEOUT} saniye)"
        
        self.active_votes[chat_id] = vote_data
        return {'success': True, 'message': vote_data['message']}
    
    def vote(self, chat_id: int, user_id: int, vote_yes: bool) -> Dict:
        """Cast a vote"""
        if chat_id not in self.active_votes:
            return {'success': False, 'message': '⚠️ Aktif oylama yok!'}
        
        vote_data = self.active_votes[chat_id]
        
        # Remove from both sets first
        vote_data['votes_yes'].discard(user_id)
        vote_data['votes_no'].discard(user_id)
        
        # Add to appropriate set
        if vote_yes:
            vote_data['votes_yes'].add(user_id)
        else:
            vote_data['votes_no'].add(user_id)
        
        return {'success': True}
    
    def check_vote_result(self, chat_id: int) -> Dict:
        """Check if vote passed or failed"""
        if chat_id not in self.active_votes:
            return {'finished': False}
        
        vote_data = self.active_votes[chat_id]
        yes_count = len(vote_data['votes_yes'])
        total = vote_data['total_players']
        
        yes_percentage = calculate_percentage(yes_count, total)
        
        if yes_percentage >= config.VOTE_PERCENTAGE:
            return {'finished': True, 'passed': True, 'target_id': vote_data.get('target_id')}
        
        # Check if it's impossible to pass
        remaining = total - yes_count - len(vote_data['votes_no'])
        max_possible = calculate_percentage(yes_count + remaining, total)
        
        if max_possible < config.VOTE_PERCENTAGE:
            return {'finished': True, 'passed': False}
        
        return {'finished': False, 'yes_count': yes_count, 'total': total}
    
    def cancel_vote(self, chat_id: int):
        """Cancel active vote"""
        if chat_id in self.active_votes:
            del self.active_votes[chat_id]
    
    def get_vote_status(self, chat_id: int) -> str:
        """Get current vote status message"""
        if chat_id not in self.active_votes:
            return "⚠️ Aktif oylama yok!"
        
        vote_data = self.active_votes[chat_id]
        yes_count = len(vote_data['votes_yes'])
        no_count = len(vote_data['votes_no'])
        total = vote_data['total_players']
        
        yes_percentage = calculate_percentage(yes_count, total)
        
        return f"✅ Kabul: {yes_count}/{total} (%{yes_percentage})\n❌ Ret: {no_count}/{total}"