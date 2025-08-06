#!/usr/bin/env python3
"""
Spell checker class that integrates with keystroke logging.
"""

import re
import logging
from typing import List, Dict, Tuple
from spellchecker import SpellChecker as PySpellChecker


class TextSpellChecker:
    """Spell checker that analyzes keystroke buffers and corrects misspelled words."""
    
    def __init__(self, language='en', custom_words: List[str] = None):
        """
        Initialize the spell checker.
        
        Args:
            language: Language code for spell checking (default: 'en')
            custom_words: List of custom words to add to the dictionary
        """
        self.spell_checker = PySpellChecker(language=language)
        self.logger = logging.getLogger(__name__)
        
        # Add custom words if provided
        if custom_words:
            for word in custom_words:
                self.spell_checker.word_frequency.load_words([word])
        
        self.logger.info(f"Spell checker initialized for language: {language}")
    
    def extract_words_from_keystrokes(self, keystrokes: str) -> str:
        """
        Extract actual text from keystroke string by simulating the typing process.
        
        Args:
            keystrokes: String containing keystrokes with special key markers
            
        Returns:
            Clean text string with only actual characters
        """
        # Handle edge cases
        if keystrokes is None:
            return ""
        
        if not keystrokes:
            return ""
        
        # Simulate the typing process to get the final text
        result = ""
        i = 0
        shift_pressed = False
        
        while i < len(keystrokes):
            if keystrokes[i] == '[':
                # Find the closing bracket
                end = keystrokes.find(']', i)
                if end == -1:
                    # No closing bracket, treat as regular character
                    result += keystrokes[i]
                    i += 1
                    continue
                
                # Extract the key name
                key_name = keystrokes[i+1:end].lower()
                
                # Handle special keys
                if key_name == 'space':
                    result += " "
                    shift_pressed = False
                elif key_name == 'backspace':
                    # Remove the last character
                    if result:
                        result = result[:-1]
                elif key_name == 'shift':
                    # Shift key - next character will be uppercase
                    shift_pressed = True
                elif key_name == 'enter':
                    result += "\n"
                    shift_pressed = False
                elif key_name == 'tab':
                    result += "\t"
                    shift_pressed = False
                elif key_name == 'apostrophe':
                    # Add apostrophe character
                    result += "'"
                    shift_pressed = False
                # Ignore other special keys for now
                
                i = end + 1
            else:
                # Regular character
                if shift_pressed:
                    result += keystrokes[i].upper()
                    shift_pressed = False
                else:
                    result += keystrokes[i]
                i += 1
        
        # Clean up multiple spaces and normalize
        # First normalize multiple newlines and tabs to single
        result = re.sub(r'\n+', '\n', result)  # Normalize multiple newlines to single
        result = re.sub(r'\t+', '\t', result)  # Normalize multiple tabs to single
        # Clean up multiple spaces (but not tabs or newlines)
        result = re.sub(r' +', ' ', result)  # Clean up multiple spaces to single space
        # Only strip leading/trailing spaces if there are other characters
        if result and not result.isspace():
            result = result.strip(' ')
        
        return result
    
    def find_misspelled_words(self, text: str) -> List[str]:
        """
        Find all misspelled words in the given text.
        
        Args:
            text: Text to check for misspellings
            
        Returns:
            List of misspelled words
        """
        if not text:
            return []
        
        # Split text into words, preserving punctuation and apostrophes
        words = re.findall(r"\b[\w']+\b", text.lower())
        
        # Filter out very short words and common contractions
        filtered_words = []
        for word in words:
            # Skip very short words (likely not real misspellings)
            if len(word) <= 2:
                continue
            
            # Skip common contractions that might be flagged incorrectly
            if word in ['didn', 'don', 'won', 'can', 'isn', 'aren', 'wasn', 'weren', 
                       'hasn', 'haven', 'hadn', 'wouldn', 'couldn', 'shouldn']:
                continue
            
            filtered_words.append(word)
        
        # Find misspelled words
        misspelled = self.spell_checker.unknown(filtered_words)
        
        # Additional filtering: only include words that have valid corrections
        final_misspelled = []
        for word in misspelled:
            correction = self.spell_checker.correction(word)
            if correction and correction != word and len(correction) > 0:
                final_misspelled.append(word)
        
        self.logger.debug(f"Text: '{text}'")
        self.logger.debug(f"Words found: {words}")
        self.logger.debug(f"Filtered words: {filtered_words}")
        self.logger.debug(f"Misspelled words: {final_misspelled}")
        
        return final_misspelled
    
    def get_correction(self, word: str) -> str:
        """
        Get the best correction for a misspelled word.
        
        Args:
            word: Misspelled word
            
        Returns:
            Corrected word, or original word if no good correction found
        """
        # Handle edge cases
        if not word or word.strip() == "":
            return word
        
        # Handle common contractions and edge cases
        word_lower = word.lower()
        
        # Common contractions
        contractions = {
            "didn": "didn't",
            "don": "don't",
            "won": "won't",
            "can": "can't",
            "isn": "isn't",
            "aren": "aren't",
            "wasn": "wasn't",
            "weren": "weren't",
            "hasn": "hasn't",
            "haven": "haven't",
            "hadn": "hadn't",
            "wouldn": "wouldn't",
            "couldn": "couldn't",
            "shouldn": "shouldn't",
            "mightn": "mightn't",
            "mustn": "mustn't"
        }
        
        # Check for contractions first
        if word_lower in contractions:
            correction = contractions[word_lower]
            self.logger.debug(f"Contraction correction: '{word}' → '{correction}'")
            return correction
        
        # Get spell checker correction
        correction = self.spell_checker.correction(word_lower)
        
        # Only return correction if it's significantly different and not empty
        if correction and correction != word_lower and len(correction) > 0:
            # Additional validation: make sure the correction is reasonable
            # Check if the correction is in the dictionary
            if correction in self.spell_checker:
                # Preserve original case
                if word.isupper():
                    final_correction = correction.upper()
                elif word.istitle():
                    final_correction = correction.title()
                else:
                    final_correction = correction
                
                self.logger.debug(f"Spell checker correction: '{word}' → '{final_correction}'")
                return final_correction
            else:
                self.logger.debug(f"Correction '{correction}' not in dictionary, keeping original: '{word}'")
        
        self.logger.debug(f"No valid correction found for: '{word}'")
        return word
    
    def correct_text(self, text: str) -> str:
        """
        Correct all misspelled words in the text.
        
        Args:
            text: Text to correct
            
        Returns:
            Corrected text
        """
        if not text:
            return text
        
        # Find misspelled words
        misspelled = self.find_misspelled_words(text)
        
        if not misspelled:
            return text
        
        # Create a copy of the text to modify
        corrected_text = text
        
        # Replace each misspelled word with its correction
        for word in misspelled:
            correction = self.get_correction(word)
            if correction != word:
                # Use case-insensitive replacement to preserve original case
                pattern = re.compile(re.escape(word), re.IGNORECASE)
                corrected_text = pattern.sub(correction, corrected_text)
                self.logger.info(f"SPELL CHECK: '{word}' → '{correction}'")
        
        return corrected_text
    
    def analyze_and_correct_keystrokes(self, keystrokes: str) -> Tuple[str, List[str]]:
        """
        Analyze keystrokes and return corrected text with list of corrections made.
        
        Args:
            keystrokes: Raw keystroke string from the buffer
            
        Returns:
            Tuple of (corrected_keystrokes, list_of_corrections)
        """
        # Extract clean text from keystrokes
        clean_text = self.extract_words_from_keystrokes(keystrokes)
        
        if not clean_text:
            return keystrokes, []
        
        # Find misspelled words
        misspelled = self.find_misspelled_words(clean_text)
        
        if not misspelled:
            return keystrokes, []
        
        # Get corrections
        corrections = []
        for word in misspelled:
            correction = self.get_correction(word)
            if correction != word:
                corrections.append((word, correction))
        
        # For keystroke correction, we'll use the corrected clean text
        # and convert it back to keystrokes rather than trying to replace within keystrokes
        corrected_clean_text = clean_text
        for original, corrected in corrections:
            # Use case-insensitive replacement to preserve original case
            pattern = re.compile(re.escape(original), re.IGNORECASE)
            corrected_clean_text = pattern.sub(corrected, corrected_clean_text)
        
        # Convert the corrected clean text back to keystrokes
        corrected_keystrokes = self._text_to_keystrokes(corrected_clean_text)
        
        return corrected_keystrokes, corrections
    
    def _text_to_keystrokes(self, text: str) -> str:
        """
        Convert clean text back to keystroke format.
        
        Args:
            text: Clean text to convert
            
        Returns:
            Keystroke string
        """
        if not text:
            return ""
        
        keystrokes = ""
        for char in text:
            if char == ' ':
                keystrokes += "[SPACE]"
            elif char.isupper():
                keystrokes += f"[SHIFT]{char.lower()}"
            else:
                keystrokes += char
        
        return keystrokes
    
    def _replace_word_in_keystrokes(self, keystrokes: str, original: str, corrected: str) -> str:
        """
        Replace a word in the keystroke string with its correction.
        
        Args:
            keystrokes: Original keystroke string
            original: Original misspelled word
            corrected: Corrected word
            
        Returns:
            Keystroke string with the word replaced
        """
        # This method is now deprecated in favor of the approach in analyze_and_correct_keystrokes
        # which converts clean text back to keystrokes
        return keystrokes.replace(original, corrected)
    
    def add_custom_word(self, word: str):
        """
        Add a custom word to the spell checker dictionary.
        
        Args:
            word: Word to add to the dictionary
        """
        self.spell_checker.word_frequency.load_words([word.lower()])
        self.logger.info(f"Added custom word: {word}")
    
    def get_suggestions(self, word: str, max_suggestions: int = 5) -> List[str]:
        """
        Get spelling suggestions for a word.
        
        Args:
            word: Word to get suggestions for
            max_suggestions: Maximum number of suggestions to return
            
        Returns:
            List of spelling suggestions
        """
        suggestions = self.spell_checker.candidates(word)
        return list(suggestions)[:max_suggestions] 

    def find_misspelled_words_with_positions(self, text: str) -> List[Tuple[str, int, int]]:
        """
        Find all misspelled words in the given text with their start and end positions.
        
        Args:
            text: Text to check for misspellings
            
        Returns:
            List of tuples: (word, start_position, end_position)
        """
        if not text:
            return []
        
        misspelled_positions = []
        
        # Find all word boundaries with their positions, including apostrophes
        # This regex matches words that can contain apostrophes (like contractions)
        for match in re.finditer(r"\b[\w']+\b", text):
            word = match.group()
            start_pos = match.start()
            end_pos = match.end()
            
            # Check if this word is misspelled (case-insensitive)
            if word.lower() not in self.spell_checker:
                # Also check if the correction is significantly different
                correction = self.spell_checker.correction(word.lower())
                if correction and correction != word.lower() and len(correction) > 0:
                    misspelled_positions.append((word, start_pos, end_pos))
        
        return misspelled_positions
    
    def get_targeted_correction_info(self, keystrokes: str) -> Tuple[str, List[Tuple[str, str, int, int]], int]:
        """
        Get information needed for targeted correction (delete only what's necessary).
        
        Args:
            keystrokes: Raw keystroke string from the buffer
            
        Returns:
            Tuple of (clean_text, corrections_with_positions, deletion_start_position)
            corrections_with_positions: List of (original_word, corrected_word, start_pos, end_pos)
            deletion_start_position: Position to start deleting from
        """
        # Extract clean text from keystrokes
        clean_text = self.extract_words_from_keystrokes(keystrokes)
        
        if not clean_text:
            return clean_text, [], 0
        
        # Find misspelled words with their positions
        misspelled_positions = self.find_misspelled_words_with_positions(clean_text)
        
        if not misspelled_positions:
            return clean_text, [], 0
        
        # Get corrections for each misspelled word
        corrections_with_positions = []
        for word, start_pos, end_pos in misspelled_positions:
            correction = self.get_correction(word)
            if correction != word:
                corrections_with_positions.append((word, correction, start_pos, end_pos))
        
        # Find the earliest position to start deleting from
        if corrections_with_positions:
            deletion_start_position = min(start_pos for _, _, start_pos, _ in corrections_with_positions)
        else:
            deletion_start_position = 0
        
        return clean_text, corrections_with_positions, deletion_start_position 