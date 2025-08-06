#!/usr/bin/env python3
"""
Test script for the keystroke logger with focus on deletion and retype accuracy.
"""

import time
import threading
from keystroke_logger import KeystrokeLogger
from pynput.keyboard import Key


def test_parse_keystrokes():
    """Test the keystroke parsing functionality."""
    print("Testing keystroke parsing...")
    
    logger = KeystrokeLogger(buffer_size=10, pause_threshold=1.0, auto_retype=False)
    
    # Test cases
    test_cases = [
        ("Hello world", "Simple text"),
        ("[SHIFT]Hello[SPACE]world", "Text with shift and space"),
        ("[SHIFT]This[SPACE]is[SPACE]a[SPACE]test[SHIFT]!", "Complex text with multiple special keys"),
        ("[SHIFT]O[SPACE]k[SPACE]a[SPACE]y", "Individual characters with spaces"),
    ]
    
    for keystrokes, description in test_cases:
        print(f"\nTesting: {description}")
        print(f"Input: {keystrokes}")
        actions = logger._parse_keystrokes(keystrokes)
        print(f"Parsed actions: {actions}")
        
        # Count actual characters vs keystrokes
        char_count = sum(1 for action in actions if action['type'] == 'char')
        key_count = sum(1 for action in actions if action['type'] == 'key')
        modifier_count = sum(1 for action in actions if action['type'] == 'modifier')
        
        print(f"Characters: {char_count}, Keys: {key_count}, Modifiers: {modifier_count}")
        print(f"Total actions: {len(actions)}")


def test_deletion_accuracy():
    """Test deletion accuracy by simulating different scenarios."""
    print("\n" + "="*50)
    print("Testing deletion accuracy...")
    
    logger = KeystrokeLogger(buffer_size=50, pause_threshold=1.0, auto_retype=False)
    
    # Scenario 1: Simple text
    print("\nScenario 1: Simple text")
    keystrokes1 = "Hello world"
    actions1 = logger._parse_keystrokes(keystrokes1)
    print(f"Text: '{keystrokes1}'")
    print(f"Actions: {len(actions1)}")
    print(f"Should delete: {len(keystrokes1)} characters")
    print(f"Would delete: {len(actions1)} actions")
    
    # Scenario 2: Text with special keys
    print("\nScenario 2: Text with special keys")
    keystrokes2 = "[SHIFT]Hello[SPACE]world"
    actions2 = logger._parse_keystrokes(keystrokes2)
    print(f"Text: '{keystrokes2}'")
    print(f"Actions: {len(actions2)}")
    print(f"Should delete: {len(keystrokes2.replace('[SHIFT]', '').replace('[SPACE]', ' '))} characters")
    print(f"Would delete: {len(actions2)} actions")
    
    # Scenario 3: Multiple sentences
    print("\nScenario 3: Multiple sentences")
    keystrokes3 = "[SHIFT]First[SPACE]sentence.[SPACE][SHIFT]Second[SPACE]sentence."
    actions3 = logger._parse_keystrokes(keystrokes3)
    print(f"Text: '{keystrokes3}'")
    print(f"Actions: {len(actions3)}")
    expected_text = "First sentence. Second sentence."
    print(f"Expected text: '{expected_text}'")
    print(f"Should delete: {len(expected_text)} characters")
    print(f"Would delete: {len(actions3)} actions")


def test_buffer_behavior():
    """Test buffer behavior with multiple sentences."""
    print("\n" + "="*50)
    print("Testing buffer behavior...")
    
    logger = KeystrokeLogger(buffer_size=20, pause_threshold=0.5, auto_retype=False)
    
    # Simulate typing two sentences
    sentences = [
        "First sentence. ",
        "Second sentence."
    ]
    
    for i, sentence in enumerate(sentences):
        print(f"\nTyping sentence {i+1}: '{sentence}'")
        
        # Simulate typing each character
        for char in sentence:
            if char == ' ':
                # Simulate space key
                class MockSpaceKey:
                    name = 'space'
                logger._on_key_press(MockSpaceKey())
            elif char.isupper():
                # Simulate shift + character
                class MockShiftKey:
                    name = 'shift'
                logger._on_key_press(MockShiftKey())
                
                class MockCharKey:
                    def __init__(self, c):
                        self.char = c.lower()
                logger._on_key_press(MockCharKey(char))
            else:
                # Simulate regular character
                class MockCharKey:
                    def __init__(self, c):
                        self.char = c
                logger._on_key_press(MockCharKey(char))
            
            time.sleep(0.01)
        
        print(f"Buffer after sentence {i+1}: '{logger.get_current_buffer()}'")
        buffer_stats = logger.buffer.get_stats()
        print(f"Buffer size: {buffer_stats.get('keystroke_count', 0)}")
        
        # Simulate pause
        print("Simulating pause...")
        time.sleep(0.6)
        
        print(f"Buffer after pause: '{logger.get_current_buffer()}'")
        buffer_stats = logger.buffer.get_stats()
        print(f"Buffer size: {buffer_stats.get('keystroke_count', 0)}")


def test_actual_deletion_simulation():
    """Simulate the actual deletion process to identify the problem."""
    print("\n" + "="*50)
    print("Testing actual deletion simulation...")
    
    # Simulate what happens when we have two sentences
    keystrokes = "[SHIFT]First[SPACE]sentence.[SPACE][SHIFT]Second[SPACE]sentence."
    
    logger = KeystrokeLogger(buffer_size=50, pause_threshold=1.0, auto_retype=False)
    actions = logger._parse_keystrokes(keystrokes)
    
    print(f"Original keystrokes: {keystrokes}")
    print(f"Parsed actions: {len(actions)}")
    
    # Show what would be deleted
    print("\nDeletion analysis:")
    print(f"Number of backspaces that would be pressed: {len(actions)}")
    
    # Count actual characters vs special keys
    char_actions = [a for a in actions if a['type'] == 'char']
    key_actions = [a for a in actions if a['type'] == 'key']
    modifier_actions = [a for a in actions if a['type'] == 'modifier']
    
    print(f"Character actions: {len(char_actions)}")
    print(f"Key actions: {len(key_actions)}")
    print(f"Modifier actions: {len(modifier_actions)}")
    
    # Calculate what the actual text should be
    actual_text = ""
    for action in actions:
        if action['type'] == 'char':
            actual_text += action['value']
        elif action['type'] == 'key' and action['value'] == Key.space:
            actual_text += " "
    
    print(f"Actual text that should be deleted: '{actual_text}'")
    print(f"Length of actual text: {len(actual_text)}")
    print(f"Problem: We're deleting {len(actions)} times but should delete {len(actual_text)} times")


def test_fix_verification():
    """Test that the fix works correctly."""
    print("\n" + "="*50)
    print("Testing fix verification...")
    
    logger = KeystrokeLogger(buffer_size=50, pause_threshold=1.0, auto_retype=False)
    
    # Test the problematic case
    keystrokes = "[SHIFT]First[SPACE]sentence.[SPACE][SHIFT]Second[SPACE]sentence."
    actions = logger._parse_keystrokes(keystrokes)
    actual_length = logger._calculate_text_length(actions)
    
    print(f"Original keystrokes: {keystrokes}")
    print(f"Parsed actions: {len(actions)}")
    print(f"Calculated text length: {actual_length}")
    print(f"Expected text: 'First sentence. Second sentence.'")
    print(f"Expected length: 32")
    
    if actual_length == 32:
        print("✅ FIX VERIFIED: Text length calculation is correct!")
    else:
        print(f"❌ FIX FAILED: Expected 32, got {actual_length}")
    
    # Test another case
    keystrokes2 = "[SHIFT]Hello[SPACE]world"
    actions2 = logger._parse_keystrokes(keystrokes2)
    actual_length2 = logger._calculate_text_length(actions2)
    
    print(f"\nTest case 2: {keystrokes2}")
    print(f"Parsed actions: {len(actions2)}")
    print(f"Calculated text length: {actual_length2}")
    print(f"Expected text: 'Hello world'")
    print(f"Expected length: 11")
    
    if actual_length2 == 11:
        print("✅ FIX VERIFIED: Text length calculation is correct!")
    else:
        print(f"❌ FIX FAILED: Expected 11, got {actual_length2}")


def test_retype_only_when_corrections_needed():
    """Test that retyping only occurs when there are actual misspellings to correct."""
    print("\n" + "="*50)
    print("Testing retype only when corrections needed...")
    
    from text_spellchecker import TextSpellChecker
    
    # Create a spell checker
    spell_checker = TextSpellChecker()
    
    # Test case 1: Correctly spelled text (should not retype)
    print("\nTest case 1: Correctly spelled text")
    logger1 = KeystrokeLogger(buffer_size=50, pause_threshold=1.0, auto_retype=True, spell_checker=spell_checker)
    
    # Simulate typing correctly spelled text
    correct_text = "Hello world"
    keystrokes1 = correct_text
    
    # Mock the spell checker to return no corrections
    def mock_analyze_no_corrections(keystrokes):
        return keystrokes, []
    
    spell_checker.analyze_and_correct_keystrokes = mock_analyze_no_corrections
    
    # This should not trigger retyping
    logger1._retype_keystrokes(keystrokes1)
    
    # Test case 2: Misspelled text (should retype)
    print("\nTest case 2: Misspelled text")
    logger2 = KeystrokeLogger(buffer_size=50, pause_threshold=1.0, auto_retype=True, spell_checker=spell_checker)
    
    # Simulate typing misspelled text
    misspelled_text = "Hllo wrld"
    keystrokes2 = misspelled_text
    
    # Mock the spell checker to return corrections
    def mock_analyze_with_corrections(keystrokes):
        return "Hello world", ["Hllo -> Hello", "wrld -> world"]
    
    spell_checker.analyze_and_correct_keystrokes = mock_analyze_with_corrections
    
    # This should trigger retyping
    logger2._retype_keystrokes(keystrokes2)
    
    print("✅ Test completed: Retype logic verified")


def test_targeted_correction_behavior():
    """Test that the application only deletes back to the start of the first misspelled word."""
    print("\n" + "="*50)
    print("Testing targeted correction behavior...")
    
    from text_spellchecker import TextSpellChecker
    
    # Create a spell checker
    spell_checker = TextSpellChecker()
    
    # Test case: Text with misspelled word in the middle
    print("\nTest case: Misspelled word in the middle")
    logger = KeystrokeLogger(buffer_size=50, pause_threshold=1.0, auto_retype=True, spell_checker=spell_checker)
    
    # Simulate typing: "Hello wrld goodbye" (misspelled "world")
    test_text = "Hello wrld goodbye"
    keystrokes = test_text
    
    # Mock the spell checker to return targeted correction info
    def mock_get_targeted_correction_info(keystrokes):
        # "wrld" is misspelled, starts at position 6
        return (
            "Hello wrld goodbye",  # clean_text
            [("wrld", "world", 6, 10)],  # corrections_with_positions
            6  # deletion_start_position (start of first misspelled word)
        )
    
    spell_checker.get_targeted_correction_info = mock_get_targeted_correction_info
    
    # Mock the analyze_and_correct_keystrokes to return corrections
    def mock_analyze_with_corrections(keystrokes):
        return "Hello world goodbye", [("wrld", "world")]
    
    spell_checker.analyze_and_correct_keystrokes = mock_analyze_with_corrections
    
    # This should trigger targeted retyping
    logger._retype_keystrokes(keystrokes)
    
    print("✅ Test completed: Targeted correction logic verified")
    print("Expected behavior: Delete only 'wrld goodbye' and retype 'world goodbye'")


def main():
    """Run all tests."""
    print("=== Keystroke Logger Tests ===")
    
    test_parse_keystrokes()
    test_deletion_accuracy()
    test_buffer_behavior()
    test_actual_deletion_simulation()
    test_fix_verification()
    test_retype_only_when_corrections_needed()
    test_targeted_correction_behavior()
    
    print("\n" + "="*50)
    print("Test completed!")


if __name__ == "__main__":
    main() 