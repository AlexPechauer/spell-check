#!/usr/bin/env python3
"""
Main entry point for the keystroke logger application.
"""

import os
import signal
import sys
import time
from dotenv import load_dotenv
from keystroke_logger import KeystrokeLogger
from text_spellchecker import TextSpellChecker
import logging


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
    # Extract clean text for display
    try:
        from text_spellchecker import TextSpellChecker
        spell_checker = TextSpellChecker()
        clean_text = spell_checker.extract_words_from_keystrokes(keystrokes)
        print(f"📝 TYPED: '{clean_text}'")
    except:
        print(f"📝 TYPED: '{keystrokes}'")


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
    debug_mode = os.getenv('DEBUG_MODE', 'False').lower() == 'true'
    force_retype = os.getenv('FORCE_RETYPE', 'False').lower() == 'true'
    
    # Redis configuration
    use_redis = os.getenv('USE_REDIS', 'True').lower() == 'true'
    redis_host = os.getenv('REDIS_HOST', 'localhost')
    redis_port = int(os.getenv('REDIS_PORT', '6379'))
    redis_db = int(os.getenv('REDIS_DB', '0'))
    
    # Configure logging level
    log_level = logging.DEBUG if debug_mode else logging.INFO
    
    # Set up logging with the configured level
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('keystrokes.log'),
            logging.StreamHandler()
        ]
    )
    
    # Print configuration
    print("=" * 60)
    print("🔤 SPELL-CHECK KEYSTROKE LOGGER")
    print("=" * 60)
    print("CONFIGURATION:")
    print(f"  Buffer size: {buffer_size} keystrokes")
    print(f"  Pause threshold: {pause_threshold} seconds")
    print(f"  Auto-retype: {'✅ ENABLED' if auto_retype else '❌ DISABLED'}")
    print(f"  Spell check: {'✅ ENABLED' if enable_spell_check else '❌ DISABLED'}")
    if enable_spell_check:
        print(f"  Spell check language: {spell_check_language}")
    print(f"  Redis buffer: {'✅ ENABLED' if use_redis else '❌ DISABLED'}")
    if use_redis:
        print(f"  Redis connection: {redis_host}:{redis_port}")
    print(f"  Debug mode: {'✅ ENABLED' if debug_mode else '❌ DISABLED'}")
    print(f"  Force retype: {'✅ ENABLED' if force_retype else '❌ DISABLED'}")
    print("=" * 60)
    print("📝 Start typing to see spell check in action!")
    print("   Press Ctrl+C to stop")
    print("=" * 60)
    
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
    try:
        logger = KeystrokeLogger(
            buffer_size=buffer_size,
            pause_threshold=pause_threshold,
            log_callback=custom_log_callback,
            auto_retype=auto_retype,
            spell_checker=spell_checker,
            use_redis=use_redis,
            redis_host=redis_host,
            redis_port=redis_port,
            redis_db=redis_db,
            force_retype=force_retype
        )
        
        # Setup signal handlers
        signal_handler = SignalHandler()
        signal_handler.logger = logger
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        print("✅ Keystroke logger initialized successfully")
        
        # Start logging
        logger.start()
        
        # Keep the program running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Stopping keystroke logger...")
            logger.stop()
            print("✅ Keystroke logger stopped")
            
    except Exception as e:
        print(f"❌ Failed to initialize keystroke logger: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    main() 