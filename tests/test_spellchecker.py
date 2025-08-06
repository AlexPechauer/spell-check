#!/usr/bin/env python3
"""
Test script for the spellchecker functionality.
"""

from text_spellchecker import TextSpellChecker


def test_basic_spellchecker():
    """Test basic spellchecker functionality."""
    print("=== Testing Basic Spellchecker ===")
    
    # Initialize spell checker
    spell_checker = TextSpellChecker()
    
    # Test cases
    test_cases = [
        ("Hello world", "Correct text"),
        ("Hllo wrld", "Misspelled text"),
        ("[SHIFT]Hello[SPACE]world", "Keystroke format - correct"),
        ("[SHIFT]Hllo[SPACE]wrld", "Keystroke format - misspelled"),
        ("This is a test sentence.", "Correct sentence"),
        ("This is a tst sentnce.", "Misspelled sentence"),
    ]
    
    for text, description in test_cases:
        print(f"\n--- {description} ---")
        print(f"Input: {text}")
        
        # Extract clean text
        clean_text = spell_checker.extract_words_from_keystrokes(text)
        print(f"Clean text: '{clean_text}'")
        
        # Find misspelled words
        misspelled = spell_checker.find_misspelled_words(clean_text)
        print(f"Misspelled words: {misspelled}")
        
        # Get corrections
        if misspelled:
            corrections = []
            for word in misspelled:
                correction = spell_checker.get_correction(word)
                corrections.append((word, correction))
            print(f"Corrections: {corrections}")
        
        # Test full correction
        corrected_text = spell_checker.correct_text(clean_text)
        print(f"Corrected text: '{corrected_text}'")


def test_keystroke_analysis():
    """Test keystroke analysis and correction."""
    print("\n" + "="*50)
    print("=== Testing Keystroke Analysis ===")
    
    spell_checker = TextSpellChecker()
    
    # Test keystroke strings
    keystroke_tests = [
        "[SHIFT]Hllo[SPACE]wrld",
        "[SHIFT]This[SPACE]is[SPACE]a[SPACE]tst[SPACE]sentnce.",
        "[SHIFT]Prfct[SPACE]spelling[SPACE]here.",
    ]
    
    for keystrokes in keystroke_tests:
        print(f"\n--- Testing: {keystrokes} ---")
        
        # Analyze and correct
        corrected_keystrokes, corrections = spell_checker.analyze_and_correct_keystrokes(keystrokes)
        
        print(f"Original: {keystrokes}")
        print(f"Corrected: {corrected_keystrokes}")
        print(f"Corrections made: {corrections}")


def test_custom_words():
    """Test adding custom words to the dictionary."""
    print("\n" + "="*50)
    print("=== Testing Custom Words ===")
    
    # Initialize with custom words
    custom_words = ["pyspellchecker", "keystroke", "autocorrect"]
    spell_checker = TextSpellChecker(custom_words=custom_words)
    
    # Test text with custom words
    test_text = "I am using pyspellchecker for keystroke autocorrect functionality."
    
    print(f"Test text: {test_text}")
    
    # Check for misspelled words
    misspelled = spell_checker.find_misspelled_words(test_text)
    print(f"Misspelled words: {misspelled}")
    
    if not misspelled:
        print("✅ All words are correctly recognized (including custom words)")


def test_integration_simulation():
    """Simulate the integration with keystroke logger."""
    print("\n" + "="*50)
    print("=== Testing Integration Simulation ===")
    
    spell_checker = TextSpellChecker()
    
    # Simulate what happens when user types with misspellings
    original_keystrokes = "[SHIFT]Hllo[SPACE]wrld,[SPACE]this[SPACE]is[SPACE]a[SPACE]tst."
    
    print(f"User types: {original_keystrokes}")
    
    # Extract clean text
    clean_text = spell_checker.extract_words_from_keystrokes(original_keystrokes)
    print(f"Clean text: '{clean_text}'")
    
    # Find misspellings
    misspelled = spell_checker.find_misspelled_words(clean_text)
    print(f"Misspelled words: {misspelled}")
    
    # Get corrections
    corrections = []
    for word in misspelled:
        correction = spell_checker.get_correction(word)
        corrections.append((word, correction))
    
    print(f"Corrections: {corrections}")
    
    # Simulate corrected keystrokes
    corrected_keystrokes = original_keystrokes
    for original, corrected in corrections:
        corrected_keystrokes = corrected_keystrokes.replace(original, corrected)
    
    print(f"Corrected keystrokes: {corrected_keystrokes}")
    
    # Show what the final text would be
    final_text = spell_checker.extract_words_from_keystrokes(corrected_keystrokes)
    print(f"Final text: '{final_text}'")


def main():
    """Run all spellchecker tests."""
    print("=== Spellchecker Tests ===")
    
    test_basic_spellchecker()
    test_keystroke_analysis()
    test_custom_words()
    test_integration_simulation()
    
    print("\n" + "="*50)
    print("✅ All spellchecker tests completed!")


if __name__ == "__main__":
    main() 