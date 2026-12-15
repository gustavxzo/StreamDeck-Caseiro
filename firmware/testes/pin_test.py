# pin_test.py - puxa SDA (GP4) e SCL (GP22) para baixo por 0,3 s, um de cada vez.
# Serve so para descobrir qual peca derruba o USB. Mande o que aparecer no console.
import time
import board
import digitalio


def pulse(nome, pino):
    print("testando", nome, "...")
    d = digitalio.DigitalInOut(pino)
    d.switch_to_input()
    time.sleep(0.01)
    print("  parado:", d.value)
    d.switch_to_output(value=False)
    time.sleep(0.3)
    d.switch_to_input()
    time.sleep(0.01)
    print("  depois de soltar:", d.value)
    d.deinit()


pulse("SDA GP4", board.GP4)
pulse("SCL GP22", board.GP22)
print("FIM: o Pico aguentou os dois")
