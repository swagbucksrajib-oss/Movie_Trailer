import os
import pytz
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram Bot Token
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    
    # YouTube API
    YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
    
    # Admin User ID
    ADMIN_ID = int(os.getenv('ADMIN_ID', 0))
    
    # Timezone
    TIMEZONE = pytz.timezone('Asia/Kolkata')
    
    # Scan Time (IST)
    SCAN_START_TIME = "20:55"  # 8:55 PM IST
    SCAN_END_TIME = "20:59"    # 8:59 PM IST  
    UPDATE_TIME = "21:00"      # 9:00 PM IST
    
    # Pagination
    ITEMS_PER_PAGE = 5
    
    # ✅ Improved Memory Management
    BATCH_SIZE_SEND = 3  # Reduced from 5 to 3 for better stability
    DELAY_BETWEEN_BATCHES = 3  # Increased from 2 to 3 seconds
    
    # ✅ New Settings for Better Performance
    CLEANUP_OLD_TRAILERS_DAYS = 30  # Auto-delete trailers older than 30 days
    MAX_TRAILERS_STORED = 1000  # Maximum trailers to store
    
    # Filter Keywords
    INCLUDE_KEYWORDS = ['teaser', 'trailer', 'official trailer', 'official teaser']
    EXCLUDE_KEYWORDS = ['speech', 'event', 'promo', 'interview', 'press meet', 'award', 'song']
    
    # API Rate Limiting
    API_DELAY_BETWEEN_REQUESTS = 1  # seconds
    
    # Smart Priority-Based Scanning
    CHANNEL_PRIORITY_CONFIG = {
        # High Priority - Daily active (8 videos)
        "UCq-Fj5jknLsUf-MWSy4_brA": 8,  # T-Series
        "UCZSNzBgFub_WWil6TOTYwAg": 8,  # Netflix India
        "UC4zWG9LccdWGUlF77L8toA": 8,   # Prime Video India
        "UC0PTktRYpZXb6On0_zFKWIg": 8,  # jiohotster
        "UCXOgAl4w-FQero1ERbGHpXQ": 8,  # ZEE5
        
        # Medium Priority - Weekly active (6 videos)
        "UC-LOdiPoxninevJ0DkleCLg": 6,  # MaddockFilms
        "UCKQKIY2YlI4L5QVg7hhfjrQ": 6,  # Dharma Productions
        "UCbTLwN10NoCU4WDzLf1JMOA": 6,  # YRF
        "UCjJKg01HAP01xCLVhDmnLhw": 6,  # Red Chillies Entertainment
        "UCSHLoG-bXj1aVA2T5y8t84A": 6,  # Balaji Motion Pictures
        "UCcXQd6kHKm0b41x8zMVMmMg": 6,  # JioStudios
        "UCrzx3ZPXEZpzEGLF1gIuORQ": 6,  # People Media factory
        "UCGqvJPRcv7aVFun-eTsatcA": 6,  # Star Studios
        
        # Low Priority - Monthly active (4 videos)
        "UCLbdVvreihwZRL6kwuEUYsA": 4,  # Thinkmisicindia
        "UCSM54qcBP60U61HOMm_SUqA": 4,  # Play DMF
        "UCKZSn5C-RzrLjuWJF8wWiDw": 4,  # Mythri Movie Makers
        "UCqXO3ktBw0D0sw1z5hZFeDg": 4,  # Tips films
        "UC3jMepkLKF8y4iiwWmAB3RA": 4,  # Zee Studios
        "UCumU_6FNxfHXTmeeFCYz6Yw": 4,  # DVV Entertainment
        "UCqZR7KVVsZRSfezZKJllxVQ": 4,  # Reliance Entertainment
        "UC_J44kyEsEB8LPlhfm2Xb4g": 4,  # Aashirvad Cinemas
        "UCOQNJjhXwvAScuELTT_i7cQ": 4,  # Sony LIV
        "UCFFbwnve3yF62-tVXkTyHqg": 4,  # Zee Music Company
        "UC_A7K2dXFsTMAciGmnNxy-Q": 4,  # saregamamusic
        "UCye6Oz0mg46S362LwARGVcA": 4,  # Universal Music India
        "UCn4rEMqKtwBQ6-oEwbd4PcA": 4,  # Sony Music South
        "UCXRLoewrwy4_10PuoMoUBug": 4,  # PrimeShowEntertainment
        "UCcSaP_opOVoYguv6eMYphTA": 4   # nvbfilms
    }
    
    # Default if channel not in config
    DEFAULT_MAX_RESULTS = 4
    
    # Data Files with backup
    USERS_FILE = 'data/users.json'
    TRAILERS_FILE = 'data/trailers.json'
    LOGS_FILE = 'data/logs.json'
    BACKUP_DIR = 'backups/'
    
    @staticmethod
    def get_ist_time():
        """Get current IST time"""
        return datetime.now(Config.TIMEZONE)
    
    @staticmethod
    def get_max_results_for_channel(channel_id):
        """Get max results for a channel based on priority"""
        return Config.CHANNEL_PRIORITY_CONFIG.get(channel_id, Config.DEFAULT_MAX_RESULTS)
    
    @staticmethod
    def get_approved_channels():
        """Get list of all approved channel IDs - FIXED"""
        return list(Config.CHANNEL_PRIORITY_CONFIG.keys())
    
    @staticmethod
    def get_movie_database():
        """Comprehensive movie release database"""
        return {
            # 2023 Released Movies
            'animal': {'date': 'December 1, 2023', 'confidence': 'high', 'language': 'hindi'},
            'dunki': {'date': 'December 21, 2023', 'confidence': 'high', 'language': 'hindi'},
            'salaar': {'date': 'December 22, 2023', 'confidence': 'high', 'language': 'telugu'},
            'tiger 3': {'date': 'November 12, 2023', 'confidence': 'high', 'language': 'hindi'},
            'jawan': {'date': 'September 7, 2023', 'confidence': 'high', 'language': 'hindi'},
            'pathaan': {'date': 'January 25, 2023', 'confidence': 'high', 'language': 'hindi'},
            'gadar 2': {'date': 'August 11, 2023', 'confidence': 'high', 'language': 'hindi'},
            'omg 2': {'date': 'August 11, 2023', 'confidence': 'high', 'language': 'hindi'},
            'rocky aur rani': {'date': 'July 28, 2023', 'confidence': 'high', 'language': 'hindi'},
            'bholaa': {'date': 'March 30, 2023', 'confidence': 'high', 'language': 'hindi'},
            'tu jhoothi main makkaar': {'date': 'March 8, 2023', 'confidence': 'high', 'language': 'hindi'},
            'selfiee': {'date': 'February 24, 2023', 'confidence': 'high', 'language': 'hindi'},
            'shehzada': {'date': 'February 17, 2023', 'confidence': 'high', 'language': 'hindi'},
            
            # 2024 Upcoming Movies
            'fighter': {'date': 'January 25, 2024', 'confidence': 'high', 'language': 'hindi'},
            'meri christmas': {'date': 'December 8, 2023', 'confidence': 'medium', 'language': 'hindi'},
            'sam bahadur': {'date': 'December 1, 2023', 'confidence': 'high', 'language': 'hindi'},
            'stree 2': {'date': 'August 15, 2024', 'confidence': 'medium', 'language': 'hindi'},
            'singham again': {'date': 'August 15, 2024', 'confidence': 'medium', 'language': 'hindi'},
            'pushpa 2': {'date': 'August 15, 2024', 'confidence': 'medium', 'language': 'telugu'},
            'devara': {'date': 'April 5, 2024', 'confidence': 'medium', 'language': 'telugu'},
            'game changer': {'date': '2024', 'confidence': 'low', 'language': 'telugu'},
            'kalki 2898 ad': {'date': '2024', 'confidence': 'medium', 'language': 'hindi'},
            'veda': {'date': '2024', 'confidence': 'low', 'language': 'hindi'},
            
            # South Indian Movies
            'leo': {'date': 'October 19, 2023', 'confidence': 'high', 'language': 'tamil'},
            'jailer': {'date': 'August 10, 2023', 'confidence': 'high', 'language': 'tamil'},
            'jigarthanda double x': {'date': 'November 10, 2023', 'confidence': 'high', 'language': 'tamil'},
            'salaar part 1': {'date': 'December 22, 2023', 'confidence': 'high', 'language': 'telugu'},
            'animal park': {'date': '2025', 'confidence': 'low', 'language': 'hindi'},
        }
    
    @staticmethod
    def get_seasonal_patterns():
        """Seasonal release patterns"""
        return {
            'eid': {'months': ['April', 'May'], 'confidence': 'high'},
            'diwali': {'months': ['October', 'November'], 'confidence': 'high'},
            'christmas': {'months': ['December'], 'confidence': 'high'},
            'republic': {'months': ['January'], 'confidence': 'medium'},
            'independence': {'months': ['August'], 'confidence': 'medium'},
            'summer': {'months': ['April', 'May', 'June'], 'confidence': 'low'},
            'winter': {'months': ['November', 'December'], 'confidence': 'low'},
        }