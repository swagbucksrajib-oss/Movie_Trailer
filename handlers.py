from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackContext
from models import db
from trailer_service import TrailerService
from utils import create_pagination_keyboard, format_trailer_list, get_user_info, get_ist_time
from config import Config
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class BotHandlers:
    def __init__(self):
        self.trailer_service = TrailerService()
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user_info = get_user_info(update)
        
        # Check if user is new or existing
        user = db.get_user(user_info['user_id'])
        is_new_user = not user
        
        if is_new_user:
            # Register new user
            user = db.add_user({
                'user_id': user_info['user_id'],
                'username': user_info['username'],
                'first_name': user_info['first_name']
            })
            logger.info(f"New user registered: {user_info['user_id']}")
            welcome_message = self.get_welcome_message(user_info, is_new=True)
        else:
            # Existing user
            welcome_message = self.get_welcome_message(user_info, is_new=False)
        
        await update.message.reply_text(welcome_message, parse_mode='HTML')
    
    def get_welcome_message(self, user_info: dict, is_new: bool):
        """Get appropriate welcome message based on user status"""
        
        if is_new:
            return f"""Welcome to Movie Trailer Pro!⚡

🧿 <b>Your Personal Trailer Assistant</b>

📺 <b>Monitoring:</b> 28 Official Channels
🎯 <b>Quality:</b> Pure Trailers Only
⏰ <b>Auto-Scan Time:</b> 8:55 PM - 8:59PM IST
🕘 <b>Daily Update:</b> 9:00 PM IST

<b>Available Commands:</b>
/start - Get today's trailer updates 
/recent - View recent trailers

Trailers will be updated daily at 9:00 PM IST, stay tuned! 🎬"""
        
        else:
            return f"""Hi {user_info['first_name']}! 👋

✅ <b>You are registered with the Movie Trailers Bot !!</b>
So you will automatically get trailers at 9:00 PM. Stay tuned ❤️🌟 

🎬 <b>Movie Trailer Pro</b> ⚡

📺 <b>Monitoring:</b> 28 Official Channels
🎯 <b>Quality:</b> Pure Trailers Only
⏰ <b>Auto-Scan Time:</b> 8:55 PM - 8:59PM IST
🕘 <b>Daily Update:</b> 9:00 PM IST

<b>Available Commands:</b>
/start - Get today's trailer updates 
/recent - View recent trailers

📢 <b>OWNER:</b> @rimilz_bot 

Trailers will be updated daily at 9:00 PM IST, stay tuned! 🎉"""
    
    async def recent(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /recent command with pagination - FIXED pagination"""
        page = 1
        
        trailers, total = self.trailer_service.get_recent_trailers(page)
        total_pages = max(1, (total + Config.ITEMS_PER_PAGE - 1) // Config.ITEMS_PER_PAGE)
        
        if not trailers:
            await update.message.reply_text("🚫 যদি ট্রেইলার না পাই, তাহলে কিছু বলবে ?? শুধু এটা বলুন ।।")
            return
        
        message = f"<b>🎬 Recent Trailers</b> (Page {page}/{total_pages})\n\n"
        message += format_trailer_list(trailers)
        
        keyboard = create_pagination_keyboard(page, total_pages, "recent")
        
        await update.message.reply_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML',
            disable_web_page_preview=True
        )
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == "cancel":
            await query.edit_message_text("Operation cancelled.")
            return
        
        if data.startswith("recent_"):
            page = int(data.split("_")[1])
            await self.show_recent_page(query, page)
    
    async def show_recent_page(self, query, page: int):
        """Show specific page of recent trailers - FIXED pagination"""
        trailers, total = self.trailer_service.get_recent_trailers(page)
        total_pages = max(1, (total + Config.ITEMS_PER_PAGE - 1) // Config.ITEMS_PER_PAGE)
        
        if not trailers:
            await query.edit_message_text("No trailers found for this page.")
            return
        
        message = f"<b>🎬 Recent Trailers</b> (Page {page}/{total_pages})\n\n"
        message += format_trailer_list(trailers)
        
        keyboard = create_pagination_keyboard(page, total_pages, "recent")
        
        await query.edit_message_text(
            message,
            reply_markup=keyboard,
            parse_mode='HTML',
            disable_web_page_preview=True
        )
    
    async def health(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Health check for bot - ADMIN ONLY"""
        try:
            user_info = get_user_info(update)
            
            # ✅ STRICT ADMIN CHECK - শুধু এডমিন দেখতে পাবে
            if user_info['user_id'] != Config.ADMIN_ID:
                await update.message.reply_text(
                    "❌ <b>Access Denied</b>\n\n"
                    "This command is for admin only.",
                    parse_mode='HTML'
                )
                logger.warning(f"Non-admin user {user_info['user_id']} tried to access /health")
                return
            
            # Get current time using utils function
            current_time = get_ist_time().strftime('%Y-%m-%d %H:%M:%S')
            
            users_count = len(db.get_all_users())
            trailers_count = db.get_trailers_count()
            
            status_text = f"""🤖 <b>Bot Status Report</b>

👥 <b>Users:</b> {users_count}
🎬 <b>Trailers:</b> {trailers_count}
🕒 <b>Last Check:</b> {current_time}
📊 <b>Channels Monitoring:</b> {len(Config.get_approved_channels())}

✅ <b>Status:</b> All Systems Operational

👑 <b>Admin Access</b>"""

            await update.message.reply_text(status_text, parse_mode='HTML')
            
        except Exception as e:
            logger.error(f"Health check error: {str(e)}")
            await update.message.reply_text(
                f"❌ Error getting status: {str(e)}\n\n"
                "But don't worry, the bot is still running! 🚀"
            )
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        logger.error(f"Exception while handling an update: {context.error}")
        
        try:
            if update and update.message:
                await update.message.reply_text(
                    "Sorry, something went wrong. Please try again later."
                )
        except Exception as e:
            logger.error(f"Error in error handler: {e}")

# Create handler instance
bot_handlers = BotHandlers()