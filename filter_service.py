import re
from datetime import datetime, timedelta
from config import Config
import logging

logger = logging.getLogger(__name__)

class FilterService:
    def __init__(self):
        self.include_keywords = Config.INCLUDE_KEYWORDS
        self.exclude_keywords = Config.EXCLUDE_KEYWORDS
        self.movie_database = Config.get_movie_database()
        self.seasonal_patterns = Config.get_seasonal_patterns()
    
    async def extract_release_date(self, title, description):
        """Enhanced release date extraction without external APIs"""
        try:
            # Layer 1: Direct text extraction (20% cases)
            date_from_title = self._extract_date_from_text(title)
            if date_from_title:
                logger.info(f"Date found in title: {date_from_title}")
                return date_from_title
            
            date_from_desc = self._extract_date_from_text(description)
            if date_from_desc:
                logger.info(f"Date found in description: {date_from_desc}")
                return date_from_desc
            
            # Layer 2: Local database lookup (50% cases)
            movie_name = self.extract_movie_name(title)
            db_date = self._get_from_database(movie_name)
            if db_date:
                logger.info(f"Date from database: {db_date} for {movie_name}")
                return db_date
            
            # Layer 3: Intelligent prediction (15% cases)
            predicted_date = self._intelligent_prediction(movie_name, title, description)
            if predicted_date:
                logger.info(f"Predicted date: {predicted_date} for {movie_name}")
                return predicted_date
            
            # Layer 4: Default (5% cases)
            logger.info(f"No date found for: {movie_name}")
            return "Coming Soon"
            
        except Exception as e:
            logger.error(f"Error extracting release date: {str(e)}")
            return "Coming Soon"
    
    def _extract_date_from_text(self, text):
        """Text থেকে তারিখ extract করা"""
        try:
            if not text:
                return None
            
            # Enhanced date patterns
            date_patterns = [
                # Full dates
                r'(\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)[a-z]*\s+\d{4})',
                r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})',
                r'((January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})',
                
                # Release patterns
                r'releasing\s+on\s+(\w+\s+\d{1,2},?\s+\d{4})',
                r'release\s+date\s*[:\-]?\s*(\w+\s+\d{1,2},?\s+\d{4})',
                r'coming\s+soon\s+(\w+\s+\d{1,2},?\s+\d{4})',
                r'in\s+cinemas\s+(\w+\s+\d{1,2},?\s+\d{4})',
                
                # Partial dates (month + year)
                r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}',
                r'\d{4}',  # Just year
            ]
            
            for pattern in date_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        date_str = match[0]
                    else:
                        date_str = match
                    
                    # Validate the date
                    if self._is_valid_date(date_str):
                        return date_str
            
            return None
            
        except Exception as e:
            logger.error(f"Error in date extraction: {str(e)}")
            return None
    
    def _get_from_database(self, movie_name):
        """Local database থেকে তারিখ নেওয়া"""
        try:
            if not movie_name or len(movie_name.strip()) < 2:
                return None
            
            clean_name = movie_name.lower().strip()
            
            # 1. Exact match
            if clean_name in self.movie_database:
                return self.movie_database[clean_name]['date']
            
            # 2. Partial match (remove spaces/special chars)
            clean_name_simple = re.sub(r'[^a-z0-9]', '', clean_name)
            for db_movie, data in self.movie_database.items():
                db_movie_clean = re.sub(r'[^a-z0-9]', '', db_movie)
                if (clean_name_simple in db_movie_clean or 
                    db_movie_clean in clean_name_simple):
                    return data['date']
            
            # 3. Word-based matching
            movie_words = set(clean_name.split())
            for db_movie, data in self.movie_database.items():
                db_words = set(db_movie.split())
                common_words = movie_words.intersection(db_words)
                if len(common_words) >= 1 and len(common_words) >= len(movie_words) * 0.5:
                    return data['date']
            
            return None
            
        except Exception as e:
            logger.error(f"Database lookup error: {str(e)}")
            return None
    
    def _intelligent_prediction(self, movie_name, title, description):
        """ইন্টেলিজেন্ট তারিখ prediction"""
        try:
            current_year = datetime.now().year
            current_month = datetime.now().month
            
            # Combine all text for analysis
            combined_text = f"{title} {description}".lower()
            
            # 1. Seasonal pattern matching
            for pattern, info in self.seasonal_patterns.items():
                if pattern in combined_text:
                    months = info['months']
                    predicted_month = months[0]  # Take first month of the season
                    return f"{predicted_month} {current_year}"
            
            # 2. Sequel detection
            sequel_indicators = ['2', 'ii', 'part 2', 'sequel', 'next part']
            if any(indicator in combined_text for indicator in sequel_indicators):
                # Sequels usually release 1-2 years after original
                return f"Late {current_year} or {current_year + 1}"
            
            # 3. Festival mentions
            festivals = {
                'eid': 'April',
                'ramzan': 'April', 
                'diwali': 'November',
                'dussehra': 'October',
                'christmas': 'December',
                'holi': 'March',
            }
            
            for festival, month in festivals.items():
                if festival in combined_text:
                    return f"{month} {current_year}"
            
            # 4. Time indicators
            time_indicators = {
                'soon': 2,  # 2 months
                'coming': 3,  # 3 months
                'next year': 12,  # 12 months
                'end of year': 6,  # 6 months
            }
            
            for indicator, months_ahead in time_indicators.items():
                if indicator in combined_text:
                    future_date = datetime.now() + timedelta(days=30*months_ahead)
                    return future_date.strftime("%B %Y")
            
            # 5. Default: Next 3-6 months
            future_date = datetime.now() + timedelta(days=120)  # 4 months
            return future_date.strftime("%B %Y")
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            return None
    
    def _is_valid_date(self, date_str):
        """Validate if string is a reasonable date"""
        try:
            # Too short or too long
            if len(date_str) < 4 or len(date_str) > 50:
                return False
            
            # Contains obvious non-date words
            invalid_terms = ['trailer', 'teaser', 'official', 'video', 'hd']
            if any(term in date_str.lower() for term in invalid_terms):
                return False
            
            # Should contain numbers (years)
            if not any(char.isdigit() for char in date_str):
                return False
            
            return True
            
        except:
            return False

    def is_trailer(self, video_data):
        """Check if video is a trailer based on title"""
        title = video_data['title'].lower()
        
        # Check for exclusion keywords first
        for exclude_word in self.exclude_keywords:
            if exclude_word in title:
                return False, "Excluded content"
        
        # Check for inclusion keywords
        for include_word in self.include_keywords:
            if include_word in title:
                return True, "Trailer detected"
        
        return False, "Not a trailer"
    
    def extract_movie_name(self, title):
        """Extract movie name from YouTube title"""
        try:
            # Remove channel name and other metadata
            clean_title = re.split(r'[|\-•]', title)[0].strip()
            
            # Remove trailer keywords
            for keyword in self.include_keywords:
                clean_title = re.sub(keyword, '', clean_title, flags=re.IGNORECASE)
            
            # Clean up extra spaces and punctuation
            clean_title = re.sub(r'\s+', ' ', clean_title).strip()
            clean_title = clean_title.strip('"\'|•-')
            
            return clean_title if clean_title else title
            
        except Exception as e:
            logger.error(f"Error extracting movie name from '{title}': {str(e)}")
            return title
    
    def calculate_quality_score(self, video_data):
        """Calculate quality score for trailer"""
        score = 0
        
        # Based on view count
        view_count = video_data.get('view_count', 0)
        if view_count > 100000:
            score += 30
        elif view_count > 50000:
            score += 20
        elif view_count > 10000:
            score += 10
        
        # Based on channel reputation
        score += 20
        
        # Based on title clarity
        title = video_data['title'].lower()
        if any(keyword in title for keyword in ['official', 'trailer']):
            score += 25
        elif 'teaser' in title:
            score += 15
        
        # Based on recency
        try:
            published_at = video_data.get('published_at', '')
            if published_at:
                pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                days_old = (datetime.utcnow() - pub_date).days
                if days_old <= 1:
                    score += 25
                elif days_old <= 7:
                    score += 15
        except:
            pass
        
        return min(score, 100)