#!/usr/bin/env python3
"""
Test script to verify the deletion logic fix.
"""

from keystroke_logger import KeystrokeLogger
from text_spellchecker import TextSpellChecker


def test_deletion_logic():
    """Test the deletion logic with spell checking."""
    print("=== Testing Deletion Logic ===")
    
    # Create spell checker
    spell_checker = TextSpellChecker()
    
    # Create logger (not actually logging, just for testing)
    logger = KeystrokeLogger(spell_checker=spell_checker, auto_retype=False)
    
    # Test cases
    test_cases = [
        "[SHIFT]Hello[SPACE]world",  # Correct spelling
        "[SHIFT]Hllo[SPACE]wrld",    # Misspelled
        "[SHIFT]This[SPACE]is[SPACE]a[SPACE]test.",  # Correct
        "[SHIFT]This[SPACE]is[SPACE]a[SPACE]tst.",   # Misspelled
    ]
    
    for keystrokes in test_cases:
        print(f"\n--- Testing: {keystrokes} ---")
        
        # Parse original keystrokes for deletion
        original_actions = logger._parse_keystrokes(keystrokes)
        deletion_length = logger._calculate_text_length(original_actions)
        
        # Apply spell checking
        corrected_keystrokes, corrections = spell_checker.analyze_and_correct_keystrokes(keystrokes)
        corrected_actions = logger._parse_keystrokes(corrected_keystrokes)
        
        print(f"Original keystrokes: {keystrokes}")
        print(f"Original actions: {len(original_actions)}")
        print(f"Deletion length: {deletion_length}")
        print(f"Corrections: {corrections}")
        print(f"Corrected keystrokes: {corrected_keystrokes}")
        print(f"Corrected actions: {len(corrected_actions)}")
        
        # Verify that deletion length matches original text length
        clean_original = spell_checker.extract_words_from_keystrokes(keystrokes)
        print(f"Original clean text: '{clean_original}' (length: {len(clean_original)})")
        print(f"Deletion length matches: {deletion_length == len(clean_original)}")


def test_multiple_sentences():
    """Test with multiple sentences to ensure no over-deletion."""
    print("\n" + "="*50)
    print("=== Testing Multiple Sentences ===")
    
    spell_checker = TextSpellChecker()
    logger = KeystrokeLogger(spell_checker=spell_checker, auto_retype=False)
    
    # Simulate two sentences
    sentence1 = "[SHIFT]First[SPACE]sentence."
    sentence2 = "[SPACE][SHIFT]Second[SPACE]sentence."
    
    print(f"Sentence 1: {sentence1}")
    print(f"Sentence 2: {sentence2}")
    
    # Test each sentence individually
    for i, sentence in enumerate([sentence1, sentence2], 1):
        print(f"\n--- Sentence {i} ---")
        
        original_actions = logger._parse_keystrokes(sentence)
        deletion_length = logger._calculate_text_length(original_actions)
        
        corrected_keystrokes, corrections = spell_checker.analyze_and_correct_keystrokes(sentence)
        
        clean_text = spell_checker.extract_words_from_keystrokes(sentence)
        
        print(f"Clean text: '{clean_text}'")
        print(f"Text length: {len(clean_text)}")
        print(f"Deletion length: {deletion_length}")
        print(f"Match: {deletion_length == len(clean_text)}")


def test_typing_simulation():
    """Test the typing simulation method."""
    print("\n" + "="*50)
    print("=== Testing Typing Simulation ===")
    
    spell_checker = TextSpellChecker()
    logger = KeystrokeLogger(spell_checker=spell_checker, auto_retype=False)
    
    # Test cases with backspaces
    test_cases = [
        "[SHIFT]Hello[SPACE]world",  # Normal typing
        "[SHIFT]Hllo[BACKSPACE]e[SPACE]world",  # With backspace correction
        "[SHIFT]This[SPACE]is[SPACE]a[SPACE]test[BACKSPACE][BACKSPACE]ing.",  # Multiple backspaces
        "[SHIFT]Mistake[BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE][BACKSPACE]Correct",  # Many backspaces
    ]
    
    for keystrokes in test_cases:
        print(f"\n--- Testing: {keystrokes} ---")
        
        # Simulate typing
        simulated_text = logger._simulate_typing_result(keystrokes)
        deletion_count = logger._calculate_deletion_length(keystrokes)
        
        print(f"Simulated text: '{simulated_text}'")
        print(f"Text length: {len(simulated_text)}")
        print(f"Deletion count: {deletion_count}")
        print(f"Match: {deletion_count == len(simulated_text)}")


def main():
    """Run deletion logic tests."""
    print("=== Deletion Logic Tests ===")
    
    test_deletion_logic()
    test_multiple_sentences()
    test_typing_simulation()
    
    print("\n" + "="*50)
    print("✅ Deletion logic tests completed!")


if __name__ == "__main__":
    main() 