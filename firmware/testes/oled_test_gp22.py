# oled_test.py - ETAPA 3: teste ISOLADO do OLED (nao mexe em teclas nem knobs)
# Salve no Pico com este nome (nao como code.py). No Thonny: STOP, abra o arquivo, F5.
# Ele testa em ordem e imprime o que achou. Me mande tudo que aparecer no console.
#
# Ligacao: SDA = GP4 (pino 6), SCL = GP22 (pino 29), VDD = 3V3(OUT), GND = GND.
# GP22 so funciona por software (bitbangio); o GP5 ficou de fora.

import time
import board
import busio
import bitbangio
import digitalio

SDA = board.GP4
SCL = board.GP22
ADDR = 0x3C

FONT_CHARS = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789%/:-.?"
FONT = bytes.fromhex("00000000007e0909097e7f494949363e414141227f4141413e7f494949417f090909013e4149493a7f0808087f00417f41002040413f017f081422417f404040407f020c027f7f0204087f3e4141413e7f090909063e4151215e7f09192946464949493101017f01013f4040403f1f2040201f7f2018207f6314081463030478040361514945433e5149453e00427f4000426151494622414949361814127f1027454545393e4949493001710905033649494936064949493e631308646360100804030000360000080808080800606000000201510906")


def levels():
    """Nivel de cada fio SEM nenhum I2C ligado. O normal e (True, True)."""
    a = digitalio.DigitalInOut(SDA)
    b = digitalio.DigitalInOut(SCL)
    a.switch_to_input()
    b.switch_to_input()
    time.sleep(0.01)
    r = (a.value, b.value)
    a.deinit()
    b.deinit()
    return r


def recover():
    """Se o OLED travou o SDA em baixo, 9 pulsos no SCL soltam ele."""
    a = digitalio.DigitalInOut(SDA)
    b = digitalio.DigitalInOut(SCL)
    a.switch_to_input()
    b.switch_to_input()
    for _ in range(9):
        b.switch_to_output(value=False)
        time.sleep(0.0001)
        b.switch_to_input()
        time.sleep(0.0001)
    a.switch_to_output(value=False)      # STOP: SDA sobe com SCL alto
    time.sleep(0.0001)
    a.switch_to_input()
    time.sleep(0.001)
    a.deinit()
    b.deinit()


def open_bus(kind):
    if kind == "busio":
        return busio.I2C(SCL, SDA, frequency=100000)
    return bitbangio.I2C(SCL, SDA, frequency=100000)


def wr(i2c, data, tries=4):
    last = None
    for _ in range(tries):
        while not i2c.try_lock():
            pass
        try:
            i2c.writeto(ADDR, data)
            return
        except Exception as e:
            last = e
            time.sleep(0.02)
        finally:
            i2c.unlock()
    raise last


def cmd(i2c, *cs):
    for c in cs:
        wr(i2c, bytes((0x80, c)))


def draw(buf, s, x, page):
    pos = page * 128 + x
    for ch in s.upper():
        i = FONT_CHARS.find(ch)
        if i < 0:
            i = 0
        buf[pos:pos + 5] = FONT[i * 5:i * 5 + 5]
        pos += 6


def show_screen(i2c):
    cmd(i2c, 0xAE, 0x20, 0x00, 0x40, 0xA1, 0xA8, 0x3F, 0xC8, 0xD3, 0x00,
        0xDA, 0x12, 0xD5, 0x80, 0xD9, 0xF1, 0xDB, 0x30, 0x81, 0xCF,
        0xA4, 0xA6, 0x8D, 0x14, 0xAF)
    print("  init OK")
    buf = bytearray(1024)
    for i in range(128):
        buf[i] = 0x01
        buf[7 * 128 + i] = 0x80
    draw(buf, "STREAM DECO", 20, 2)
    draw(buf, "OLED OK", 38, 4)
    cmd(i2c, 0x21, 0, 127, 0x22, 0, 7)
    for i in range(0, 1024, 16):
        wr(i2c, b"\x40" + bytes(buf[i:i + 16]))
    print("  tela enviada")


print("1) niveis dos fios sem I2C (esperado True, True):", levels())
if levels() != (True, True):
    print("   fio em baixo, tentando destravar...")
    recover()
    print("   depois de destravar:", levels())

ok = False
for kind in ("bitbangio",):
    print("2) tentando", kind)
    i2c = None
    try:
        i2c = open_bus(kind)
        while not i2c.try_lock():
            pass
        try:
            found = [hex(a) for a in i2c.scan()]
        finally:
            i2c.unlock()
        print("  scan:", found)
        show_screen(i2c)
        ok = True
    except Exception as e:
        print("  FALHOU:", type(e).__name__, e)
    finally:
        if i2c is not None:
            try:
                i2c.deinit()       # sempre solta os pinos
            except Exception:
                pass
    if ok:
        print("RESULTADO: OLED funcionou com", kind)
        break
    recover()
    time.sleep(0.5)

if not ok:
    print("RESULTADO: nao funcionou. Mande este texto inteiro.")
