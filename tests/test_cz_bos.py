import pytest

from seiaic_techlab import _cz

BOS = '{\n\t"loop": {"stations": ["master"]},\n\t"versioning": {\n\t\t"numbers":[0,1,0],\n\t\t"tagPrefix": "v"\n\t}\n}\n'


def test_numbers_of():
    assert _cz.numbers_of(BOS) == [0, 1, 0]
    with pytest.raises(ValueError):
        _cz.numbers_of('{"versioning": {"numbers": [0, 1]}}')
    with pytest.raises(ValueError):
        _cz.numbers_of('{"versioning": {}}')


def test_with_numbers_keeps_the_rest():
    out = _cz.with_numbers(BOS, "0.2.0")
    assert _cz.numbers_of(out) == [0, 2, 0]
    assert out == BOS.replace('"numbers":[0,1,0]', '"numbers":[0, 2, 0]')


def test_with_numbers_refuses_prereleases():
    with pytest.raises(ValueError):
        _cz.with_numbers(BOS, "0.2.0-a0")
