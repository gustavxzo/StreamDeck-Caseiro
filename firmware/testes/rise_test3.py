# rise_test3.py - mede a subida de GP4, GP5 e GP22 com o pull-up INTERNO do Pico.
# Normal: poucos microssegundos. 5000 = nao subiu. Mande o console inteiro.
import time
import board
import digitalio


def medir(nome, pino):
    d = digitalio.DigitalInOut(pino)
    tempos = []
    for _ in range(3):
        d.switch_to_output(value=False)
        time.sleep(0.02)
        d.switch_to_input(pull=digitalio.Pull.UP)
        t0 = time.monotonic_ns()
        while not d.value and time.monotonic_ns() - t0 < 5000000:
            pass
        tempos.append((time.monotonic_ns() - t0) // 1000)
    d.deinit()
    print(nome, "subida (us):", tempos)


medir("GP4 (SDA)", board.GP4)
medir("GP5 (SCL)", board.GP5)
medir("GP22 (nada ligado)", board.GP22)
print("FIM")
