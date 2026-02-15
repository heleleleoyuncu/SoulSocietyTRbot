import config
from typing import Optional

def add_footer(text: str) -> str:
    """Add developer footer to message"""
    return text + config.DEVELOPER_FOOTER

def format_stats(user_data: dict) -> str:
    """Format user statistics"""
    level = user_data.get('level', 1)
    xp = user_data.get('xp', 0)
    wins = user_data.get('wins', 0)
    losses = user_data.get('losses', 0)
    total_score = user_data.get('total_score', 0)
    
    xp_needed = config.LEVEL_UP_BASE * level
    
    stats = f"📊 **İstatistikleriniz**\n\n"
    stats += f"⭐ Seviye: {level}\n"
    stats += f"✨ XP: {xp}/{xp_needed}\n"
    stats += f"🏆 Galibiyet: {wins}\n"
    stats += f"❌ Mağlubiyet: {losses}\n"
    stats += f"🎯 Toplam Puan: {total_score}\n"
    
    return stats

def calculate_percentage(count: int, total: int) -> int:
    """Calculate percentage"""
    if total == 0:
        return 0
    return int((count / total) * 100)