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
        Extract actual text from keystroke string by removing special key markers.
        
        Args:
            keystrokes: String containing keystrokes with special key markers
            
        Returns:
            Clean text string with only actual characters
        """
        # Remove special key markers like [SHIFT], [SPACE], [BACKSPACE], etc.
        # Keep only actual characters and spaces
        text = keystrokes
        
        # Replace [SPACE] with actual spaces
        text = re.sub(r'\[SPACE\]', ' ', text)
        
        # Remove other special key markers
        text = re.sub(r'\[[A-Z]+\]', '', text)
        
        # Clean up multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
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
        
        # Split text into words, preserving punctuation
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Find misspelled words
        misspelled = self.spell_checker.unknown(words)
        
        return list(misspelled)
    
    def get_correction(self, word: str) -> str:
        """
        Get the best correction for a misspelled word.
        
        Args:
            word: Misspelled word
            
        Returns:
            Corrected word, or original word if no good correction found
        """
        correction = self.spell_checker.correction(word)
        return correction if correction else word
    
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
                self.logger.info(f"Corrected '{word}' to '{correction}'")
        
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
        
        # Create corrected keystrokes by replacing misspelled words
        corrected_keystrokes = keystrokes
        
        for original, corrected in corrections:
            # Replace the word in the keystroke string
            # This is a simplified approach - in practice, we might need more sophisticated parsing
            corrected_keystrokes = self._replace_word_in_keystrokes(
                corrected_keystrokes, original, corrected
            )
        
        return corrected_keystrokes, corrections
    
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
        # This is a simplified implementation
        # In practice, we'd need to parse the keystrokes more carefully
        # to handle cases where the word might be split by special keys
        
        # For now, we'll do a simple replacement
        # This works for basic cases but might need refinement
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