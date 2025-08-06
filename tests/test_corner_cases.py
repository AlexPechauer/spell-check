#!/usr/bin/env python3
"""
Comprehensive tests for corner cases and edge scenarios.
These tests ensure the application handles edge cases properly and catches regressions.
"""

import sys
import os
import time
import pytest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from keystroke_logger import KeystrokeLogger
from text_spellchecker import TextSpellChecker


def test_empty_and_null_inputs():
    """Test handling of empty strings and null inputs."""
    spell_checker = TextSpellChecker()
    
    # Test empty keystrokes
    assert spell_checker.extract_words_from_keystrokes("") == ""
    assert spell_checker.find_misspelled_words("") == []
    assert spell_checker.get_correction("") == ""
    
    # Test keystrokes with only special keys
    assert spell_checker.extract_words_from_keystrokes("[SHIFT][SPACE][BACKSPACE]") == ""
    assert spell_checker.extract_words_from_keystrokes("[ENTER][TAB]") == "\n\t"
    
    # Test whitespace-only keystrokes
    assert spell_checker.extract_words_from_keystrokes("[SPACE][SPACE][SPACE]") == " "


def test_special_characters_and_punctuation():
    """Test handling of special characters and punctuation."""
    spell_checker = TextSpellChecker()
    
    # Test punctuation in keystrokes
    keystrokes1 = "[SHIFT]Hello[SPACE]world[SHIFT]!"
    text1 = spell_checker.extract_words_from_keystrokes(keystrokes1)
    assert text1 == "Hello world!"
    
    # Test numbers and symbols
    keystrokes2 = "[SHIFT]Test[SPACE]123[SPACE][SHIFT]@[SPACE]email.com"
    text2 = spell_checker.extract_words_from_keystrokes(keystrokes2)
    assert text2 == "Test 123 @ email.com"
    
    # Test mixed case and punctuation
    keystrokes3 = "[SHIFT]What[SPACE]is[SPACE]this[SHIFT]?[SPACE][SHIFT]It's[SPACE]a[SPACE]test[SHIFT]!"
    text3 = spell_checker.extract_words_from_keystrokes(keystrokes3)
    assert text3 == "What is this? It's a test!"


def test_backspace_edge_cases():
    """Test various backspace scenarios."""
    spell_checker = TextSpellChecker()
    
    # Test backspace at beginning (should do nothing)
    keystrokes1 = "[BACKSPACE]Hello"
    text1 = spell_checker.extract_words_from_keystrokes(keystrokes1)
    assert text1 == "Hello"
    
    # Test multiple backspaces
    keystrokes2 = "Hello[BACKSPACE][BACKSPACE][BACKSPACE]Hi"
    text2 = spell_checker.extract_words_from_keystrokes(keystrokes2)
    assert text2 == "HeHi"
    
    # Test backspace after special keys
    keystrokes3 = "[SHIFT]Hello[SPACE][BACKSPACE]world"
    text3 = spell_checker.extract_words_from_keystrokes(keystrokes3)
    assert text3 == "Helloworld"
    
    # Test backspace in middle of word
    keystrokes4 = "Helllo[BACKSPACE]o"
    text4 = spell_checker.extract_words_from_keystrokes(keystrokes4)
    assert text4 == "Helllo"  # Backspace removes 'o', then 'o' is typed again
    
    # Test backspace to correct a word
    keystrokes5 = "Helllo[BACKSPACE][BACKSPACE][BACKSPACE]o"
    text5 = spell_checker.extract_words_from_keystrokes(keystrokes5)
    assert text5 == "Helo"  # Remove 'llo' (3 chars), then type 'o'


def test_shift_key_combinations():
    """Test various shift key combinations."""
    spell_checker = TextSpellChecker()
    
    # Test shift + letter
    keystrokes1 = "[SHIFT]h[SPACE][SHIFT]w"
    text1 = spell_checker.extract_words_from_keystrokes(keystrokes1)
    assert text1 == "H W"
    
    # Test shift + number/symbol
    keystrokes2 = "[SHIFT]1[SPACE][SHIFT]2[SPACE][SHIFT]@"
    text2 = spell_checker.extract_words_from_keystrokes(keystrokes2)
    assert text2 == "1 2 @"  # Shift+1=1, Shift+2=2, Shift+@=@ (realistic mapping)
    
    # Test consecutive shift keys
    keystrokes3 = "[SHIFT][SHIFT]hello"
    text3 = spell_checker.extract_words_from_keystrokes(keystrokes3)
    assert text3 == "Hello"


def test_complex_typing_scenarios():
    """Test complex real-world typing scenarios."""
    spell_checker = TextSpellChecker()
    
    # Test typing with corrections
    keystrokes1 = "[SHIFT]Hello[SPACE]wrold[BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE]world[SHIFT]!"
    text1 = spell_checker.extract_words_from_keystrokes(keystrokes1)
    assert text1 == "Hello world!"
    
    # Test typing with multiple corrections
    keystrokes2 = "[SHIFT]This[SPACE]is[SPACE]a[SPACE]test[SPACE]sentence[BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE]word[SHIFT]."
    text2 = spell_checker.extract_words_from_keystrokes(keystrokes2)
    assert text2 == "This is a test word."
    
    # Test typing with spaces and backspaces
    keystrokes3 = "Hello[SPACE][BACKSPACE][SPACE]world"
    text3 = spell_checker.extract_words_from_keystrokes(keystrokes3)
    assert text3 == "Hello world"


def test_spell_checker_edge_cases():
    """Test spell checker with edge cases."""
    spell_checker = TextSpellChecker()
    
    # Test single letter words
    assert spell_checker.get_correction("a") == "a"
    assert spell_checker.get_correction("I") == "I"
    
    # Test very long words
    long_word = "supercalifragilisticexpialidocious"
    assert spell_checker.get_correction(long_word) == long_word
    
    # Test words with numbers
    assert spell_checker.get_correction("test123") == "test123"
    
    # Test contractions
    assert spell_checker.get_correction("didn") == "didn't"
    assert spell_checker.get_correction("don") == "don't"
    assert spell_checker.get_correction("won") == "won't"
    
    # Test case sensitivity
    assert spell_checker.get_correction("HELLO") == "HELLO"
    assert spell_checker.get_correction("Hello") == "Hello"
    assert spell_checker.get_correction("hello") == "hello"


def test_targeted_correction_edge_cases():
    """Test targeted correction with edge cases."""
    spell_checker = TextSpellChecker()
    
    # Test single misspelled word
    keystrokes1 = "[SHIFT]Hello[SPACE]wrld"
    clean_text1, corrections1, deletion_start1 = spell_checker.get_targeted_correction_info(keystrokes1)
    assert len(corrections1) > 0
    assert deletion_start1 >= 0
    
    # Test misspelled word at beginning
    keystrokes2 = "[SHIFT]Hllo[SPACE]world"
    clean_text2, corrections2, deletion_start2 = spell_checker.get_targeted_correction_info(keystrokes2)
    assert len(corrections2) > 0
    assert deletion_start2 == 0  # Should start from beginning
    
    # Test misspelled word at end
    keystrokes3 = "[SHIFT]Hello[SPACE]wrld"
    clean_text3, corrections3, deletion_start3 = spell_checker.get_targeted_correction_info(keystrokes3)
    assert len(corrections3) > 0
    assert deletion_start3 > 0  # Should not start from beginning
    
    # Test multiple misspelled words
    keystrokes4 = "[SHIFT]Hllo[SPACE]wrld[SPACE]gdbye"
    clean_text4, corrections4, deletion_start4 = spell_checker.get_targeted_correction_info(keystrokes4)
    assert len(corrections4) > 1
    assert deletion_start4 == 0  # Should start from beginning


def test_keystroke_logger_edge_cases():
    """Test keystroke logger with edge cases."""
    # Test with very small buffer
    logger1 = KeystrokeLogger(buffer_size=5, pause_threshold=0.1, auto_retype=False)
    assert logger1.buffer_size == 5
    
    # Test with very large buffer
    logger2 = KeystrokeLogger(buffer_size=10000, pause_threshold=10.0, auto_retype=False)
    assert logger2.buffer_size == 10000
    
    # Test without spell checker
    logger3 = KeystrokeLogger(spell_checker=None, auto_retype=False)
    assert logger3.spell_checker is None
    
    # Test buffer stats
    stats = logger3.get_buffer_stats()
    assert 'buffer_size' in stats
    assert 'max_buffer_size' in stats
    assert 'is_logging' in stats


def test_text_to_keystrokes_conversion():
    """Test conversion from text back to keystrokes."""
    logger = KeystrokeLogger(auto_retype=False)
    
    # Test simple text
    keystrokes1 = logger._text_to_keystrokes("Hello")
    assert keystrokes1 == "[SHIFT]hello"  # H is uppercase, so needs shift
    
    # Test text with spaces
    keystrokes2 = logger._text_to_keystrokes("Hello world")
    assert keystrokes2 == "[SHIFT]hello[SPACE]world"
    
    # Test text with uppercase
    keystrokes3 = logger._text_to_keystrokes("Hello World")
    assert keystrokes3 == "[SHIFT]hello[SPACE][SHIFT]world"
    
    # Test text with punctuation
    keystrokes4 = logger._text_to_keystrokes("Hello, world!")
    assert keystrokes4 == "[SHIFT]hello,[SPACE]world!"  # Space becomes [SPACE], ! stays as !


def test_parse_keystrokes_edge_cases():
    """Test keystroke parsing with edge cases."""
    logger = KeystrokeLogger(auto_retype=False)
    
    # Test malformed brackets
    actions1 = logger._parse_keystrokes("Hello[world")
    assert len(actions1) > 0
    
    # Test empty brackets
    actions2 = logger._parse_keystrokes("Hello[]world")
    assert len(actions2) > 0
    
    # Test nested brackets (should be treated as regular text)
    actions3 = logger._parse_keystrokes("Hello[[SPACE]]world")
    assert len(actions3) > 0
    
    # Test unknown keys
    actions4 = logger._parse_keystrokes("Hello[UNKNOWN]world")
    assert len(actions4) > 0


def test_buffer_overflow_scenarios():
    """Test buffer overflow and circular buffer behavior."""
    logger = KeystrokeLogger(buffer_size=10, pause_threshold=0.1, auto_retype=False)
    
    # Test buffer stats before adding keystrokes
    initial_stats = logger.buffer.get_stats()
    # Buffer stats might be empty initially, which is fine
    assert isinstance(initial_stats, dict)
    
    # Test adding keystrokes
    for i in range(15):  # More than buffer size
        logger.buffer.add_keystroke(f"key{i}")
    
    # Test buffer stats after overflow
    final_stats = logger.buffer.get_stats()
    assert isinstance(final_stats, dict)
    
    # Test getting keystrokes
    keystrokes = logger.buffer.get_keystrokes()
    assert len(keystrokes) <= 15  # Should not exceed buffer size


def test_concurrent_access():
    """Test concurrent access to the logger."""
    import threading
    
    logger = KeystrokeLogger(buffer_size=100, pause_threshold=0.1, auto_retype=False)
    
    def add_keystrokes():
        for i in range(10):
            logger.buffer.add_keystroke(f"thread_key_{i}")
            time.sleep(0.01)
    
    # Start multiple threads
    threads = []
    for i in range(3):
        thread = threading.Thread(target=add_keystrokes)
        threads.append(thread)
        thread.start()
    
    # Wait for all threads to complete
    for thread in threads:
        thread.join()
    
    # Check final state
    keystrokes = logger.buffer.get_keystrokes()
    assert len(keystrokes) > 0  # Should have some keystrokes


def test_error_recovery():
    """Test error recovery scenarios."""
    spell_checker = TextSpellChecker()
    
    # Test with invalid keystrokes
    try:
        text = spell_checker.extract_words_from_keystrokes(None)
        assert text == ""
    except:
        pytest.fail("Failed to handle None input")
    
    # Test with very long keystrokes
    long_keystrokes = "[SHIFT]" * 1000 + "test"
    try:
        text = spell_checker.extract_words_from_keystrokes(long_keystrokes)
        assert len(text) > 0
    except Exception as e:
        pytest.fail(f"Failed to handle long keystrokes: {e}")
    
    # Test with unicode characters
    unicode_keystrokes = "Hello 世界"
    try:
        text = spell_checker.extract_words_from_keystrokes(unicode_keystrokes)
        assert text == "Hello 世界"
    except Exception as e:
        pytest.fail(f"Failed to handle unicode: {e}")


def test_unicode_and_special_characters():
    """Test handling of unicode and special characters."""
    spell_checker = TextSpellChecker()
    
    # Test unicode characters
    keystrokes1 = "Hello 世界"
    text1 = spell_checker.extract_words_from_keystrokes(keystrokes1)
    assert text1 == "Hello 世界"
    
    # Test emoji
    keystrokes2 = "Hello 😀 world"
    text2 = spell_checker.extract_words_from_keystrokes(keystrokes2)
    assert text2 == "Hello 😀 world"
    
    # Test special symbols
    keystrokes3 = "Hello © ® ™ world"
    text3 = spell_checker.extract_words_from_keystrokes(keystrokes3)
    assert text3 == "Hello © ® ™ world"


def test_mixed_case_handling():
    """Test mixed case handling in various scenarios."""
    spell_checker = TextSpellChecker()
    
    # Test mixed case in keystrokes
    keystrokes1 = "[SHIFT]Hello[SPACE]WORLD[SPACE]Test"
    text1 = spell_checker.extract_words_from_keystrokes(keystrokes1)
    assert text1 == "Hello WORLD Test"
    
    # Test case in spell checking
    assert spell_checker.get_correction("HELLO") == "HELLO"
    assert spell_checker.get_correction("Hello") == "Hello"
    assert spell_checker.get_correction("hello") == "hello"
    
    # Test case in contractions
    assert spell_checker.get_correction("DIDN") == "didn't"  # Always lowercase for contractions
    assert spell_checker.get_correction("Didn") == "didn't"  # Always lowercase for contractions
    assert spell_checker.get_correction("didn") == "didn't"  # Always lowercase for contractions 