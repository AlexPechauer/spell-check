#!/usr/bin/env python3
"""
Main entry point for the keystroke logger application.
"""

import os
import signal
import sys
from dotenv import load_dotenv
from keystroke_logger import KeystrokeLogger
from text_spellchecker import TextSpellChecker


class SignalHandler:
    """Handle system signals for graceful shutdown."""
    
    def __init__(self):
        self.logger = None
    
    def __call__(self, signum, frame):
        if self.logger:
            print("\nReceived interrupt signal, stopping logger...")
            self.logger.stop()
        sys.exit(0)


def custom_log_callback(keystrokes: str):
    """Custom callback function for logged keystrokes."""
    print(f"Logged keystrokes: {keystrokes}")


def main():
    """Main application entry point."""
    # Load environment variables
    load_dotenv()
    
    # Configuration from environment variables
    buffer_size = int(os.getenv('BUFFER_SIZE', '100'))
    pause_threshold = float(os.getenv('PAUSE_THRESHOLD', '2.0'))
    auto_retype = os.getenv('AUTO_RETYPE', 'True').lower() == 'true'
    enable_spell_check = os.getenv('ENABLE_SPELL_CHECK', 'True').lower() == 'true'
    spell_check_language = os.getenv('SPELL_CHECK_LANGUAGE', 'en')
    
    # Redis configuration
    use_redis = os.getenv('USE_REDIS', 'True').lower() == 'true'
    redis_host = os.getenv('REDIS_HOST', 'localhost')
    redis_port = int(os.getenv('REDIS_PORT', '6379'))
    redis_db = int(os.getenv('REDIS_DB', '0'))
    
    # Print configuration
    print("=== Keystroke Logger ===")
    print(f"Buffer size: {buffer_size}")
    print(f"Pause threshold: {pause_threshold} seconds")
    print(f"Auto-retype: {auto_retype}")
    print(f"Spell check: {enable_spell_check}")
    if enable_spell_check:
        print(f"Spell check language: {spell_check_language}")
    print(f"Use Redis: {use_redis}")
    if use_redis:
        print(f"Redis host: {redis_host}:{redis_port}")
        print(f"Redis database: {redis_db}")
    print("Press Ctrl+C to stop")
    print("=" * 25)
    
    # Initialize spell checker if enabled
    spell_checker = None
    if enable_spell_check:
        try:
            spell_checker = TextSpellChecker(language=spell_check_language)
            print("✅ Spell checker initialized successfully")
        except Exception as e:
            print(f"❌ Failed to initialize spell checker: {e}")
            print("Continuing without spell checking...")
    
    # Initialize keystroke logger
    logger = KeystrokeLogger(
        buffer_size=buffer_size,
        pause_threshold=pause_threshold,
        log_callback=custom_log_callback,
        auto_retype=auto_retype,
        spell_checker=spell_checker,
        use_redis=use_redis,
        redis_host=redis_host,
        redis_port=redis_port,
        redis_db=redis_db
    )
    
    # Setup signal handlers
    signal_handler = SignalHandler()
    signal_handler.logger = logger
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start the logger
        logger.start()
        
        # Keep the main thread alive
        while True:
            import time
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nStopping keystroke logger...")
    finally:
        logger.stop()
        print("Keystroke logger stopped.")


if __name__ == "__main__":
    main() 