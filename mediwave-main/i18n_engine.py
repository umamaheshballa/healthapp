"""
MediWeave i18n Engine - Multilingual Support System
Handles translation, glossaries, and cultural preferences
"""

import json
import os
from typing import Dict, Optional, List
from pathlib import Path

class MediWeaveI18n:
    """Multilingual translation and localization engine"""
    
    def __init__(self, locales_dir: str = "locales"):
        self.locales_dir = locales_dir
        self.current_lang = "en"
        self.strings = {}
        self.glossary = {}
        self.fallback_lang = "en"
        self._ensure_locales_exist()
        self.load_language("en")
    
    def _ensure_locales_exist(self):
        """Create locales directory if it doesn't exist"""
        Path(self.locales_dir).mkdir(exist_ok=True)
    
    def load_language(self, lang_code: str) -> bool:
        """Load language strings and medical glossary"""
        try:
            # Load UI strings
            strings_path = os.path.join(self.locales_dir, f"{lang_code}.json")
            if os.path.exists(strings_path):
                with open(strings_path, 'r', encoding='utf-8') as f:
                    self.strings = json.load(f)
            else:
                # Fallback to English
                self.strings = {}
            
            # Load medical glossary
            glossary_path = os.path.join(self.locales_dir, "glossary_medical.json")
            if os.path.exists(glossary_path):
                with open(glossary_path, 'r', encoding='utf-8') as f:
                    all_glossaries = json.load(f)
                    self.glossary = all_glossaries.get(lang_code, {})
            
            self.current_lang = lang_code
            return True
        except Exception as e:
            print(f"Error loading language {lang_code}: {e}")
            return False
    
    def t(self, key: str, **kwargs) -> str:
        """
        Translate a key to current language
        
        Args:
            key: Translation key (e.g., "form.age", "msg.validation")
            **kwargs: Variables to interpolate
        
        Returns:
            Translated string or key if not found
        """
        text = self.strings.get(key, key)
        try:
            return text.format(**kwargs) if kwargs else text
        except KeyError:
            return text
    
    def term(self, medical_term: str, lang_code: Optional[str] = None) -> str:
        """
        Translate medical term
        
        Args:
            medical_term: Medical term in English (e.g., "fever", "chest_pain")
            lang_code: Target language (default: current)
        
        Returns:
            Translated medical term
        """
        target_lang = lang_code or self.current_lang
        
        # Load glossary for target language if needed
        if target_lang != self.current_lang:
            glossary_path = os.path.join(self.locales_dir, "glossary_medical.json")
            if os.path.exists(glossary_path):
                with open(glossary_path, 'r', encoding='utf-8') as f:
                    all_glossaries = json.load(f)
                    return all_glossaries.get(target_lang, {}).get(medical_term, medical_term)
        
        return self.glossary.get(medical_term, medical_term)
    
    def has_translation(self, key: str) -> bool:
        """Check if translation exists"""
        return key in self.strings
    
    def get_all_keys(self) -> List[str]:
        """Get all available translation keys"""
        return list(self.strings.keys())

# Global singleton
_i18n_instance = None

def get_i18n() -> MediWeaveI18n:
    """Get or create global i18n instance"""
    global _i18n_instance
    if _i18n_instance is None:
        _i18n_instance = MediWeaveI18n()
    return _i18n_instance

def set_language(lang_code: str):
    """Set current language globally"""
    get_i18n().load_language(lang_code)

def _(key: str, **kwargs) -> str:
    """Shorthand for translation - use like: _("form.age")"""
    return get_i18n().t(key, **kwargs)

def term(medical_term: str, lang_code: Optional[str] = None) -> str:
    """Shorthand for medical term translation"""
    return get_i18n().term(medical_term, lang_code)
