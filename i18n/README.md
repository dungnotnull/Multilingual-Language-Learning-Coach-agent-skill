# Localization (i18n) System

## Overview

This localization system provides full multilingual support for the Multilingual Language Tutor application across 8 languages: English, Japanese, Chinese (Mandarin), Korean, Vietnamese, Russian, French, and Thai.

## Directory Structure

```
i18n/
├── en/
│   ├── common.json       # UI strings, navigation, forms, messages
│   ├── lessons.json      # Lesson-specific content and activities
│   ├── errors.json       # Error messages and troubleshooting
│   └── assessments.json  # Assessment instructions and feedback
├── jp/                   # Japanese translations
├── cn/                   # Chinese translations
├── kr/                   # Korean translations
├── vn/                   # Vietnamese translations
├── ru/                   # Russian translations
├── fr/                   # French translations
├── th/                   # Thai translations
└── README.md            # This file
```

## Supported Languages

| Code | Language | Script | RTL |
|------|----------|--------|-----|
| EN | English | Latin | No |
| JP | Japanese | Kanji/Kana | No |
| CN | Chinese (Mandarin) | Hanzi | No |
| KR | Korean | Hangul | No |
| VN | Vietnamese | Latin | No |
| RU | Russian | Cyrillic | No |
| FR | French | Latin | No |
| TH | Thai | Thai | No |

## Usage

### Python Implementation

```python
import json
from pathlib import Path
from typing import Dict, Any

class LocalizationManager:
    """Manages localization and translations for the application."""
    
    SUPPORTED_LANGUAGES = ['EN', 'JP', 'CN', 'KR', 'VN', 'RU', 'FR', 'TH']
    DEFAULT_LANGUAGE = 'EN'
    
    def __init__(self, i18n_path: str = 'i18n'):
        self.i18n_path = Path(i18n_path)
        self.current_language = self.DEFAULT_LANGUAGE
        self._cache: Dict[str, Dict[str, Any]] = {}
    
    def set_language(self, language_code: str) -> None:
        """Set the current language."""
        if language_code in self.SUPPORTED_LANGUAGES:
            self.current_language = language_code
        else:
            raise ValueError(f"Unsupported language: {language_code}")
    
    def get_language(self) -> str:
        """Get the current language code."""
        return self.current_language
    
    def t(self, key: str, **kwargs) -> str:
        """
        Translate a key using the current language.
        
        Args:
            key: Dot-separated key (e.g., 'navigation.home')
            **kwargs: Variables for string interpolation
        
        Returns:
            Translated string
        """
        keys = key.split('.')
        result = self._get_translation(keys)
        
        if kwargs and isinstance(result, str):
            try:
                return result.format(**kwargs)
            except KeyError:
                return result
        
        return result
    
    def _get_translation(self, keys: list) -> Any:
        """Get translation value by key path."""
        # Try current language first
        value = self._get_from_cache(self.current_language, keys)
        
        # Fall back to default language
        if value is None and self.current_language != self.DEFAULT_LANGUAGE:
            value = self._get_from_cache(self.DEFAULT_LANGUAGE, keys)
        
        # Return key if not found
        return value if value is not None else '.'.join(keys)
    
    def _get_from_cache(self, language: str, keys: list) -> Any:
        """Get value from cache, loading file if necessary."""
        if language not in self._cache:
            self._load_language(language)
        
        value = self._cache.get(language, {})
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None
        
        return value
    
    def _load_language(self, language: str) -> None:
        """Load all translation files for a language."""
        language_cache = {}
        lang_path = self.i18n_path / language.lower()
        
        # Load all JSON files in the language directory
        for json_file in lang_path.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                    language_cache.update(content)
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
        
        self._cache[language] = language_cache
    
    def get_available_languages(self) -> Dict[str, str]:
        """Get dictionary of available languages."""
        return self.t('supported_languages')
    
    def reload(self) -> None:
        """Reload all translations (useful for development)."""
        self._cache.clear()
        for language in self.SUPPORTED_LANGUAGES:
            self._load_language(language)

# Global instance
_i18n = LocalizationManager()

def t(key: str, **kwargs) -> str:
    """Convenience function for translation."""
    return _i18n.t(key, **kwargs)

def set_language(language_code: str) -> None:
    """Set the current language."""
    _i18n.set_language(language_code)

def get_language() -> str:
    """Get the current language code."""
    return _i18n.get_language()
```

### JavaScript/TypeScript Implementation

```typescript
import enCommon from './en/common.json';
import enLessons from './en/lessons.json';
import enErrors from './en/errors.json';
import enAssessments from './en/assessments.json';
// Import other languages...

interface Translations {
  [key: string]: any;
}

class LocalizationManager {
  private static instance: LocalizationManager;
  private currentLanguage: string = 'EN';
  private translations: Map<string, Translations> = new Map();
  
  private constructor() {
    this.loadTranslations('EN', {
      ...enCommon,
      ...enLessons,
      ...enErrors,
      ...enAssessments
    });
    // Load other languages...
  }
  
  static getInstance(): LocalizationManager {
    if (!LocalizationManager.instance) {
      LocalizationManager.instance = new LocalizationManager();
    }
    return LocalizationManager.instance;
  }
  
  setLanguage(languageCode: string): void {
    if (this.translations.has(languageCode)) {
      this.currentLanguage = languageCode;
    } else {
      throw new Error(`Unsupported language: ${languageCode}`);
    }
  }
  
  getLanguage(): string {
    return this.currentLanguage;
  }
  
  t(key: string, params?: Record<string, any>): string {
    const keys = key.split('.');
    let result = this.getTranslation(keys, this.currentLanguage);
    
    // Fall back to English
    if (!result && this.currentLanguage !== 'EN') {
      result = this.getTranslation(keys, 'EN');
    }
    
    // Return key if not found
    if (!result) {
      return key;
    }
    
    // Interpolate parameters
    if (params && typeof result === 'string') {
      return result.replace(/\{\{(\w+)\}\}/g, (match, param) => {
        return params[param] !== undefined ? params[param] : match;
      });
    }
    
    return result;
  }
  
  private getTranslation(keys: string[], language: string): any {
    const translations = this.translations.get(language);
    if (!translations) return null;
    
    let result: any = translations;
    for (const key of keys) {
      if (result && typeof result === 'object' && key in result) {
        result = result[key];
      } else {
        return null;
      }
    }
    
    return result;
  }
  
  private loadTranslations(language: string, data: Translations): void {
    this.translations.set(language, data);
  }
  
  getAvailableLanguages(): Record<string, string> {
    const en = this.translations.get('EN');
    return en?.supported_languages || {};
  }
}

// Global instance
const i18n = LocalizationManager.getInstance();

// Convenience function
export const t = (key: string, params?: Record<string, any>) => i18n.t(key, params);
export const setLanguage = (lang: string) => i18n.setLanguage(lang);
export const getLanguage = () => i18n.getLanguage();
export default i18n;
```

### React Hook

```typescript
import { useState, useEffect } from 'react';
import i18n, { t as translate } from './i18n';

export function useTranslation() {
  const [, setTick] = useState(0);
  const [language, setLanguage] = useState(i18n.getLanguage());
  
  const changeLanguage = (lang: string) => {
    i18n.setLanguage(lang);
    setLanguage(lang);
    setTick(tick => tick + 1); // Force re-render
  };
  
  return {
    t: translate,
    language,
    setLanguage: changeLanguage,
    availableLanguages: i18n.getAvailableLanguages()
  };
}

// Usage in component
function MyComponent() {
  const { t, language, setLanguage } = useTranslation();
  
  return (
    <div>
      <h1>{t('navigation.home')}</h1>
      <p>{t('messages.welcome')}</p>
      <select value={language} onChange={(e) => setLanguage(e.target.value)}>
        {Object.entries(i18n.getAvailableLanguages()).map(([code, name]) => (
          <option key={code} value={code}>{name}</option>
        ))}
      </select>
    </div>
  );
}
```

## Adding New Translations

1. **Add keys to all language files**: When adding new translation keys, add them to all 8 language files to maintain consistency.

2. **Follow the key structure**: Use dot-separated keys that reflect the structure:
   ```
   category.subcategory.item
   examples:
   - navigation.home
   - errors.validation.invalid_format.title
   - lessons.feedback.excellent
   ```

3. **Use interpolation for dynamic content**:
   ```json
   {
     "daily_goal_complete": "Daily study goal reached! {{count}} items completed.",
     "due_today": "{{count}} items due today"
   }
   ```

4. **Maintain consistency**: Keep similar keys across files with consistent naming patterns.

## Translation Guidelines

### Accuracy
- Use native speakers for translations
- Consider cultural context and idioms
- Test with actual users from each language region

### Research Alignment
- Preserve pedagogical terminology (CEFR levels, SRS, comprehensible input)
- Translate research methodology names with explanations
- Maintain accuracy of language learning concepts

### UI Considerations
- Germanic languages (EN, DE, FR) may require 30% more space than source text
- Asian languages (JP, CN, KR, TH, VN) may require less space
- Consider right-to-left support for future language additions
- Test layouts with longest translated strings

### Date, Number, and Currency Formats
- Each locale should use appropriate formats:
  - EN: 08/04/2026, 1,234.56
  - JP: 2026/08/04, 1,234.56
  - CN: 2026-08-04, 1,234.56
  - FR: 04/08/2026, 1 234,56
  - RU: 04.08.2026, 1 234,56

## Testing

1. **Missing keys**: Run tests to ensure all keys exist in all languages
2. **Interpolation**: Test all parameterized strings with various inputs
3. **Layout**: Test UI with longest strings in each language
4. **Context**: Verify translations make sense in their usage context

## Best Practices

1. **Never concatenate strings**: Always use complete sentences for translation
   ```python
   # Bad
   message = t('errors') + ' ' + t('invalid_format')
   
   # Good
   message = t('errors.validation.invalid_format.message')
   ```

2. **Use descriptive keys**: Keys should describe the content, not location
   ```json
   {
     "submit_button": "Submit",  // Good - describes content
     "page1.button1": "Submit"   // Bad - describes location
   }
   ```

3. **Provide context**: Add comments for ambiguous terms
   ```json
   {
     "book": "Reserve",  // Context: booking a lesson
     "_comment": "book as in reserve, not a book you read"
   }
   ```

4. **Keep it current**: Review and update translations with each release

## Contributing Translations

When contributing translations:

1. Test the application in the target language
2. Verify all keys are translated
3. Check for proper interpolation
4. Ensure cultural appropriateness
5. Consider regional variations (e.g., PT-BR vs PT-PT)

## Support

For translation issues or questions:
- Check existing translations for similar patterns
- Consult native speakers
- Review language-specific guidelines
- Test in context before committing
