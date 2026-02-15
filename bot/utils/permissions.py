from telegram import Update
import config

def is_creator(update: Update) -> bool:
    """Check if user is bot creator"""
    user = update.effective_user
    if not user:
        return False
    return user.username and f"@{user.username}" == config.BOT_CREATOR

def get_user_mention(user_id: int, username: str = None) -> str:
    """Get user mention string"""
    if username:
        return f"@{username}"
    return f"User {user_id}"