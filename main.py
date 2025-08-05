#!/usr/bin/env python3
"""
Main entry point for the keystroke logging application.
"""

import os
import signal
import sys
from dotenv import load_dotenv
from keystroke_logger import KeystrokeLogger


def signal_handler(signum, frame):
    """Handle interrupt signals to gracefully stop the logger."""
    print("\nReceived interrupt signal. Stopping keystroke logger...")
    if hasattr(signal_handler, 'logger'):
        signal_handler.logger.stop()
    sys.exit(0)


def custom_log_callback(keystrokes: str):
    """Custom callback function for logged keystrokes."""
    print(f"Logged keystrokes: {keystrokes}")


def main():
    """Main function that runs the keystroke logging application."""
    # Load environment variables from .env file
    load_dotenv()
    
    # Configuration
    buffer_size = int(os.getenv('BUFFER_SIZE', '100'))
    pause_threshold = float(os.getenv('PAUSE_THRESHOLD', '2.0'))
    auto_retype = os.getenv('AUTO_RETYPE', 'True').lower() == 'true'
    
    print("=== Keystroke Logger ===")
    print(f"Buffer size: {buffer_size}")
    print(f"Pause threshold: {pause_threshold} seconds")
    print(f"Auto-retype: {auto_retype}")
    print("Press Ctrl+C to stop")
    print("=" * 25)
    
    # Create keystroke logger
    logger = KeystrokeLogger(
        buffer_size=buffer_size,
        pause_threshold=pause_threshold,
        log_callback=custom_log_callback,
        auto_retype=auto_retype
    )
    
    # Store logger reference for signal handler
    signal_handler.logger = logger
    
    # Set up signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start logging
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