import json
import os
import shutil
from datetime import datetime, timedelta
from typing import List, Dict, Any
from config import Config
import logging

logger = logging.getLogger(__name__)

class JSONDatabase:
    def __init__(self):
        self.users_file = Config.USERS_FILE
        self.trailers_file = Config.TRAILERS_FILE
        self.logs_file = Config.LOGS_FILE
        self.backup_dir = Config.BACKUP_DIR
        self._ensure_data_directory()
    
    def _ensure_data_directory(self):
        """Create data directory and files if not exists"""
        try:
            # Create data directory
            os.makedirs('data', exist_ok=True)
            os.makedirs(self.backup_dir, exist_ok=True)
            
            # Create files with empty data if they don't exist
            if not os.path.exists(self.users_file):
                logger.info(f"Creating {self.users_file}")
                with open(self.users_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, indent=2)
            
            if not os.path.exists(self.trailers_file):
                logger.info(f"Creating {self.trailers_file}")
                with open(self.trailers_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, indent=2)
            
            if not os.path.exists(self.logs_file):
                logger.info(f"Creating {self.logs_file}")
                with open(self.logs_file, 'w', encoding='utf-8') as f:
                    json.dump([], f, indent=2)
                    
            logger.info("Data directory and files initialized successfully")
                
        except Exception as e:
            logger.error(f"Error creating directories: {str(e)}")
            raise
    
    def _load_data(self, file_path: str) -> List[Dict]:
        """Load data from JSON file with better error handling"""
        try:
            if not os.path.exists(file_path):
                logger.warning(f"File {file_path} does not exist, creating...")
                self._ensure_data_directory()
                return []
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data
                
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f"Error loading {file_path}: {str(e)}, creating new file")
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump([], f)
            return []
        except Exception as e:
            logger.error(f"Unexpected error loading {file_path}: {str(e)}")
            return []
    
    def _save_data(self, file_path: str, data: List[Dict]):
        """Save data to JSON file with error handling"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
                
        except Exception as e:
            logger.error(f"Error saving {file_path}: {str(e)}")
            raise

    # ✅ ALL MISSING METHODS ADDED:

    def get_user(self, user_id: int) -> Dict:
        """Get user by user_id"""
        try:
            users = self._load_data(self.users_file)
            for user in users:
                if user.get('user_id') == user_id:
                    return user
            return None
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {str(e)}")
            return None

    def add_user(self, user_data: Dict):
        """Add new user"""
        try:
            users = self._load_data(self.users_file)
            
            # Check if user exists
            for user in users:
                if user.get('user_id') == user_data['user_id']:
                    return user
            
            # Add new user
            user_data['join_date'] = datetime.now().isoformat()
            user_data['is_active'] = True
            users.append(user_data)
            self._save_data(self.users_file, users)
            return user_data
            
        except Exception as e:
            logger.error(f"Error adding user: {str(e)}")
            raise

    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        try:
            return self._load_data(self.users_file)
        except Exception as e:
            logger.error(f"Error getting all users: {str(e)}")
            return []

    def get_trailer(self, trailer_id: str) -> Dict:
        """Get trailer by trailer_id"""
        try:
            trailers = self._load_data(self.trailers_file)
            for trailer in trailers:
                if trailer.get('trailer_id') == trailer_id:
                    return trailer
            return None
        except Exception as e:
            logger.error(f"Error getting trailer {trailer_id}: {str(e)}")
            return None

    def add_trailer(self, trailer_data: Dict):
        """Add new trailer"""
        try:
            trailers = self._load_data(self.trailers_file)
            
            # Check if trailer exists
            for trailer in trailers:
                if trailer.get('trailer_id') == trailer_data['trailer_id']:
                    return trailer
            
            # Add new trailer
            trailer_data['created_at'] = datetime.now().isoformat()
            trailer_data['is_duplicate'] = False
            trailers.append(trailer_data)
            self._save_data(self.trailers_file, trailers)
            return trailer_data
            
        except Exception as e:
            logger.error(f"Error adding trailer: {str(e)}")
            raise

    def get_recent_trailers(self, limit: int = 5, page: int = 1) -> tuple:
        """Get recent trailers with pagination"""
        try:
            trailers = self._load_data(self.trailers_file)
            
            # Filter non-duplicates and sort by published date
            valid_trailers = [t for t in trailers if not t.get('is_duplicate', False)]
            valid_trailers.sort(key=lambda x: x.get('published_at', ''), reverse=True)
            
            # Pagination
            start_idx = (page - 1) * limit
            end_idx = start_idx + limit
            paginated_trailers = valid_trailers[start_idx:end_idx]
            
            return paginated_trailers, len(valid_trailers)
        except Exception as e:
            logger.error(f"Error getting recent trailers: {str(e)}")
            return [], 0

    def get_trailers_count(self) -> int:
        """Get count of all trailers"""
        try:
            trailers = self._load_data(self.trailers_file)
            return len([t for t in trailers if not t.get('is_duplicate', False)])
        except Exception as e:
            logger.error(f"Error getting trailers count: {str(e)}")
            return 0

    def add_log(self, log_data: Dict):
        """Add log entry"""
        try:
            logs = self._load_data(self.logs_file)
            log_data['timestamp'] = datetime.now().isoformat()
            logs.append(log_data)
            self._save_data(self.logs_file, logs)
        except Exception as e:
            logger.error(f"Error adding log: {str(e)}")

    def auto_backup(self):
        """Auto backup data files"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            for file in [self.users_file, self.trailers_file, self.logs_file]:
                if os.path.exists(file):
                    shutil.copy2(file, f"{self.backup_dir}/{os.path.basename(file)}_{timestamp}.json")
                    logger.info(f"Backup created: {os.path.basename(file)}_{timestamp}.json")
        except Exception as e:
            logger.error(f"Backup error: {str(e)}")

# Global database instance
db = JSONDatabase()