import pandas as pd
from typing import Optional

class DataNormalizer:
    """Отвечает строго за очистку и стандартизацию данных (SRP)."""

    @staticmethod
    def clean_sku(raw_sku: any) -> Optional[str]:
        """Приведение артикула к единому стандарту."""
        if pd.isna(raw_sku):
            return None
        return str(raw_sku).strip().upper()

    @staticmethod
    def clean_name(raw_name: any) -> Optional[str]:
        """Очистка наименования."""
        if pd.isna(raw_name):
            return None
        return str(raw_name).strip()

    @staticmethod
    def clean_price(raw_price: any) -> Optional[float]:
        """Конвертация строки в валидное число с плавающей точкой."""
        if pd.isna(raw_price):
            return None
        try:
            # Удаление пробелов и замена запятой на точку
            clean_str = str(raw_price).replace(",", ".").replace(" ", "")
            price = float(clean_str)
            return price if price > 0 else None
        except ValueError:
            return None
