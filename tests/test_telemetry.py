from random import Random
import pytest
from src.channel_model import bits, burst, independent, mask_at
from src.linear_codes import parity, CRC3, HAMMING, GRID
from src.reference import encode, expected
from src.telemetry_system import telemetry
from experiments.common import observations


@pytest.mark.parametrize("code", [parity(4),CRC3,HAMMING,GRID])
def test_single_bit_and_clean(code):
    data = "1011"
    for pos in range(-1,code.length):
        mask = "0"*code.length if pos < 0 else mask_at(code.length,pos)
        tx, rx, syn = expected(code.name,data,mask)
        assert observations([telemetry(code,data,mask)])[0] == tx+rx+syn
        assert ("1" in syn) == (pos >= 0)


def test_examples():
    assert encode("parity","1011") == "10111"
    assert encode("crc3","1011") == "1011000"
    assert encode("hamming74","1000") == "1000110"
    assert encode("grid2x2","1000") == "10001010"


def test_channel_patterns():
    assert burst(5,1,3) == "01110"
    assert independent(5,0,Random(0)) == "00000"
    assert independent(5,1,Random(0)) == "11111"
    assert independent(8,.4,Random(42)) == independent(8,.4,Random(42))


@pytest.mark.parametrize("fn", [lambda:bits("10x"),lambda:bits("1",4),
    lambda:burst(5,4,2),lambda:burst(5,2,0),lambda:mask_at(5,-1),
    lambda:independent(2,2,Random()),lambda:telemetry(parity(4),"001","00000")])
def test_invalid(fn):
    with pytest.raises(ValueError):
        fn()
