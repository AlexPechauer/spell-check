#!/usr/bin/env python3
"""
Test script to debug retyping issues.
"""

import os
import sys
from text_spellchecker import TextSpellChecker
from keystroke_logger import KeystrokeLogger
import logging

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_spell_checker():
    """Test the spell checker with various inputs."""
    print("=" * 60)
    print("TESTING SPELL CHECKER")
    print("=" * 60)
    
    spell_checker = TextSpellChecker()
    
    test_cases = [
        "Hello wrld",  # Should detect "wrld" as misspelled
        "This is a test",  # Should be correct
        "Hllo world",  # Should detect "Hllo" as misspelled
        "Maintenance",  # Should be correct
        ". Maintenance",  # Should be correct (from your log)
        "The quick brown fox",  # Should be correct
        "The quik brown fox",  # Should detect "quik" as misspelled
    ]
    
    for test_text in test_cases:
        print(f"\nTesting: '{test_text}'")
        
        # Test find_misspelled_words
        misspelled = spell_checker.find_misspelled_words(test_text)
        print(f"  Misspelled words: {misspelled}")
        
        # Test get_correction for each misspelled word
        corrections = []
        for word in misspelled:
            correction = spell_checker.get_correction(word)
            if correction != word:
                corrections.append((word, correction))
                print(f"  Correction: '{word}' → '{correction}'")
        
        # Test analyze_and_correct_keystrokes
        corrected_keystrokes, corrections_made = spell_checker.analyze_and_correct_keystrokes(test_text)
        print(f"  analyze_and_correct_keystrokes corrections: {corrections_made}")
        
        # Test get_targeted_correction_info
        clean_text, corrections_with_positions, deletion_start_pos = spell_checker.get_targeted_correction_info(test_text)
        print(f"  Targeted correction info:")
        print(f"    Clean text: '{clean_text}'")
        print(f"    Corrections with positions: {corrections_with_positions}")
        print(f"    Deletion start position: {deletion_start_pos}")

def test_keystroke_extraction():
    """Test keystroke extraction from various inputs."""
    print("\n" + "=" * 60)
    print("TESTING KEYSTROKE EXTRACTION")
    print("=" * 60)
    
    spell_checker = TextSpellChecker()
    
    test_keystrokes = [
        "Hello world",
        ".[SPACE][SHIFT]Maintenance",  # From your log
        "Hello[SPACE]world",
        "Test[SHIFT]ing",
        "Hello[BACKSPACE]world",
    ]
    
    for keystrokes in test_keystrokes:
        clean_text = spell_checker.extract_words_from_keystrokes(keystrokes)
        print(f"Keystrokes: '{keystrokes}' → Clean text: '{clean_text}'")

def test_retyping_logic():
    """Test the retyping logic directly."""
    print("\n" + "=" * 60)
    print("TESTING RETYPING LOGIC")
    print("=" * 60)
    
    spell_checker = TextSpellChecker()
    logger = KeystrokeLogger(
        buffer_size=50,
        pause_threshold=1.0,
        auto_retype=True,
        spell_checker=spell_checker,
        use_redis=False  # Use local buffer for testing
    )
    
    test_cases = [
        "Hello wrld",  # Should trigger retype
        "This is correct",  # Should not trigger retype
        "Hllo world",  # Should trigger retype
        ". Maintenance",  # Should not trigger retype
    ]
    
    for test_text in test_cases:
        print(f"\nTesting retype for: '{test_text}'")
        
        # Simulate the retyping logic
        clean_text = spell_checker.extract_words_from_keystrokes(test_text)
        print(f"  Extracted clean text: '{clean_text}'")
        
        misspelled_words = spell_checker.find_misspelled_words(clean_text)
        print(f"  Found misspelled words: {misspelled_words}")
        
        if misspelled_words:
            corrections_made = []
            for word in misspelled_words:
                correction = spell_checker.get_correction(word)
                if correction != word:
                    corrections_made.append((word, correction))
                    print(f"  Correction: '{word}' → '{correction}'")
            
            if corrections_made:
                print(f"  ✅ Would trigger retype with {len(corrections_made)} corrections")
            else:
                print(f"  ❌ No valid corrections found - would skip retype")
        else:
            print(f"  ❌ No misspelled words found - would skip retype")

if __name__ == "__main__":
    print("🔤 SPELL-CHECK RETYPING DEBUG TEST")
    print("=" * 60)
    
    try:
        test_spell_checker()
        test_keystroke_extraction()
        test_retyping_logic()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc() 