import requests
import time
import asyncio
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import Config
import logging

logger = logging.getLogger(__name__)

class YouTubeService:
    def __init__(self):
        self.api_key = Config.YOUTUBE_API_KEY
        self.youtube = build('youtube', 'v3', developerKey=self.api_key)
        self.last_request_time = 0
        self.request_interval = Config.API_DELAY_BETWEEN_REQUESTS
    
    async def rate_limited_request(self):
        """Implement rate limiting between requests"""
        time_since_last = time.time() - self.last_request_time
        if time_since_last < self.request_interval:
            await asyncio.sleep(self.request_interval - time_since_last)
        self.last_request_time = time.time()
    
    async def get_channel_videos(self, channel_id, max_results=None):
        """Get latest videos from a channel with smart priority-based limits"""
        try:
            # Use priority-based max_results if not specified
            if max_results is None:
                max_results = Config.get_max_results_for_channel(channel_id)
            
            logger.info(f"Scanning channel {channel_id} with {max_results} videos limit")
            
            await self.rate_limited_request()
            
            # Get uploads playlist ID
            channel_response = self.youtube.channels().list(
                part='contentDetails',
                id=channel_id
            ).execute()
            
            if not channel_response['items']:
                logger.warning(f"Channel {channel_id} not found or no content")
                return []
                
            uploads_playlist_id = channel_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
            
            await self.rate_limited_request()
            
            # Get videos from uploads playlist
            playlist_response = self.youtube.playlistItems().list(
                part='snippet',
                playlistId=uploads_playlist_id,
                maxResults=max_results
            ).execute()
            
            videos = []
            for item in playlist_response['items']:
                video_data = item['snippet']
                video_id = video_data['resourceId']['videoId']
                
                await self.rate_limited_request()
                
                # Get video details
                video_details = await self.get_video_details(video_id)
                if video_details:
                    videos.append({
                        'video_id': video_id,
                        'title': video_data['title'],
                        'description': video_data.get('description', ''),
                        'channel_id': channel_id,
                        'channel_title': video_data.get('channelTitle', ''),
                        'published_at': video_data.get('publishedAt', ''),
                        'thumbnail_url': video_data['thumbnails']['high']['url'],
                        'youtube_url': f'https://youtu.be/{video_id}',
                        'duration': video_details.get('duration', ''),
                        'view_count': video_details.get('view_count', 0)
                    })
            
            logger.info(f"Found {len(videos)} videos from channel {channel_id}")
            return videos
            
        except HttpError as e:
            if e.resp.status == 403:
                logger.error("YouTube API quota exceeded")
            elif e.resp.status == 429:
                logger.error("YouTube API rate limit exceeded")
                await asyncio.sleep(60)  # Wait 1 minute
            else:
                logger.error(f"YouTube API Error for channel {channel_id}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error for channel {channel_id}: {str(e)}")
            return []
    
    async def get_video_details(self, video_id):
        """Get additional video details with error handling"""
        try:
            await self.rate_limited_request()
            
            response = self.youtube.videos().list(
                part='contentDetails,statistics',
                id=video_id
            ).execute()
            
            if response['items']:
                video = response['items'][0]
                return {
                    'duration': video['contentDetails']['duration'],
                    'view_count': int(video['statistics'].get('viewCount', 0))
                }
            return None
            
        except Exception as e:
            logger.error(f"Error getting video details {video_id}: {str(e)}")
            return None