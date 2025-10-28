from youtube_service import YouTubeService
from filter_service import FilterService
from thumbnail_service import ThumbnailService  # নতুন ইম্পোর্ট
from config import Config
from models import db
import logging
from datetime import datetime, timedelta
import asyncio

logger = logging.getLogger(__name__)

class TrailerService:
    def __init__(self):
        self.youtube_service = YouTubeService()
        self.filter_service = FilterService()
        self.thumbnail_service = ThumbnailService()  # নতুন যোগ করুন
    
    async def scan_channels_with_progress(self, bot, chat_id=None):
        """Scan channels with live progress updates and smart priority system"""
        logger.info("Starting smart priority-based channel scan...")
        
        if chat_id:
            message = await bot.send_message(
                chat_id=chat_id,
                text="🔄 <b>Smart Scanning.....</b>\n⏳ Wait 5 minutes\n\n<b>Time Left: 5:00</b>",
                parse_mode='HTML'
            )
            message_id = message.message_id
            
            # Update timer with memory efficient loop
            for time_left in range(299, -1, -1):
                minutes = time_left // 60
                seconds = time_left % 60
                timer_text = f"{minutes}:{seconds:02d}"
                
                try:
                    await bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=f"🔄 <b>Smart Scanning.....</b>\n⏳ Wait 5 minutes\n\n<b>Time Left: {timer_text}</b>",
                        parse_mode='HTML'
                    )
                except Exception as e:
                    logger.debug(f"Timer update error: {str(e)}")
                
                await asyncio.sleep(1)
        
        # Actual scanning process with smart priority
        new_trailers = await self.scan_channels()
        
        if chat_id:
            if new_trailers:
                await bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=f"✅ <b>Smart Scan Completed!</b>\n\n🎬 Found {len(new_trailers)} new trailers\n🕘 Will be sent at 9:00 PM",
                    parse_mode='HTML'
                )
            else:
                await bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text="❌ <b>Smart Scan Completed!</b>\n\n📭 আজকে কোনো ট্রেইলার পাওয়া যায়নি ।।",
                    parse_mode='HTML'
                )
        
        return new_trailers
    
    async def scan_channels(self):
        """Scan all approved channels with smart priority-based limits"""
        logger.info("Starting 24-hour smart priority scan...")
        new_trailers = []
        
        # Calculate time range
        now = Config.get_ist_time()
        today_9pm = now.replace(hour=21, minute=0, second=0, microsecond=0)
        
        if now.hour < 21:
            start_time = today_9pm - timedelta(days=1)
        else:
            start_time = today_9pm
        
        end_time = start_time + timedelta(hours=23, minutes=59)
        
        logger.info(f"Smart scanning videos from {start_time} to {end_time}")
        
        # Get channels from Config
        approved_channels = Config.get_approved_channels()
        
        # Process channels in priority order (high priority first)
        priority_sorted_channels = sorted(
            approved_channels, 
            key=lambda x: Config.get_max_results_for_channel(x), 
            reverse=True
        )
        
        # Process channels in batches to manage memory
        batch_size = 5
        for i in range(0, len(priority_sorted_channels), batch_size):
            channel_batch = priority_sorted_channels[i:i + batch_size]
            
            for channel_id in channel_batch:
                try:
                    # Use smart priority-based scanning
                    videos = await self.youtube_service.get_channel_videos(channel_id)
                    
                    for video in videos:
                        try:
                            publish_time = datetime.fromisoformat(
                                video['published_at'].replace('Z', '+00:00')
                            ).replace(tzinfo=Config.TIMEZONE)
                            
                            if start_time <= publish_time <= end_time:
                                is_trailer, reason = self.filter_service.is_trailer(video)
                                
                                if is_trailer:
                                    existing = db.get_trailer(video['video_id'])
                                    
                                    if not existing:
                                        trailer_data = await self.process_trailer_data(video)
                                        new_trailer = db.add_trailer(trailer_data)
                                        new_trailers.append(new_trailer)
                                        logger.info(f"New trailer found: {trailer_data['movie_name']} (Priority: {Config.get_max_results_for_channel(channel_id)} videos)")
                        
                        except Exception as e:
                            logger.error(f"Error processing video: {str(e)}")
                            continue
                
                except Exception as e:
                    logger.error(f"Error scanning channel {channel_id}: {str(e)}")
            
            # Clear memory between batches
            await asyncio.sleep(1)
        
        # Log result with priority info
        if new_trailers:
            db.add_log({
                'action': 'Smart Priority Scan Completed',
                'details': f"Found {len(new_trailers)} new trailers using priority system",
                'user_count': len(db.get_all_users()),
                'trailer_count': db.get_trailers_count()
            })
        else:
            db.add_log({
                'action': 'Smart Priority Scan Completed', 
                'details': 'আজকে কোনো ট্রেইলার পাওয়া যায়নি (Priority System)',
                'user_count': len(db.get_all_users()),
                'trailer_count': db.get_trailers_count()
            })
        
        return new_trailers
    
    async def process_trailer_data(self, video_data):
        """Process raw video data into trailer format"""
        movie_name = self.filter_service.extract_movie_name(video_data['title'])
        
        # ASYNC call for release date
        release_date = await self.filter_service.extract_release_date(
            video_data['title'], 
            video_data['description']
        )
        
        quality_score = self.filter_service.calculate_quality_score(video_data)
        
        return {
            'trailer_id': video_data['video_id'],
            'movie_name': movie_name,
            'channel_id': video_data['channel_id'],
            'channel_name': video_data['channel_title'],
            'title': video_data['title'],
            'description': video_data.get('description', ''),
            'youtube_url': video_data['youtube_url'],
            'thumbnail_url': video_data['thumbnail_url'],
            'release_date': release_date,
            'duration': video_data.get('duration', ''),
            'view_count': video_data.get('view_count', 0),
            'published_at': video_data['published_at'],
            'quality_score': quality_score
        }
    
    def get_recent_trailers(self, page: int = 1, limit: int = None):
        """Get recent trailers with pagination - ✅ FIXED"""
        if limit is None:
            limit = Config.ITEMS_PER_PAGE  # ✅ ডিফল্ট ভ্যালু ব্যবহার করুন
        return db.get_recent_trailers(limit, page)
    
    async def send_trailer_to_users(self, trailer, bot):
        """Send trailer with REAL IMAGE thumbnail to all users"""
        users = db.get_all_users()
        caption = self.format_trailer_caption(trailer)
        
        batch_size = Config.BATCH_SIZE_SEND
        
        for i in range(0, len(users), batch_size):
            user_batch = users[i:i + batch_size]
            
            for user in user_batch:
                if user.get('is_active', True):
                    try:
                        # ✅ REAL IMAGE থাম্বনেল পাঠানো
                        success = await self.thumbnail_service.send_with_real_thumbnail(
                            bot, user['user_id'], trailer, caption
                        )
                        
                        if not success:
                            # Fallback - direct URL
                            await bot.send_photo(
                                chat_id=user['user_id'],
                                photo=f"https://img.youtube.com/vi/{trailer['trailer_id']}/hqdefault.jpg",
                                caption=caption,
                                parse_mode='HTML'
                            )
                        
                        logger.info(f"Trailer sent to {user['user_id']}")
                        
                    except Exception as e:
                        logger.error(f"Error sending to {user['user_id']}: {str(e)}")
                        # Ultimate fallback - text message
                        await bot.send_message(
                            chat_id=user['user_id'],
                            text=caption,
                            parse_mode='HTML',
                            disable_web_page_preview=False
                        )
            
            # Batch delay
            if i + batch_size < len(users):
                await asyncio.sleep(Config.DELAY_BETWEEN_BATCHES)
    
    def format_trailer_caption(self, trailer):
        """Format trailer caption with HTML"""
        return f"""<b>🎬 {trailer['movie_name']}</b>

📺 <b>Channel:</b> {trailer['channel_name']}
🎪 <b>Title:</b> {trailer['title']}
📅 <b>Release:</b> {trailer['release_date']}
👁️ <b>Views:</b> {trailer.get('view_count', 0):,}
⭐ <b>Quality Score:</b> {trailer.get('quality_score', 0)}/100
📹 <b>Duration:</b> {trailer.get('duration', 'N/A')}

🔗 <a href="{trailer['youtube_url']}">Watch on YouTube</a>

#Trailer #Movie"""