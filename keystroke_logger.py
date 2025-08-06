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
from redis_buffer import HybridBuffer


class KeystrokeLogger:
    """Logs keystrokes in a circular buffer and detects typing pauses."""
    
    def __init__(self, buffer_size: int = 100, pause_threshold: float = 2.0, 
                 log_callback: Optional[Callable[[str], None]] = None,
                 auto_retype: bool = True, spell_checker=None,
                 use_redis: bool = True, redis_host: str = 'localhost',
                 redis_port: int = 6379, redis_db: int = 0, force_retype: bool = False):
        """
        Initialize the keystroke logger.
        
        Args:
            buffer_size: Maximum number of keystrokes to store in buffer
            pause_threshold: Time in seconds to wait before considering it a pause
            log_callback: Optional callback function to handle logged keystrokes
            auto_retype: Whether to automatically delete and retype sentences
            spell_checker: Optional spell checker instance for auto-correction
            use_redis: Whether to use Redis for buffer storage
            redis_host: Redis server host
            redis_port: Redis server port
            redis_db: Redis database number
            force_retype: Whether to force retype even for correctly spelled text (for testing)
        """
        self.buffer_size = buffer_size
        self.pause_threshold = pause_threshold
        self.log_callback = log_callback
        self.auto_retype = auto_retype
        self.spell_checker = spell_checker
        self.force_retype = force_retype
        
        # Use hybrid buffer (Redis + local fallback)
        self.buffer = HybridBuffer(
            buffer_size=buffer_size,
            redis_host=redis_host,
            redis_port=redis_port,
            redis_db=redis_db,
            use_redis=use_redis
        )
        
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
        spell_check_status = "enabled" if self.spell_checker else "disabled"
        buffer_type = "Redis" if self.buffer.use_redis else "Local"
        self.logger.info(f"Starting keystroke logger (buffer_type={buffer_type}, buffer_size={self.buffer_size}, pause_threshold={self.pause_threshold}s, auto_retype={self.auto_retype}, spell_check={spell_check_status})")
        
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
        
        # Close buffer
        self.buffer.close()
        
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
            self.buffer.add_keystroke(keystroke)
            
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
        keystrokes = self.buffer.get_text()
        
        if not keystrokes:
            return ""
        
        timestamp = datetime.now().isoformat()
        
        # Extract clean text for better logging
        clean_text = ""
        if self.spell_checker:
            clean_text = self.spell_checker.extract_words_from_keystrokes(keystrokes)
        
        # Create detailed log message
        log_message = f"[{timestamp}] TYPED TEXT: '{clean_text}'"
        if clean_text != keystrokes:
            log_message += f" (raw: {keystrokes})"
        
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
        """Delete and retype the keystrokes with optional spell checking."""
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
            
            # Apply spell checking if available
            corrected_keystrokes = keystrokes
            corrections_made = []
            
            if self.spell_checker:
                # Extract clean text for debugging
                clean_text = self.spell_checker.extract_words_from_keystrokes(keystrokes)
                self.logger.info(f"Extracted clean text: '{clean_text}'")
                
                # Check for misspelled words directly
                misspelled_words = self.spell_checker.find_misspelled_words(clean_text)
                self.logger.info(f"Found misspelled words: {misspelled_words}")
                
                if misspelled_words:
                    # Get corrections for each misspelled word
                    corrections_made = []
                    for word in misspelled_words:
                        correction = self.spell_checker.get_correction(word)
                        if correction != word:
                            corrections_made.append((word, correction))
                            self.logger.info(f"Correction: '{word}' → '{correction}'")
                    
                    if corrections_made:
                        # Extract clean text for better logging
                        original_text = clean_text
                        corrected_text = self.spell_checker.correct_text(clean_text)
                        
                        self.logger.info("=" * 60)
                        self.logger.info("SPELL CHECK CORRECTIONS:")
                        self.logger.info(f"ORIGINAL TEXT: '{original_text}'")
                        self.logger.info(f"CORRECTED TEXT: '{corrected_text}'")
                        self.logger.info("CORRECTIONS MADE:")
                        for original, corrected in corrections_made:
                            self.logger.info(f"  '{original}' → '{corrected}'")
                        self.logger.info("=" * 60)
                    else:
                        if self.force_retype:
                            self.logger.info("Force retype enabled - retyping even without corrections")
                            corrections_made = [("FORCED", "FORCED")]  # Dummy correction to trigger retype
                        else:
                            self.logger.info("No valid corrections found - skipping retype")
                            self.is_retyping = False
                            return
                else:
                    if self.force_retype:
                        self.logger.info("Force retype enabled - retyping even without misspellings")
                        corrections_made = [("FORCED", "FORCED")]  # Dummy correction to trigger retype
                    else:
                        self.logger.info("No misspelled words found - skipping retype")
                        self.is_retyping = False
                        return
            
            # If no spell checker is available, skip retyping
            if not self.spell_checker:
                self.logger.info("No spell checker available - skipping retype")
                self.is_retyping = False
                return
            
            # Only proceed if there are corrections to make
            if not corrections_made:
                self.logger.info("No corrections needed - skipping retype")
                self.is_retyping = False
                return
            
            # Get targeted correction information
            clean_text, corrections_with_positions, deletion_start_pos = self.spell_checker.get_targeted_correction_info(keystrokes)
            
            if not corrections_with_positions:
                self.logger.info("No corrections found in targeted analysis - skipping retype")
                self.is_retyping = False
                return
            
            # Calculate how many characters to delete (from deletion start to end of text)
            characters_to_delete = len(clean_text) - deletion_start_pos
            
            # Small delay to ensure the pause is complete
            time.sleep(0.1)
            
            # Log targeted correction information
            self.logger.info("TARGETED CORRECTION DETAILS:")
            self.logger.info(f"  Deleting {characters_to_delete} characters from position {deletion_start_pos}")
            self.logger.info(f"  Text to delete: '{clean_text[deletion_start_pos:]}'")
            self.logger.info("  Corrections to apply:")
            for original_word, corrected_word, start_pos, end_pos in corrections_with_positions:
                self.logger.info(f"    '{original_word}' → '{corrected_word}' (pos {start_pos}-{end_pos})")
            
            # Delete only the necessary characters
            for i in range(characters_to_delete):
                self.keyboard_controller.press(Key.backspace)
                self.keyboard_controller.release(Key.backspace)
                time.sleep(0.01)  # Small delay between backspaces
            
            # Small delay before retyping
            time.sleep(0.1)
            
            # Build the corrected text to retype (from deletion start position to end)
            text_to_retype = clean_text[deletion_start_pos:]
            
            # Apply corrections to the text we're retyping
            # Sort corrections by position in reverse order to avoid shifting issues
            corrections_to_apply = []
            for original_word, corrected_word, start_pos, end_pos in corrections_with_positions:
                # Adjust positions relative to the text we're retyping
                relative_start = start_pos - deletion_start_pos
                relative_end = end_pos - deletion_start_pos
                
                if relative_start >= 0 and relative_end <= len(text_to_retype):
                    corrections_to_apply.append((original_word, corrected_word, relative_start, relative_end))
            
            # Apply corrections in reverse order to avoid position shifting
            corrected_text_to_retype = text_to_retype
            corrections_to_apply.sort(key=lambda x: x[2], reverse=True)  # Sort by start position in reverse order
            
            self.logger.info(f"  Original text to retype: '{text_to_retype}'")
            self.logger.info(f"  Applying {len(corrections_to_apply)} corrections in reverse order:")
            
            for original_word, corrected_word, relative_start, relative_end in corrections_to_apply:
                self.logger.info(f"    Replacing '{original_word}' → '{corrected_word}' at pos {relative_start}-{relative_end}")
                # Replace the word in the text to retype
                corrected_text_to_retype = (
                    corrected_text_to_retype[:relative_start] + 
                    corrected_word + 
                    corrected_text_to_retype[relative_end:]
                )
            
            self.logger.info(f"  Final corrected text: '{corrected_text_to_retype}'")
            
            # Convert the corrected text back to keystrokes for retyping
            retype_keystrokes = self._text_to_keystrokes(corrected_text_to_retype)
            key_actions = self._parse_keystrokes(retype_keystrokes)
            
            # Retype the corrected text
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
            
            self.logger.info("AUTO-RETYPE COMPLETED:")
            self.logger.info(f"  Deleted {characters_to_delete} characters")
            self.logger.info(f"  Retyped {len(key_actions)} keystroke actions")
            self.logger.info(f"  Final result: '{corrected_text_to_retype}'")
            self.logger.info("-" * 60)
            
        except Exception as e:
            self.logger.error(f"Error during retype: {e}")
            self.is_retyping = False
    
    def _text_to_keystrokes(self, text: str) -> str:
        """
        Convert text back to keystroke format for retyping.
        
        Args:
            text: Text to convert to keystrokes
            
        Returns:
            Keystroke string representation
        """
        keystrokes = ""
        
        for char in text:
            if char == ' ':
                keystrokes += "[SPACE]"
            elif char == "'":
                keystrokes += "[APOSTROPHE]"
            elif char.isupper():
                keystrokes += f"[SHIFT]{char.lower()}"
            else:
                keystrokes += char
        
        return keystrokes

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
                elif key_name == 'apostrophe':
                    actions.append({'type': 'char', 'value': "'"})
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
    
    def _simulate_typing_result(self, keystrokes: str) -> str:
        """
        Simulate the typing process to determine what text would actually appear on screen.
        
        Args:
            keystrokes: Raw keystroke string
            
        Returns:
            The text that would actually appear on screen
        """
        # Parse keystrokes into actions
        actions = self._parse_keystrokes(keystrokes)
        
        # Simulate the typing process
        result = ""
        for action in actions:
            if action['type'] == 'char':
                result += action['value']
            elif action['type'] == 'key':
                if action['value'] == Key.space:
                    result += " "
                elif action['value'] == Key.backspace:
                    # Remove the last character
                    if result:
                        result = result[:-1]
                # Ignore other special keys for now
        
        return result
    
    def _calculate_deletion_length(self, keystrokes: str) -> int:
        """
        Calculate how many characters should be deleted based on the actual typing result.
        
        Args:
            keystrokes: Raw keystroke string
            
        Returns:
            Number of characters to delete
        """
        # Simulate what the typing would produce
        final_text = self._simulate_typing_result(keystrokes)
        return len(final_text)
    
    def get_current_buffer(self) -> str:
        """Get the current buffer contents as a string."""
        with self.lock:
            return self.buffer.get_text()
    
    def get_buffer_stats(self) -> dict:
        """Get statistics about the current buffer."""
        with self.lock:
            buffer_stats = self.buffer.get_stats()
            return {
                'buffer_size': buffer_stats.get('keystroke_count', 0),
                'max_buffer_size': self.buffer_size,
                'is_logging': self.is_logging,
                'last_keystroke_time': self.last_keystroke_time,
                'auto_retype': self.auto_retype,
                'is_retyping': self.is_retyping,
                'spell_checker_enabled': self.spell_checker is not None,
                'buffer_type': buffer_stats.get('buffer_type', 'unknown')
            } 