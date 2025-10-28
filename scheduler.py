from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from telegram.ext import Application
from trailer_service import TrailerService
from models import db
from config import Config
import logging
import asyncio
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class BotScheduler:
    def __init__(self, application: Application):
        self.application = application
        self.trailer_service = TrailerService()
        self.scheduler = BackgroundScheduler()
    
    def start_scheduling(self):
        """Start all scheduled tasks"""
        # Daily scan at 8:55 PM IST with progress - FIXED timezone
        self.scheduler.add_job(
            self.daily_scan_with_progress,
            trigger=CronTrigger(hour=20, minute=55, timezone=Config.TIMEZONE),
            id='daily_scan'
        )
        
        # Daily update at 9:00 PM IST - FIXED timezone
        self.scheduler.add_job(
            self.daily_update,
            trigger=CronTrigger(hour=21, minute=0, timezone=Config.TIMEZONE),
            id='daily_update'
        )
        
        # Auto backup at 2:00 AM IST
        self.scheduler.add_job(
            self.auto_backup,
            trigger=CronTrigger(hour=2, minute=0, timezone=Config.TIMEZONE),
            id='auto_backup'
        )
        
        self.scheduler.start()
        logger.info("Scheduler started successfully")
    
    def daily_scan_with_progress(self):
        """Daily channel scan with live progress"""
        logger.info("Starting daily scan with progress...")
        
        try:
            # Run scan with progress (send to admin or log channel)
            asyncio.run_coroutine_threadsafe(
                self.trailer_service.scan_channels_with_progress(
                    self.application.bot, 
                    Config.ADMIN_ID  # Send progress to admin
                ),
                self.application.loop
            )
            
        except Exception as e:
            logger.error(f"Error in daily scan with progress: {str(e)}")
    
    def daily_update(self):
        """Daily trailer update to users - FIXED"""
        logger.info("Starting daily trailer update...")
        
        try:
            # Get recent trailers from database
            trailers, total = db.get_recent_trailers(limit=50)
            
            if not trailers:
                logger.info("No trailers found for daily update")
                return
                
            now = datetime.now(Config.TIMEZONE)
            today_9pm = now.replace(hour=21, minute=0, second=0, microsecond=0)
            
            if now.hour < 21:
                start_time = today_9pm - timedelta(days=1)
            else:
                start_time = today_9pm
            
            recent_trailers = []
            for trailer in trailers:
                if not trailer.get('is_duplicate', False):
                    published_str = trailer.get('published_at', '')
                    if published_str:
                        try:
                            published_time = datetime.fromisoformat(
                                published_str.replace('Z', '+00:00')
                            ).replace(tzinfo=Config.TIMEZONE)
                            if start_time <= published_time <= (start_time + timedelta(hours=23, minutes=59)):
                                recent_trailers.append(trailer)
                        except Exception as e:
                            logger.error(f"Error parsing date for trailer {trailer.get('trailer_id')}: {e}")
                            continue
            
            # Send to users
            if recent_trailers:
                for trailer in recent_trailers:
                    asyncio.run_coroutine_threadsafe(
                        self.send_trailer_to_all_users(trailer),
                        self.application.loop
                    )
                logger.info(f"Daily update completed. Sent {len(recent_trailers)} trailers")
            else:
                logger.info("No recent trailers found for daily update")
            
        except Exception as e:
            logger.error(f"Error in daily update: {str(e)}")
    
    async def send_trailer_to_all_users(self, trailer):
        """Send trailer to all users"""
        try:
            bot = self.application.bot
            await self.trailer_service.send_trailer_to_users(trailer, bot)
        except Exception as e:
            logger.error(f"Error sending trailer {trailer.get('trailer_id', 'unknown')}: {str(e)}")
    
    def auto_backup(self):
        """Auto backup data files"""
        try:
            db.auto_backup()
            logger.info("Auto backup completed successfully")
        except Exception as e:
            logger.error(f"Auto backup error: {str(e)}")