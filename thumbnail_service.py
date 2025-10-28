import logging
import requests
from telegram import InputFile
import io
from config import Config

logger = logging.getLogger(__name__)

class ThumbnailService:
    def __init__(self):
        pass
    
    def get_thumbnail_bytes(self, video_id):
        """Simple HD thumbnail download without FFmpeg"""
        try:
            # Try different quality thumbnails in order
            thumbnail_urls = [
                f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",  # HD
                f"https://img.youtube.com/vi/{video_id}/sddefault.jpg",      # Standard
                f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",      # High Quality
            ]
            
            for url in thumbnail_urls:
                try:
                    response = requests.get(url, timeout=10)
                    if response.status_code == 200:
                        image_data = response.content
                        
                        # Basic validation - HD images are larger
                        if len(image_data) > 8000:  # Minimum size for decent quality
                            logger.info(f"✅ Thumbnail found: {url} ({len(image_data)} bytes)")
                            return image_data
                        else:
                            logger.warning(f"❌ Small thumbnail: {url} ({len(image_data)} bytes)")
                            
                except Exception as e:
                    logger.debug(f"Thumbnail {url} failed: {str(e)}")
                    continue
            
            logger.warning(f"No valid thumbnail found for {video_id}")
            return None
            
        except Exception as e:
            logger.error(f"Thumbnail download error for {video_id}: {str(e)}")
            return None
    
    async def send_with_real_thumbnail(self, bot, chat_id, trailer, caption):
        """Send with HD thumbnail using simple requests"""
        try:
            # Get thumbnail bytes
            thumbnail_bytes = self.get_thumbnail_bytes(trailer['trailer_id'])
            
            if thumbnail_bytes:
                # Create InputFile from bytes
                photo_file = InputFile(
                    io.BytesIO(thumbnail_bytes), 
                    filename=f"thumbnail_{trailer['trailer_id']}.jpg"
                )
                
                # Send as real image file
                await bot.send_photo(
                    chat_id=chat_id,
                    photo=photo_file,
                    caption=caption,
                    parse_mode='HTML'
                )
                logger.info(f"✅ Real thumbnail sent for {trailer['movie_name']}")
                return True
                
        except Exception as e:
            logger.error(f"Real thumbnail failed: {str(e)}")
        
        # Fallback: Direct URL method (Telegram will download)
        try:
            await bot.send_photo(
                chat_id=chat_id,
                photo=f"https://img.youtube.com/vi/{trailer['trailer_id']}/maxresdefault.jpg",
                caption=caption,
                parse_mode='HTML'
            )
            logger.info(f"📸 URL thumbnail sent for {trailer['movie_name']}")
            return True
        except Exception as e:
            logger.error(f"URL thumbnail also failed: {str(e)}")
            
            # Ultimate fallback: Text message with preview
            await bot.send_message(
                chat_id=chat_id,
                text=caption,
                parse_mode='HTML',
                disable_web_page_preview=False
            )
            return False