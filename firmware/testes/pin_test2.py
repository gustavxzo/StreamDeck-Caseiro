# pin_test2.py - testa UM pino por vez. Troque a linha PINO abaixo e rode de novo.
# Use SEM resistores e SEM nenhum cabo do OLED. Se o Pico sumir, o pino esta danificado.
import time
import board
import digitalio

PINO = "GP22"        # tente na ordem: GP22, GP5, GP4

d = digitalio.DigitalInOut(getattr(board, PINO))
d.switch_to_input()
time.sleep(0.01)
print(PINO, "parado:", d.value)
d.switch_to_output(value=False)
time.sleep(0.3)
d.switch_to_input()
time.sleep(0.01)
print(PINO, "depois de soltar:", d.value)
d.deinit()
print("OK:", PINO, "aguentou")
