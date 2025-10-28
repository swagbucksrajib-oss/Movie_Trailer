from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import Config
import logging
from datetime import datetime

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )

def create_pagination_keyboard(page: int, total_pages: int, command: str):
    """Create optimized pagination keyboard"""
    try:
        keyboard = []
        
        # First page
        if page == 1 and total_pages > 1:
            keyboard.append([
                InlineKeyboardButton("❌ Cancel", callback_data="cancel"),
                InlineKeyboardButton(f"Next →", callback_data=f"{command}_{page + 1}")
            ])
        
        # Middle pages
        elif 1 < page < total_pages:
            keyboard.append([
                InlineKeyboardButton("← Previous", callback_data=f"{command}_{page - 1}"),
                InlineKeyboardButton(f"{page}/{total_pages}", callback_data="page_info"),
                InlineKeyboardButton(f"Next →", callback_data=f"{command}_{page + 1}")
            ])
        
        # Last page
        elif page == total_pages and total_pages > 1:
            keyboard.append([
                InlineKeyboardButton("← Previous", callback_data=f"{command}_{page - 1}"),
                InlineKeyboardButton("❌ Cancel", callback_data="cancel")
            ])
        
        # Single page
        else:
            keyboard.append([
                InlineKeyboardButton("❌ Cancel", callback_data="cancel")
            ])
        
        return InlineKeyboardMarkup(keyboard)
    
    except Exception as e:
        logging.error(f"Pagination error: {str(e)}")
        return InlineKeyboardMarkup([])

def format_trailer_list(trailers):
    """Format list of trailers for display with error handling"""
    try:
        if not trailers:
            return "No trailers found."
        
        formatted = []
        for i, trailer in enumerate(trailers, 1):
            # Truncate long movie names
            movie_name = trailer['movie_name']
            if len(movie_name) > 30:
                movie_name = movie_name[:27] + "..."
            
            formatted.append(
                f"{i}. <b>{movie_name}</b>\n"
                f"   📺 {trailer['channel_name']}\n"
                f"   📅 {trailer['release_date']}\n"
                f"   ⭐ {trailer.get('quality_score', 0)}/100\n"
                f"   <a href='{trailer['youtube_url']}'>Watch Trailer</a>\n"
            )
        
        return "\n".join(formatted)
    
    except Exception as e:
        logging.error(f"Error formatting trailer list: {str(e)}")
        return "Error loading trailers."

def get_user_info(update):
    """Extract user info from update with error handling"""
    try:
        user = update.effective_user
        return {
            'user_id': user.id,
            'username': user.username or 'Unknown',
            'first_name': user.first_name or 'User'
        }
    except Exception as e:
        logging.error(f"Error getting user info: {str(e)}")
        return {
            'user_id': 0,
            'username': 'Unknown',
            'first_name': 'User'
        }

def get_ist_time():
    """Get current IST time - Added for models.py compatibility"""
    return datetime.now(Config.TIMEZONE)