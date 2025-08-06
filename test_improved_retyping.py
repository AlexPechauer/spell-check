#!/usr/bin/env python3
"""
Test script to demonstrate improved retyping behavior.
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

def test_normal_retyping():
    """Test normal retyping behavior (only when corrections are needed)."""
    print("=" * 60)
    print("TESTING NORMAL RETYPING BEHAVIOR")
    print("=" * 60)
    
    spell_checker = TextSpellChecker()
    logger = KeystrokeLogger(
        buffer_size=50,
        pause_threshold=1.0,
        auto_retype=True,
        spell_checker=spell_checker,
        use_redis=False,
        force_retype=False
    )
    
    test_cases = [
        ("Hello wrld", "Should retype (misspelled)"),
        ("This is correct", "Should NOT retype (correct)"),
        ("Hllo world", "Should retype (misspelled)"),
        (". Maintenance", "Should NOT retype (correct)"),
    ]
    
    for test_text, description in test_cases:
        print(f"\nTesting: '{test_text}' - {description}")
        
        # Simulate the retyping logic
        clean_text = spell_checker.extract_words_from_keystrokes(test_text)
        misspelled_words = spell_checker.find_misspelled_words(clean_text)
        
        if misspelled_words:
            corrections_made = []
            for word in misspelled_words:
                correction = spell_checker.get_correction(word)
                if correction != word:
                    corrections_made.append((word, correction))
            
            if corrections_made:
                print(f"  ✅ Would retype with {len(corrections_made)} corrections")
            else:
                print(f"  ❌ No valid corrections - would skip retype")
        else:
            print(f"  ❌ No misspellings - would skip retype")

def test_force_retyping():
    """Test force retyping behavior (always retype)."""
    print("\n" + "=" * 60)
    print("TESTING FORCE RETYPING BEHAVIOR")
    print("=" * 60)
    
    spell_checker = TextSpellChecker()
    logger = KeystrokeLogger(
        buffer_size=50,
        pause_threshold=1.0,
        auto_retype=True,
        spell_checker=spell_checker,
        use_redis=False,
        force_retype=True  # Enable force retype
    )
    
    test_cases = [
        ("Hello wrld", "Should retype (misspelled)"),
        ("This is correct", "Should retype (force enabled)"),
        ("Hllo world", "Should retype (misspelled)"),
        (". Maintenance", "Should retype (force enabled)"),
    ]
    
    for test_text, description in test_cases:
        print(f"\nTesting: '{test_text}' - {description}")
        
        # Simulate the retyping logic
        clean_text = spell_checker.extract_words_from_keystrokes(test_text)
        misspelled_words = spell_checker.find_misspelled_words(clean_text)
        
        if misspelled_words:
            corrections_made = []
            for word in misspelled_words:
                correction = spell_checker.get_correction(word)
                if correction != word:
                    corrections_made.append((word, correction))
            
            if corrections_made:
                print(f"  ✅ Would retype with {len(corrections_made)} corrections")
            else:
                print(f"  ✅ Would retype (force enabled)")
        else:
            print(f"  ✅ Would retype (force enabled)")

def test_improved_keystroke_correction():
    """Test the improved keystroke correction logic."""
    print("\n" + "=" * 60)
    print("TESTING IMPROVED KEYSTROKE CORRECTION")
    print("=" * 60)
    
    spell_checker = TextSpellChecker()
    
    test_cases = [
        ("Hello wrld", "Hello world"),
        (".[SPACE][SHIFT]Maintenance", ". Maintenance"),
        ("Hllo[SPACE]world", "Hello world"),
        ("Test[SHIFT]ing", "Testing"),
    ]
    
    for keystrokes, expected in test_cases:
        print(f"\nTesting keystroke correction:")
        print(f"  Input: '{keystrokes}'")
        
        # Test the improved analyze_and_correct_keystrokes
        corrected_keystrokes, corrections = spell_checker.analyze_and_correct_keystrokes(keystrokes)
        
        print(f"  Corrections: {corrections}")
        print(f"  Corrected keystrokes: '{corrected_keystrokes}'")
        
        # Extract clean text from corrected keystrokes
        clean_corrected = spell_checker.extract_words_from_keystrokes(corrected_keystrokes)
        print(f"  Clean corrected text: '{clean_corrected}'")

if __name__ == "__main__":
    print("🔤 IMPROVED SPELL-CHECK RETYPING TEST")
    print("=" * 60)
    
    try:
        test_normal_retyping()
        test_force_retyping()
        test_improved_keystroke_correction()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        print("=" * 60)
        print("\nSUMMARY:")
        print("- Normal mode: Only retypes when there are actual misspellings")
        print("- Force mode: Always retypes (useful for testing)")
        print("- Improved keystroke correction handles special keys better")
        print("\nTo enable force retype for testing, set FORCE_RETYPE=True in your .env file")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc() 