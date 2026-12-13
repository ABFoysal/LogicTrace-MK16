import unittest
from Tools.analyzer import *
class Analyzer(unittest.TestCase):
    data=fixture()
    def test_uart(self):
        self.assertEqual([v for i,b,v in uart(self.data)],['0x4F','0x4B'])
    def test_spi(self):
        self.assertEqual([v for i,b,v in spi(self.data)],['0xA5','0x3C'])
    def test_spi_mid_frame(self):
        clipped=self.data[3800:]+self.data[3699:4511]
        values=[v for i,b,v in spi(clipped)]
        self.assertEqual(values,['partial start','0xA5','0x3C'])
    def test_i2c(self):
        self.assertEqual([v for i,b,v in i2c(self.data)],['START','0x90 ACK','0x2D ACK','STOP'])
    def test_pwm(self):self.assertEqual(pulse(self.data),(1000,35))
    def test_packet(self):self.assertEqual(parse(pack(self.data))[0],self.data)
    def test_timeout(self):
        with self.assertRaises(TimeoutError):parse(pack([],status=1))
    def test_dma_error(self):
        with self.assertRaises(IOError):parse(pack([],status=2))
    def test_corrupt(self):
        x=bytearray(pack(self.data));x[120]^=1
        with self.assertRaises(ValueError):parse(x)
    def test_short(self):
        with self.assertRaises(ValueError):parse(pack(b'abc'))
    def test_idle(self):
        self.assertFalse(list(uart(bytes([255])*1000)))
        self.assertIsNone(pulse(bytes(10)))
    def test_framing(self):
        self.assertEqual(next(uart(bytes([1])+bytes(600)))[2],'framing error')
    def test_nack(self):
        data=bytearray(self.data)
        for j in range(4195,4235):data[j]|=32
        self.assertIn('0x90 NACK',[v for i,b,v in i2c(data)])
if __name__=='__main__':unittest.main()
