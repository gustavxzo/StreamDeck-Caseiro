# oled_soft.py - OLED por I2C feito em software, com PULL-UP INTERNO do RP2040.
# Nao precisa de resistor externo. Mande o console inteiro, mesmo se der erro.
# Ligacao: SDA = GP4 (a6), SCL = GP5 (a7), VDD = 3V3 (h5), GND (a8).

import time
import board
import digitalio

SDA = board.GP4
SCL = board.GP5
ADDR = 0x3C
UP = digitalio.Pull.UP

FONT_CHARS = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789%/:-.?"
FONT = bytes.fromhex("00000000007e0909097e7f494949363e414141227f4141413e7f494949417f090909013e4149493a7f0808087f00417f41002040413f017f081422417f404040407f020c027f7f0204087f3e4141413e7f090909063e4151215e7f09192946464949493101017f01013f4040403f1f2040201f7f2018207f6314081463030478040361514945433e5149453e00427f4000426151494622414949361814127f1027454545393e4949493001710905033649494936064949493e631308646360100804030000360000080808080800606000000201510906")


class SoftI2C:
    """I2C por software. Nivel baixo = pino em saida 0. Nivel alto = entrada com pull-up."""

    def __init__(self, scl, sda):
        self.scl = digitalio.DigitalInOut(scl)
        self.sda = digitalio.DigitalInOut(sda)
        self._hi(self.scl)
        self._hi(self.sda)

    def deinit(self):
        self.scl.deinit()
        self.sda.deinit()

    @staticmethod
    def _hi(p):
        p.switch_to_input(pull=UP)

    @staticmethod
    def _lo(p):
        p.switch_to_output(value=False)

    def _scl_hi(self):
        self._hi(self.scl)
        t0 = time.monotonic_ns()
        while not self.scl.value:
            if time.monotonic_ns() - t0 > 3000000:
                raise OSError("SCL nao subiu (preso em baixo)")

    def _start(self):
        self._hi(self.sda)
        self._scl_hi()
        self._lo(self.sda)
        self._lo(self.scl)

    def _stop(self):
        self._lo(self.sda)
        self._scl_hi()
        self._hi(self.sda)

    def _byte(self, b):
        for i in range(7, -1, -1):
            if (b >> i) & 1:
                self._hi(self.sda)
            else:
                self._lo(self.sda)
            self._scl_hi()
            self._lo(self.scl)
        self._hi(self.sda)                 # solta o SDA para o OLED responder
        self._scl_hi()
        ack = not self.sda.value
        self._lo(self.scl)
        return ack

    def writeto(self, addr, data):
        self._start()
        try:
            if not self._byte(addr << 1):
                raise OSError("sem resposta do endereco 0x%02x" % addr)
            for b in data:
                if not self._byte(b):
                    raise OSError("OLED nao aceitou um byte")
        finally:
            self._stop()


def subida(nome, pino):
    d = digitalio.DigitalInOut(pino)
    d.switch_to_output(value=False)
    time.sleep(0.02)
    d.switch_to_input(pull=UP)
    t0 = time.monotonic_ns()
    while not d.value and time.monotonic_ns() - t0 < 5000000:
        pass
    us = (time.monotonic_ns() - t0) // 1000
    d.deinit()
    print("  subida", nome, "com pull-up interno (us):", us)


def draw(buf, s, x, page):
    pos = page * 128 + x
    for ch in s.upper():
        i = FONT_CHARS.find(ch)
        if i < 0:
            i = 0
        buf[pos:pos + 5] = FONT[i * 5:i * 5 + 5]
        pos += 6


def cmd(i2c, *cs):
    for c in cs:
        i2c.writeto(ADDR, bytes((0x80, c)))


print("1) subida dos fios com pull-up interno (esperado: poucos us)")
subida("SDA", SDA)
subida("SCL", SCL)

i2c = None
try:
    i2c = SoftI2C(SCL, SDA)
    print("2) procurando o OLED em 0x%02x" % ADDR)
    i2c.writeto(ADDR, b"")
    print("   respondeu!")
    cmd(i2c, 0xAE, 0x20, 0x00, 0x40, 0xA1, 0xA8, 0x3F, 0xC8, 0xD3, 0x00,
        0xDA, 0x12, 0xD5, 0x80, 0xD9, 0xF1, 0xDB, 0x30, 0x81, 0xCF,
        0xA4, 0xA6, 0x8D, 0x14, 0xAF)
    print("   init OK")
    buf = bytearray(1024)
    for i in range(128):
        buf[i] = 0x01
        buf[7 * 128 + i] = 0x80
    draw(buf, "STREAM DECO", 20, 2)
    draw(buf, "OLED OK", 38, 4)
    cmd(i2c, 0x21, 0, 127, 0x22, 0, 7)
    t0 = time.monotonic()
    for i in range(0, 1024, 32):
        i2c.writeto(ADDR, b"\x40" + bytes(buf[i:i + 32]))
    print("   tela enviada em %.2f s" % (time.monotonic() - t0))
    print("RESULTADO: OLED funcionou")
except Exception as e:
    print("FALHOU:", type(e).__name__, e)
    print("RESULTADO: nao funcionou. Mande este texto inteiro.")
finally:
    if i2c is not None:
        i2c.deinit()
