#!/usr/bin/env python3
"""
Test script for Redis buffer implementation.
"""

import time
from redis_buffer import HybridBuffer, RedisKeystrokeBuffer


def test_hybrid_buffer_fallback():
    """Test hybrid buffer fallback to local when Redis is unavailable."""
    print("=== Testing Hybrid Buffer Fallback ===")
    
    # Test with Redis disabled
    buffer = HybridBuffer(buffer_size=10, use_redis=False)
    
    # Add some keystrokes
    test_keystrokes = ["H", "e", "l", "l", "o", " ", "w", "o", "r", "l", "d"]
    
    for keystroke in test_keystrokes:
        buffer.add_keystroke(keystroke)
    
    # Get results
    keystrokes = buffer.get_keystrokes()
    text = buffer.get_text()
    stats = buffer.get_stats()
    
    print(f"Keystrokes: {keystrokes}")
    print(f"Text: '{text}'")
    print(f"Stats: {stats}")
    
    # Test buffer overflow (should keep only last 10)
    print(f"\nBuffer size limit: {buffer.buffer_size}")
    print(f"Keystrokes count: {len(keystrokes)}")
    print(f"Expected behavior: Keep last {buffer.buffer_size} keystrokes")
    
    buffer.close()
    print("✅ Hybrid buffer fallback test completed")


def test_redis_buffer_connection():
    """Test Redis buffer connection (will fail if Redis is not running)."""
    print("\n=== Testing Redis Buffer Connection ===")
    
    try:
        # Try to connect to Redis
        buffer = HybridBuffer(buffer_size=10, use_redis=True)
        
        if buffer.use_redis:
            print("✅ Successfully connected to Redis")
            
            # Test basic operations
            buffer.add_keystroke("T")
            buffer.add_keystroke("e")
            buffer.add_keystroke("s")
            buffer.add_keystroke("t")
            
            text = buffer.get_text()
            stats = buffer.get_stats()
            
            print(f"Text: '{text}'")
            print(f"Stats: {stats}")
            
            # Clear and verify
            buffer.clear()
            text_after_clear = buffer.get_text()
            print(f"After clear: '{text_after_clear}'")
            
        else:
            print("⚠️  Redis unavailable, using local buffer")
        
        buffer.close()
        
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        print("This is expected if Redis is not running")


def test_buffer_comparison():
    """Compare local vs Redis buffer behavior."""
    print("\n=== Testing Buffer Comparison ===")
    
    # Test local buffer
    local_buffer = HybridBuffer(buffer_size=5, use_redis=False)
    
    # Test Redis buffer (if available)
    try:
        redis_buffer = HybridBuffer(buffer_size=5, use_redis=True)
        redis_available = redis_buffer.use_redis
    except:
        redis_available = False
        redis_buffer = None
    
    # Test data
    test_data = ["A", "B", "C", "D", "E", "F", "G", "H"]
    
    print(f"Test data: {test_data}")
    print(f"Buffer size: 5")
    print(f"Expected: Keep last 5 keystrokes")
    
    # Test local buffer
    for keystroke in test_data:
        local_buffer.add_keystroke(keystroke)
    
    local_result = local_buffer.get_keystrokes()
    print(f"\nLocal buffer result: {local_result}")
    print(f"Local buffer text: '{local_buffer.get_text()}'")
    
    # Test Redis buffer if available
    if redis_available and redis_buffer:
        for keystroke in test_data:
            redis_buffer.add_keystroke(keystroke)
        
        redis_result = redis_buffer.get_keystrokes()
        print(f"Redis buffer result: {redis_result}")
        print(f"Redis buffer text: '{redis_buffer.get_text()}'")
        
        # Compare results
        if local_result == redis_result:
            print("✅ Local and Redis buffers produce same results")
        else:
            print("❌ Local and Redis buffers produce different results")
        
        redis_buffer.close()
    
    local_buffer.close()
    print("✅ Buffer comparison test completed")


def main():
    """Run all buffer tests."""
    print("=== Redis Buffer Tests ===")
    
    test_hybrid_buffer_fallback()
    test_redis_buffer_connection()
    test_buffer_comparison()
    
    print("\n" + "="*50)
    print("✅ All buffer tests completed!")
    print("\nNote: If Redis is not running, the application will automatically")
    print("fall back to using a local buffer. This ensures the application")
    print("works even without Redis installed.")


if __name__ == "__main__":
    main() 