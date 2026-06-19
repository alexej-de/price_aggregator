import pytest
from price_aggregator.normalizer import DataNormalizer

def test_sku_normalization():
    assert DataNormalizer.clean_sku("  a123-B  ") == "A123-B"
    assert DataNormalizer.clean_sku(None) is None

def test_price_normalization():
    assert DataNormalizer.clean_price("1 250,50") == 1250.50
    assert DataNormalizer.clean_price("-100") is None
    assert DataNormalizer.clean_price("текст") is None
