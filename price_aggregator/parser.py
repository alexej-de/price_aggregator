import pathlib
import pandas as pd
from typing import List, Dict
from price_aggregator.models import Offer
from price_aggregator.normalizer import DataNormalizer


def parse_price_list(file_path: pathlib.Path, supplier_id: str, mapping: Dict[str, str]) -> List[Offer]:
    """Чтение прайс-листов (XLSX, ODS, CSV) без логики глубокой очистки."""
    ext = file_path.suffix.lower()

    if ext == '.csv':
        df = pd.read_csv(file_path, dtype=str)
    elif ext == '.xlsx':
        df = pd.read_excel(file_path, engine='openpyxl', dtype=str)
    elif ext == '.ods':
        df = pd.read_excel(file_path, engine='odf', dtype=str)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

    offers = []
    for _, row in df.iterrows():
        # Извлечение по маппингу
        sku = DataNormalizer.clean_sku(row.get(mapping["sku_col"]))
        name = DataNormalizer.clean_name(row.get(mapping["name_col"]))
        price = DataNormalizer.clean_price(row.get(mapping["price_col"]))

        # Фильтрация некорректных записей на этапе создания бизнес-объекта
        if not sku or not name or not price:
            continue

        offers.append(Offer(
            supplier_id=supplier_id,
            original_sku=sku,
            original_name=name,
            price=price
        ))
    return offers
