# rise_test.py - mede quanto tempo SDA (GP4) e SCL (GP5) levam para voltar a nivel alto
# depois de serem puxados para baixo. Sem I2C, sem resistores externos.
# Ligacao: SDA a6, SCK a7, VDD h5, GND a8 (a mesma de antes). Mande o console inteiro.
import time
import board
import digitalio


def medir(nome, pino):
    d = digitalio.DigitalInOut(pino)
    d.switch_to_input()
    time.sleep(0.01)
    print(nome, "parado:", d.value)
    tempos = []
    for _ in range(5):
        d.switch_to_output(value=False)
        time.sleep(0.05)
        d.switch_to_input()
        t0 = time.monotonic_ns()
        while not d.value and time.monotonic_ns() - t0 < 5000000:
            pass
        tempos.append((time.monotonic_ns() - t0) // 1000)
        time.sleep(0.05)
    d.deinit()
    print(nome, "tempo para subir (us):", tempos, "(5000 = nao subiu em 5 ms)")


medir("SDA GP4", board.GP4)
medir("SCL GP5", board.GP5)
print("FIM")
