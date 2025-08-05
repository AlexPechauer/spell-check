#!/usr/bin/env python3
"""
Redis-based keystroke buffer implementation.
"""

import time
import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
import redis


class RedisKeystrokeBuffer:
    """Redis-based keystroke buffer with session management."""
    
    def __init__(self, redis_host: str = 'localhost', redis_port: int = 6379, 
                 redis_db: int = 0, session_timeout: int = 3600):
        """
        Initialize Redis buffer.
        
        Args:
            redis_host: Redis server host
            redis_port: Redis server port
            redis_db: Redis database number
            session_timeout: Session timeout in seconds
        """
        self.redis_client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            decode_responses=True
        )
        self.session_timeout = session_timeout
        self.current_session_id = None
        self.logger = logging.getLogger(__name__)
        
        # Test Redis connection
        try:
            self.redis_client.ping()
            self.logger.info(f"Connected to Redis at {redis_host}:{redis_port}")
        except redis.ConnectionError as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def start_new_session(self) -> str:
        """Start a new typing session and return session ID."""
        self.current_session_id = f"session:{int(time.time())}"
        self.logger.info(f"Started new session: {self.current_session_id}")
        return self.current_session_id
    
    def add_keystroke(self, keystroke: str, session_id: Optional[str] = None) -> bool:
        """
        Add a keystroke to the current session.
        
        Args:
            keystroke: The keystroke to add
            session_id: Optional session ID (uses current if not provided)
            
        Returns:
            True if successful, False otherwise
        """
        if not session_id:
            session_id = self.current_session_id
        
        # If no session exists, start a new one
        if not session_id:
            session_id = self.start_new_session()
        
        try:
            # Add keystroke to session list
            self.redis_client.rpush(f"{session_id}:keystrokes", keystroke)
            
            # Update session timestamp
            self.redis_client.setex(f"{session_id}:timestamp", self.session_timeout, time.time())
            
            return True
        except Exception as e:
            self.logger.error(f"Error adding keystroke: {e}")
            return False
    
    def get_session_keystrokes(self, session_id: Optional[str] = None) -> List[str]:
        """
        Get all keystrokes for a session.
        
        Args:
            session_id: Optional session ID (uses current if not provided)
            
        Returns:
            List of keystrokes
        """
        if not session_id:
            session_id = self.current_session_id
        
        if not session_id:
            return []
        
        try:
            keystrokes = self.redis_client.lrange(f"{session_id}:keystrokes", 0, -1)
            return keystrokes
        except Exception as e:
            self.logger.error(f"Error getting keystrokes: {e}")
            return []
    
    def get_session_text(self, session_id: Optional[str] = None) -> str:
        """
        Get the complete text for a session.
        
        Args:
            session_id: Optional session ID (uses current if not provided)
            
        Returns:
            Complete text string
        """
        keystrokes = self.get_session_keystrokes(session_id)
        return ''.join(keystrokes)
    
    def clear_session(self, session_id: Optional[str] = None) -> bool:
        """
        Clear all keystrokes for a session.
        
        Args:
            session_id: Optional session ID (uses current if not provided)
            
        Returns:
            True if successful, False otherwise
        """
        if not session_id:
            session_id = self.current_session_id
        
        if not session_id:
            return False
        
        try:
            # Remove keystrokes and timestamp
            self.redis_client.delete(f"{session_id}:keystrokes")
            self.redis_client.delete(f"{session_id}:timestamp")
            return True
        except Exception as e:
            self.logger.error(f"Error clearing session: {e}")
            return False
    
    def get_session_info(self, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get information about a session.
        
        Args:
            session_id: Optional session ID (uses current if not provided)
            
        Returns:
            Dictionary with session information
        """
        if not session_id:
            session_id = self.current_session_id
        
        if not session_id:
            return {}
        
        try:
            keystrokes = self.get_session_keystrokes(session_id)
            timestamp = self.redis_client.get(f"{session_id}:timestamp")
            
            return {
                'session_id': session_id,
                'keystroke_count': len(keystrokes),
                'timestamp': float(timestamp) if timestamp else None,
                'text': ''.join(keystrokes)
            }
        except Exception as e:
            self.logger.error(f"Error getting session info: {e}")
            return {}
    
    def list_active_sessions(self) -> List[str]:
        """
        List all active sessions.
        
        Returns:
            List of active session IDs
        """
        try:
            # Get all session keys
            session_keys = self.redis_client.keys("session:*:timestamp")
            session_ids = []
            
            for key in session_keys:
                # Extract session ID from key (format: session:timestamp:1234567890)
                parts = key.split(':')
                if len(parts) >= 2:
                    session_ids.append(f"{parts[0]}:{parts[1]}")
            
            return session_ids
        except Exception as e:
            self.logger.error(f"Error listing sessions: {e}")
            return []
    
    def cleanup_expired_sessions(self) -> int:
        """
        Clean up expired sessions.
        
        Returns:
            Number of sessions cleaned up
        """
        try:
            active_sessions = self.list_active_sessions()
            cleaned_count = 0
            
            for session_id in active_sessions:
                # Check if session is expired
                timestamp = self.redis_client.get(f"{session_id}:timestamp")
                if timestamp:
                    session_time = float(timestamp)
                    if time.time() - session_time > self.session_timeout:
                        self.clear_session(session_id)
                        cleaned_count += 1
            
            return cleaned_count
        except Exception as e:
            self.logger.error(f"Error cleaning up sessions: {e}")
            return 0
    
    def close(self):
        """Close Redis connection."""
        try:
            self.redis_client.close()
            self.logger.info("Redis connection closed")
        except Exception as e:
            self.logger.error(f"Error closing Redis connection: {e}")


class HybridBuffer:
    """
    Hybrid buffer that uses Redis for persistence and local deque for performance.
    Falls back to local buffer if Redis is unavailable.
    """
    
    def __init__(self, buffer_size: int = 100, redis_host: str = 'localhost', 
                 redis_port: int = 6379, redis_db: int = 0, use_redis: bool = True):
        """
        Initialize hybrid buffer.
        
        Args:
            buffer_size: Maximum size for local buffer
            redis_host: Redis server host
            redis_port: Redis server port
            redis_db: Redis database number
            use_redis: Whether to use Redis (falls back to local if False or Redis unavailable)
        """
        self.buffer_size = buffer_size
        self.use_redis = use_redis
        self.redis_buffer = None
        self.local_buffer = None
        self.logger = logging.getLogger(__name__)
        
        # Try to initialize Redis
        if use_redis:
            try:
                self.redis_buffer = RedisKeystrokeBuffer(redis_host, redis_port, redis_db)
                self.logger.info("Using Redis buffer")
            except Exception as e:
                self.logger.warning(f"Redis unavailable, falling back to local buffer: {e}")
                self.use_redis = False
        
        # Initialize local buffer as fallback
        if not self.use_redis:
            from collections import deque
            self.local_buffer = deque(maxlen=buffer_size)
            self.logger.info("Using local buffer")
    
    def add_keystroke(self, keystroke: str) -> bool:
        """Add a keystroke to the buffer."""
        if self.use_redis and self.redis_buffer:
            return self.redis_buffer.add_keystroke(keystroke)
        elif self.local_buffer is not None:
            self.local_buffer.append(keystroke)
            return True
        return False
    
    def get_keystrokes(self) -> List[str]:
        """Get all keystrokes from the buffer."""
        if self.use_redis and self.redis_buffer:
            return self.redis_buffer.get_session_keystrokes()
        elif self.local_buffer is not None:
            return list(self.local_buffer)
        return []
    
    def get_text(self) -> str:
        """Get the complete text from the buffer."""
        keystrokes = self.get_keystrokes()
        return ''.join(keystrokes)
    
    def clear(self) -> bool:
        """Clear the buffer."""
        if self.use_redis and self.redis_buffer:
            return self.redis_buffer.clear_session()
        elif self.local_buffer is not None:
            self.local_buffer.clear()
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get buffer statistics."""
        if self.use_redis and self.redis_buffer:
            return self.redis_buffer.get_session_info()
        elif self.local_buffer is not None:
            return {
                'buffer_type': 'local',
                'keystroke_count': len(self.local_buffer),
                'max_size': self.buffer_size
            }
        return {}
    
    def close(self):
        """Close the buffer."""
        if self.redis_buffer:
            self.redis_buffer.close() 