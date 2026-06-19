from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class Offer(BaseModel):
    """Ценовое предложение от конкретного поставщика."""
    supplier_id: str = Field(..., description="Поставщик (название или ID)")
    original_sku: str = Field(..., description="Оригинальный артикул")
    original_name: str = Field(..., description="Оригинальное название")
    price: float = Field(..., gt=0, description="Цена")

class UnifiedProduct(BaseModel):
    """Нормализованный товар."""
    sku: str = Field(..., description="Единый (эталонный) Артикул")
    name: str = Field(..., description="Единое Наименование")
    offers: List[Offer] = Field(default_factory=list, description="Список связанных Offer")

    def get_cheapest_offer(self) -> Optional[Offer]:
        """Поиск предложения с минимальной стоимостью."""
        if not self.offers:
            return None
        return min(self.offers, key=lambda x: x.price)

class Catalog(BaseModel):
    """Сводный каталог."""
    products: Dict[str, UnifiedProduct] = Field(default_factory=dict, description="Реестр всех UnifiedProduct")

    def add_offer(self, sku: str, name: str, offer: Offer) -> None:
        """Инкапсулирует логику добавления новых предложений."""
        if sku not in self.products:
            self.products[sku] = UnifiedProduct(sku=sku, name=name)
        self.products[sku].offers.append(offer)

    def get_min_price_selection(self) -> List[dict]:
        """Формирование выборки товаров с минимальной стоимостью."""
        selection = []
        for sku, product in self.products.items():
            cheapest = product.get_cheapest_offer()
            if cheapest:
                selection.append({
                    "sku": product.sku,
                    "name": product.name,
                    "price": cheapest.price,
                    "supplier_id": cheapest.supplier_id,
                    "original_sku": cheapest.original_sku,
                    "original_name": cheapest.original_name
                })
        return selection
