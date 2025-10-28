from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from handlers import bot_handlers
from scheduler import BotScheduler
from config import Config
from utils import setup_logging
import logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

def main():
    """Main function to start the bot"""
    
    # ✅ Ensure directories exist at startup
    import os
    os.makedirs('data', exist_ok=True)
    os.makedirs('backups', exist_ok=True)
    logger.info("Data directories ensured")
    
    # Create application
    application = Application.builder().token(Config.BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", bot_handlers.start))
    application.add_handler(CommandHandler("recent", bot_handlers.recent))
    application.add_handler(CommandHandler("health", bot_handlers.health))  # ✅ New health command
    application.add_handler(CallbackQueryHandler(bot_handlers.button_callback))
    
    # Add error handler - FIXED
    application.add_error_handler(bot_handlers.error_handler)
    
    # Start scheduler
    scheduler = BotScheduler(application)
    scheduler.start_scheduling()
    
    # Start bot
    logger.info("Bot is starting...")
    application.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()