#!/usr/bin/env python3
"""
Test script for the keystroke logger.
"""

import time
import threading
from keystroke_logger import KeystrokeLogger


def test_logger():
    """Test the keystroke logger functionality."""
    print("Testing Keystroke Logger...")
    
    # Create logger with short pause threshold for testing
    logger = KeystrokeLogger(buffer_size=10, pause_threshold=1.0)
    
    # Custom callback for testing
    logged_keystrokes = []
    
    def test_callback(keystrokes):
        logged_keystrokes.append(keystrokes)
        print(f"Test callback: {keystrokes}")
    
    logger.log_callback = test_callback
    
    # Start the logger
    logger.start()
    
    # Simulate keystrokes by directly calling the handler
    test_keys = ['H', 'e', 'l', 'l', 'o', ' ', 'W', 'o', 'r', 'l', 'd']
    
    print("Simulating keystrokes...")
    for key in test_keys:
        # Create a mock key object
        class MockKey:
            def __init__(self, char):
                self.char = char
        
        mock_key = MockKey(key)
        logger._on_key_press(mock_key)
        time.sleep(0.1)  # Small delay between keystrokes
    
    print(f"Current buffer: {logger.get_current_buffer()}")
    print(f"Buffer stats: {logger.get_buffer_stats()}")
    
    # Wait for pause detection
    print("Waiting for pause detection...")
    time.sleep(2.0)
    
    # Stop the logger
    logger.stop()
    
    print(f"Logged keystrokes: {logged_keystrokes}")
    print("Test completed!")


if __name__ == "__main__":
    test_logger() 