#!/usr/bin/env python3
"""
Keystroke logger with circular buffer and pause detection.
"""

import time
import threading
from collections import deque
from datetime import datetime
from typing import Optional, Callable
import logging
from pynput import keyboard
from pynput.keyboard import Key, Controller


class KeystrokeLogger:
    """Logs keystrokes in a circular buffer and detects typing pauses."""
    
    def __init__(self, buffer_size: int = 100, pause_threshold: float = 2.0, 
                 log_callback: Optional[Callable[[str], None]] = None,
                 auto_retype: bool = True):
        """
        Initialize the keystroke logger.
        
        Args:
            buffer_size: Maximum number of keystrokes to store in buffer
            pause_threshold: Time in seconds to wait before considering it a pause
            log_callback: Optional callback function to handle logged keystrokes
            auto_retype: Whether to automatically delete and retype sentences
        """
        self.buffer_size = buffer_size
        self.pause_threshold = pause_threshold
        self.log_callback = log_callback
        self.auto_retype = auto_retype
        
        # Circular buffer for keystrokes
        self.buffer = deque(maxlen=buffer_size)
        
        # Timing and state
        self.last_keystroke_time = None
        self.is_logging = False
        self.pause_timer: Optional[threading.Timer] = None
        
        # Threading lock for thread safety
        self.lock = threading.Lock()
        
        # Keyboard controller for simulation
        self.keyboard_controller = Controller()
        
        # Flag to prevent infinite loops during retype
        self.is_retyping = False
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('keystrokes.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Keyboard listener
        self.listener: Optional[keyboard.Listener] = None
    
    def start(self):
        """Start listening for keystrokes."""
        if self.is_logging:
            self.logger.warning("Keystroke logger is already running")
            return
        
        self.is_logging = True
        self.logger.info(f"Starting keystroke logger (buffer_size={self.buffer_size}, pause_threshold={self.pause_threshold}s, auto_retype={self.auto_retype})")
        
        # Start keyboard listener
        self.listener = keyboard.Listener(on_press=self._on_key_press)
        self.listener.start()
    
    def stop(self):
        """Stop listening for keystrokes and log any remaining buffer content."""
        if not self.is_logging:
            return
        
        self.is_logging = False
        
        # Cancel any pending pause timer
        if self.pause_timer:
            self.pause_timer.cancel()
        
        # Log any remaining keystrokes in buffer
        self._log_buffer()
        
        # Stop keyboard listener
        if self.listener:
            self.listener.stop()
            self.listener = None
        
        self.logger.info("Keystroke logger stopped")
    
    def _on_key_press(self, key):
        """Handle key press events."""
        if not self.is_logging or self.is_retyping:
            return
        
        current_time = time.time()
        
        with self.lock:
            # Cancel any existing pause timer
            if self.pause_timer:
                self.pause_timer.cancel()
            
            # Add keystroke to buffer
            keystroke = self._format_key(key)
            self.buffer.append(keystroke)
            
            # Update last keystroke time
            self.last_keystroke_time = current_time
            
            # Start new pause timer
            self.pause_timer = threading.Timer(self.pause_threshold, self._on_pause)
            self.pause_timer.start()
    
    def _format_key(self, key) -> str:
        """Format a key event into a string representation."""
        try:
            if hasattr(key, 'char') and key.char:
                return key.char
            elif hasattr(key, 'name'):
                return f"[{key.name.upper()}]"
            else:
                return f"[{str(key)}]"
        except AttributeError:
            return f"[{str(key)}]"
    
    def _on_pause(self):
        """Called when a typing pause is detected."""
        with self.lock:
            keystrokes = self._log_buffer()
            self.buffer.clear()
            
            # Auto-retype if enabled and we have keystrokes
            if self.auto_retype and keystrokes:
                self._retype_keystrokes(keystrokes)
    
    def _log_buffer(self) -> str:
        """Log the current buffer contents and return the keystrokes string."""
        if not self.buffer:
            return ""
        
        # Convert buffer to string
        keystrokes = ''.join(self.buffer)
        timestamp = datetime.now().isoformat()
        
        # Create log message
        log_message = f"[{timestamp}] Keystrokes: {keystrokes}"
        
        # Log to file
        self.logger.info(log_message)
        
        # Call custom callback if provided
        if self.log_callback:
            try:
                self.log_callback(keystrokes)
            except Exception as e:
                self.logger.error(f"Error in log callback: {e}")
        
        return keystrokes
    
    def _retype_keystrokes(self, keystrokes: str):
        """Delete and retype the keystrokes."""
        try:
            # Start retyping in a separate thread to avoid blocking
            threading.Thread(target=self._retype_thread, args=(keystrokes,), daemon=True).start()
        except Exception as e:
            self.logger.error(f"Error starting retype thread: {e}")
    
    def _retype_thread(self, keystrokes: str):
        """Thread function to handle the retyping process."""
        try:
            self.logger.info(f"Starting auto-retype: {keystrokes}")
            
            # Set retyping flag to prevent logging during retype
            self.is_retyping = True
            
            # Small delay to ensure the pause is complete
            time.sleep(0.1)
            
            # Parse keystrokes and convert to actual key actions
            key_actions = self._parse_keystrokes(keystrokes)
            
            # Calculate actual text length (excluding modifiers)
            actual_text_length = self._calculate_text_length(key_actions)
            
            # Delete the actual text (not the number of keystroke actions)
            for _ in range(actual_text_length):
                self.keyboard_controller.press(Key.backspace)
                self.keyboard_controller.release(Key.backspace)
                time.sleep(0.01)  # Small delay between backspaces
            
            # Small delay before retyping
            time.sleep(0.1)
            
            # Retype the keystrokes
            for action in key_actions:
                if action['type'] == 'char':
                    self.keyboard_controller.type(action['value'])
                elif action['type'] == 'key':
                    self.keyboard_controller.press(action['value'])
                    self.keyboard_controller.release(action['value'])
                elif action['type'] == 'modifier':
                    # Handle modifiers like shift
                    continue
                
                time.sleep(0.01)  # Small delay between keystrokes
            
            # Reset retyping flag
            self.is_retyping = False
            
            self.logger.info(f"Auto-retype completed (deleted {actual_text_length} characters, retyped {len(key_actions)} actions)")
            
        except Exception as e:
            self.logger.error(f"Error during auto-retype: {e}")
            # Make sure to reset the flag even if there's an error
            self.is_retyping = False
    
    def _parse_keystrokes(self, keystrokes: str) -> list:
        """Parse keystrokes string and convert to list of key actions."""
        actions = []
        i = 0
        
        while i < len(keystrokes):
            if keystrokes[i] == '[':
                # Find the closing bracket
                end = keystrokes.find(']', i)
                if end == -1:
                    # No closing bracket, treat as regular character
                    actions.append({'type': 'char', 'value': keystrokes[i]})
                    i += 1
                    continue
                
                # Extract the key name
                key_name = keystrokes[i+1:end].lower()
                
                # Handle special keys
                if key_name == 'space':
                    actions.append({'type': 'key', 'value': Key.space})
                elif key_name == 'shift':
                    actions.append({'type': 'modifier', 'value': 'shift'})
                elif key_name == 'backspace':
                    actions.append({'type': 'key', 'value': Key.backspace})
                elif key_name == 'enter':
                    actions.append({'type': 'key', 'value': Key.enter})
                elif key_name == 'tab':
                    actions.append({'type': 'key', 'value': Key.tab})
                elif key_name == 'cmd':
                    actions.append({'type': 'modifier', 'value': 'cmd'})
                elif key_name == 'ctrl':
                    actions.append({'type': 'modifier', 'value': 'ctrl'})
                elif key_name == 'alt':
                    actions.append({'type': 'modifier', 'value': 'alt'})
                else:
                    # Try to handle other special keys
                    try:
                        key = getattr(Key, key_name)
                        actions.append({'type': 'key', 'value': key})
                    except AttributeError:
                        # If we can't find the key, skip it
                        pass
                
                i = end + 1
            else:
                # Regular character
                actions.append({'type': 'char', 'value': keystrokes[i]})
                i += 1
        
        return actions
    
    def _calculate_text_length(self, key_actions: list) -> int:
        """Calculate the actual text length from key actions (excluding modifiers)."""
        text_length = 0
        
        for action in key_actions:
            if action['type'] == 'char':
                text_length += 1
            elif action['type'] == 'key' and action['value'] == Key.space:
                text_length += 1
            # Modifiers (shift, ctrl, etc.) don't add to text length
        
        return text_length
    
    def get_current_buffer(self) -> str:
        """Get the current buffer contents as a string."""
        with self.lock:
            return ''.join(self.buffer)
    
    def get_buffer_stats(self) -> dict:
        """Get statistics about the current buffer."""
        with self.lock:
            return {
                'buffer_size': len(self.buffer),
                'max_buffer_size': self.buffer_size,
                'is_logging': self.is_logging,
                'last_keystroke_time': self.last_keystroke_time,
                'auto_retype': self.auto_retype,
                'is_retyping': self.is_retyping
            } 