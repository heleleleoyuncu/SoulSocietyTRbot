#!/usr/bin/env python3
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from database import Database
from game_manager import GameManager
from utils.helpers import add_footer, format_stats
from utils.permissions import is_creator, get_user_mention
from utils.constants import *
import config

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Initialize database and game manager
db = Database()
game_manager = GameManager(db)

async def bismillah_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start game lobby"""
    user = update.effective_user
    chat = update.effective_chat
    
    # Ensure user is in database
    if not db.get_user(user.id):
        db.create_user(user.id, user.username or user.first_name)
    
    result = await game_manager.start_game_lobby(chat.id, user.id, user.first_name)
    await update.message.reply_text(add_footer(result))
    
    # If lobby created successfully, send game selection buttons
    if "oyun başlattı" in result:
        keyboard = [
            [InlineKeyboardButton("🎮 Mini RPG", callback_data=f"select_{GAME_RPG}")],
            [InlineKeyboardButton("🤔 Kimim Ben", callback_data=f"select_{GAME_KIMIMBEN}")],
            [InlineKeyboardButton("🎭 Emoji ile Anlat", callback_data=f"select_{GAME_EMOJI}")],
            [InlineKeyboardButton("💣 Bombayı Pasla", callback_data=f"select_{GAME_BOMB}")],
            [InlineKeyboardButton("🎯 Kelime Avı", callback_data=f"select_{GAME_KELIME}")],
            [InlineKeyboardButton("⌨️ Hızlı Yaz", callback_data=f"select_{GAME_HIZLI}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            add_footer("🎮 **Oyun Seçin:**\n\nOynamak istediğiniz oyunu seçin:"),
            reply_markup=reply_markup
        )

async def game_selection_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle game selection from inline buttons"""
    query = update.callback_query
    await query.answer()
    
    chat_id = query.message.chat_id
    game_type = query.data.replace("select_", "")
    
    result = game_manager.select_game(chat_id, game_type)
    await query.message.reply_text(add_footer(result))
    
    # If game selected, show start button
    if "seçildi" in result:
        await query.message.reply_text(
            add_footer(f"✅ Oyun seçildi!\n\n• Katılmak için: /katil\n• Hazır olmak için: /hazir\n• Başlatmak için: /baslat")
        )

async def katil_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Join game"""
    user = update.effective_user
    chat = update.effective_chat
    
    if not db.get_user(user.id):
        db.create_user(user.id, user.username or user.first_name)
    
    result = game_manager.join_game(chat.id, user.id, user.first_name)
    await update.message.reply_text(add_footer(result))

async def baslat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start the game"""
    chat = update.effective_chat
    
    result = await game_manager.start_game(chat.id)
    await update.message.reply_text(add_footer(result))

async def hazir_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mark as ready"""
    user = update.effective_user
    chat = update.effective_chat
    
    should_start, result = game_manager.set_ready(chat.id, user.id)
    await update.message.reply_text(add_footer(result))
    
    if should_start:
        await asyncio.sleep(2)
        start_result = await game_manager.start_game(chat.id)
        await update.message.reply_text(add_footer(start_result))

async def hakkinda_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show bot info"""
    info = (
        "🎮 **Eğlence Merkezi**\n\n"
        "Telegram'da oynanabilir eğlenceli oyunlar!\n\n"
        "**Oyunlar:**\n"
        "• Mini RPG: Sıra tabanlı RPG savaşı\n"
        "• Kimim Ben: Tahmin oyunu\n"
        "• Emoji ile Anlat: Emoji bulmacası\n"
        "• Bombayı Pasla: Zamanlı kelime oyunu\n"
        "• Kelime Avı: Harf toplama\n"
        "• Hızlı Yaz: Yazma hızı testi\n\n"
        "**Komutlar:**\n"
        "/bismillah - Oyun başlat\n"
        "/hakkinda - Bot bilgisi\n"
        "/gorusum - İstatistikler\n"
        "/iptal - Oyun bitirme oylaması\n"
        "/hazir - Erken başlama\n"
        "/cikis - Oyundan ayrıl\n\n"
        "Keyifli oyunlar! 🎉"
    )
    await update.message.reply_text(add_footer(info))

async def gorusum_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show user statistics"""
    user = update.effective_user
    chat = update.effective_chat
    
    user_data = db.get_user(user.id)
    if not user_data:
        db.create_user(user.id, user.username or user.first_name)
        user_data = db.get_user(user.id)
    
    stats = format_stats(user_data)
    
    # Check ban status
    ban = db.get_ban(user.id, chat.id)
    if ban:
        if ban['ban_type'] == BAN_PERMANENT:
            stats += f"\n🚫 Ban Durumu: Kalıcı\n"
        else:
            stats += f"\n🚫 Ban Durumu: {ban['games_remaining']} oyun\n"
    else:
        stats += "\n✅ Ban Durumu: Yok\n"
    
    await update.message.reply_text(add_footer(stats))

async def iptal_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start vote to cancel game"""
    user = update.effective_user
    chat = update.effective_chat
    
    if not game_manager.is_game_active(chat.id):
        await update.message.reply_text(add_footer("⚠️ Aktif oyun yok!"))
        return
    
    game = game_manager.get_game(chat.id)
    total_players = len(game['players'])
    
    result = await game_manager.vote_system.start_vote(
        chat.id, VOTE_CANCEL, user.id, user.first_name, 
        total_players=total_players
    )
    
    if result['success']:
        await update.message.reply_text(add_footer(result['message']))
        
        # Wait for vote timeout
        await asyncio.sleep(config.VOTE_TIMEOUT)
        
        vote_result = game_manager.vote_system.check_vote_result(chat.id)
        if vote_result['finished']:
            if vote_result['passed']:
                end_msg = await game_manager.end_game(chat.id, cancelled=True)
                await update.message.reply_text(add_footer("✅ Oylama geçti!\n\n" + end_msg))
            else:
                await update.message.reply_text(add_footer("❌ Oylama reddedildi!"))
            game_manager.vote_system.cancel_vote(chat.id)
    else:
        await update.message.reply_text(add_footer(result['message']))

async def yetkiliiptal_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin cancel game"""
    if not is_creator(update):
        await update.message.reply_text(add_footer("⚠️ Bu komutu sadece bot yaratıcısı kullanabilir!"))
        return
    
    chat = update.effective_chat
    
    if not game_manager.is_game_active(chat.id):
        await update.message.reply_text(add_footer("⚠️ Aktif oyun yok!"))
        return
    
    result = await game_manager.end_game(chat.id, cancelled=True)
    await update.message.reply_text(add_footer("✅ Oyun yaratıcı tarafından iptal edildi.\n\n" + result))

async def tekme_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start vote to kick player"""
    user = update.effective_user
    chat = update.effective_chat
    
    if not game_manager.is_game_active(chat.id):
        await update.message.reply_text(add_footer("⚠️ Aktif oyun yok!"))
        return
    
    # Get target user
    if not update.message.reply_to_message:
        await update.message.reply_text(add_footer("⚠️ Atmak istediğiniz kullanıcının mesajını yanıtlayın!"))
        return
    
    target_user = update.message.reply_to_message.from_user
    game = game_manager.get_game(chat.id)
    
    if target_user.id not in game['players']:
        await update.message.reply_text(add_footer("⚠️ Bu kullanıcı oyunda değil!"))
        return
    
    total_players = len(game['players'])
    
    result = await game_manager.vote_system.start_vote(
        chat.id, VOTE_KICK, user.id, user.first_name,
        target_id=target_user.id, target_name=target_user.first_name,
        total_players=total_players
    )
    
    if result['success']:
        await update.message.reply_text(add_footer(result['message']))
        
        # Wait for vote timeout
        await asyncio.sleep(config.VOTE_TIMEOUT)
        
        vote_result = game_manager.vote_system.check_vote_result(chat.id)
        if vote_result['finished']:
            if vote_result['passed']:
                # Kick player
                kick_msg = game_manager.leave_game(chat.id, target_user.id)
                await update.message.reply_text(add_footer(f"✅ Oylama geçti!\n\n{kick_msg}"))
            else:
                await update.message.reply_text(add_footer("❌ Oylama reddedildi!"))
            game_manager.vote_system.cancel_vote(chat.id)
    else:
        await update.message.reply_text(add_footer(result['message']))

async def yetkilitekme_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin kick player"""
    if not is_creator(update):
        await update.message.reply_text(add_footer("⚠️ Bu komutu sadece bot yaratıcısı kullanabilir!"))
        return
    
    chat = update.effective_chat
    
    if not game_manager.is_game_active(chat.id):
        await update.message.reply_text(add_footer("⚠️ Aktif oyun yok!"))
        return
    
    if not update.message.reply_to_message:
        await update.message.reply_text(add_footer("⚠️ Atmak istediğiniz kullanıcının mesajını yanıtlayın!"))
        return
    
    target_user = update.message.reply_to_message.from_user
    result = game_manager.leave_game(chat.id, target_user.id)
    await update.message.reply_text(add_footer(f"✅ Yaratıcı tarafından atıldı!\n\n{result}"))

async def sokus_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Temporary ban (5 games)"""
    if not is_creator(update):
        await update.message.reply_text(add_footer("⚠️ Bu komutu sadece bot yaratıcısı kullanabilir!"))
        return
    
    chat = update.effective_chat
    
    if not update.message.reply_to_message:
        await update.message.reply_text(add_footer("⚠️ Banlamak istediğiniz kullanıcının mesajını yanıtlayın!"))
        return
    
    target_user = update.message.reply_to_message.from_user
    game_manager.ban_system.ban_user_temporary(target_user.id, chat.id)
    
    await update.message.reply_text(
        add_footer(f"🚫 {target_user.first_name} 5 oyun boyunca banlandı!")
    )

async def sonsuzsokus_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Permanent ban"""
    if not is_creator(update):
        await update.message.reply_text(add_footer("⚠️ Bu komutu sadece bot yaratıcısı kullanabilir!"))
        return
    
    chat = update.effective_chat
    
    if not update.message.reply_to_message:
        await update.message.reply_text(add_footer("⚠️ Banlamak istediğiniz kullanıcının mesajını yanıtlayın!"))
        return
    
    target_user = update.message.reply_to_message.from_user
    game_manager.ban_system.ban_user_permanent(target_user.id, chat.id)
    
    await update.message.reply_text(
        add_footer(f"🚫 {target_user.first_name} kalıcı olarak banlandı!")
    )

async def kaldir_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remove ban"""
    if not is_creator(update):
        await update.message.reply_text(add_footer("⚠️ Bu komutu sadece bot yaratıcısı kullanabilir!"))
        return
    
    chat = update.effective_chat
    
    if not update.message.reply_to_message:
        await update.message.reply_text(add_footer("⚠️ Banı kaldırmak istediğiniz kullanıcının mesajını yanıtlayın!"))
        return
    
    target_user = update.message.reply_to_message.from_user
    game_manager.ban_system.unban_user(target_user.id, chat.id)
    
    await update.message.reply_text(
        add_footer(f"✅ {target_user.first_name} banı kaldırıldı!")
    )

async def cikis_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Leave game"""
    user = update.effective_user
    chat = update.effective_chat
    
    result = game_manager.leave_game(chat.id, user.id)
    await update.message.reply_text(add_footer(result))

async def handle_game_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle messages during game"""
    user = update.effective_user
    chat = update.effective_chat
    text = update.message.text
    
    if not game_manager.is_game_active(chat.id):
        return
    
    game = game_manager.get_game(chat.id)
    
    if game['status'] != 'playing' or not game['game_instance']:
        return
    
    game_instance = game['game_instance']
    game_type = game['game_type']
    
    # Handle different game types
    if game_type == GAME_RPG:
        if hasattr(game_instance, 'select_class') and game_instance.players.get(user.id, {}).get('class') is None:
            result = game_instance.select_class(user.id, text)
            await update.message.reply_text(add_footer(result))
            
            # Check if all selected
            if game_instance.all_selected():
                await asyncio.sleep(2)
                combat_start = await game_instance.start_combat()
                await update.message.reply_text(add_footer(combat_start))
        
        elif hasattr(game_instance, 'process_action'):
            result = await game_instance.process_action(user.id, text)
            if result:
                await update.message.reply_text(add_footer(result))
                
                # Check if game ended
                if not game_instance.game_active:
                    end_result = await game_manager.end_game(chat.id)
                    await update.message.reply_text(add_footer(end_result))
    
    elif game_type == GAME_KIMIMBEN:
        finished, result = await game_instance.guess(user.id, text)
        if result:
            await update.message.reply_text(add_footer(result))
        
        if finished:
            end_result = await game_manager.end_game(chat.id)
            await update.message.reply_text(add_footer(end_result))
    
    elif game_type == GAME_EMOJI:
        finished, result = await game_instance.guess(user.id, text)
        if result:
            await update.message.reply_text(add_footer(result))
        
        if finished and not game_instance.game_active:
            end_result = await game_manager.end_game(chat.id)
            await update.message.reply_text(add_footer(end_result))
    
    elif game_type == GAME_BOMB:
        finished, result = await game_instance.submit_word(user.id, text)
        if result:
            await update.message.reply_text(add_footer(result))
        
        if finished and not game_instance.game_active:
            end_result = await game_manager.end_game(chat.id)
            await update.message.reply_text(add_footer(end_result))
    
    elif game_type == GAME_KELIME:
        accepted, result = await game_instance.submit_word(user.id, text)
        if result:
            await update.message.reply_text(add_footer(result))
    
    elif game_type == GAME_HIZLI:
        finished, result = await game_instance.submit_text(user.id, text)
        if result:
            await update.message.reply_text(add_footer(result))
        
        if finished and not game_instance.game_active:
            end_result = await game_manager.end_game(chat.id)
            await update.message.reply_text(add_footer(end_result))

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Update {update} caused error {context.error}")

def main():
    """Start bot"""
    application = Application.builder().token(config.BOT_TOKEN).build()
    
    # Command handlers
    application.add_handler(CommandHandler("bismillah", bismillah_command))
    application.add_handler(CommandHandler("katil", katil_command))
    application.add_handler(CommandHandler("baslat", baslat_command))
    application.add_handler(CommandHandler("hakkinda", hakkinda_command))
    application.add_handler(CommandHandler("gorusum", gorusum_command))
    application.add_handler(CommandHandler("iptal", iptal_command))
    application.add_handler(CommandHandler("yetkiliiptal", yetkiliiptal_command))
    application.add_handler(CommandHandler("hazir", hazir_command))
    application.add_handler(CommandHandler("tekme", tekme_command))
    application.add_handler(CommandHandler("yetkilitekme", yetkilitekme_command))
    application.add_handler(CommandHandler("sokus", sokus_command))
    application.add_handler(CommandHandler("sonsuzsokus", sonsuzsokus_command))
    application.add_handler(CommandHandler("kaldir", kaldir_command))
    application.add_handler(CommandHandler("cikis", cikis_command))
    
    # Callback query handler for game selection
    application.add_handler(CallbackQueryHandler(game_selection_callback, pattern="^select_"))
    
    # Message handler for game interactions
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_game_message))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    logger.info("Bot başlatılıyor...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
