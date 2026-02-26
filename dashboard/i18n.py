import json
import os

class I18n:
    _instance = None
    _data = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(I18n, cls).__new__(cls)
            cls._instance._load_translations()
        return cls._instance

    def _load_translations(self):
        # Try to find en.json in the expected location
        possible_paths = [
            os.path.join(os.path.dirname(__file__), "..", "src", "locales", "en.json"),
            os.path.join(os.path.dirname(__file__), "locales", "en.json"), # fallback if moved
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        self._data = json.load(f)
                    print(f"Loaded translations from {path}")
                    return
                except Exception as e:
                    print(f"Error loading translations: {e}")
        
        print("Warning: Could not load translations, using fallback mode.")

    def t(self, key, default=None, **kwargs):
        parts = key.split('.')
        val = self._data
        for part in parts:
            if isinstance(val, dict) and part in val:
                val = val[part]
            else:
                return default if default is not None else key
        
        if isinstance(val, str):
            for k, v in kwargs.items():
                val = val.replace(f"{{{{{k}}}}}", str(v))
            return val
        
        return default if default is not None else key

# Global instance
i18n = I18n()
t = i18n.t
