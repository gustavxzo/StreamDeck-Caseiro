# Stream Deco - code.py  (ETAPA 2: 20 teclas + 3 knobs para o Deej, sem OLED)
# CircuitPython 10.3.2, Raspberry Pi Pico (RP2040).
# Precisa de: boot.py (ja esta no Pico) e a pasta adafruit_hid em lib.
#
# TECLAS: um lado do switch no GPIO, o outro no GND (pull-up interno).
#   Ordem (linha de tras para a da frente, da esquerda para a direita):
#     linha 1 (tras):   GP0  GP1  GP2  GP3  GP6
#     linha 2:          GP7  GP8  GP9  GP10 GP11
#     linha 3:          GP12 GP13 GP14 GP15 GP16
#     linha 4 (frente): GP17 GP18 GP19 GP20 GP21   (GP21 = tecla de modo)
#
# KNOBS (potenciometros): pino do meio no GPIO, um lado no 3V3(OUT), o outro no GND.
#   Knob 1 = GP26 (pino 31)   Knob 2 = GP27 (pino 32)   Knob 3 = GP28 (pino 34)
#   Os valores vao pela 2a porta serial (usb_cdc.data) no formato do Deej: "512|300|1023"
#
# COMO TESTAR SEM OS SWITCHES: ligue um fio ao GND e encoste a outra ponta no
# GPIO da tecla. O console (Thonny) mostra qual tecla foi, e o LED da placa acende
# enquanto a tecla esta "apertada".

import time
import board
import digitalio
import keypad
import usb_hid
import usb_cdc
import analogio
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode

# ------------------------------------------------------------------ CONFIG
# True  = modo de teste: cada tecla DIGITA um texto (ex.: "k07 "), sem mandar atalhos.
#         Abra o Bloco de Notas para ver. Seguro para testar fios soltos.
# False = modo real: cada tecla manda o atalho (Ctrl+Alt+F13 etc.), play/pause, print...
TEST_TEXT = True

KEY_GPIO = [0, 1, 2, 3, 6,
            7, 8, 9, 10, 11,
            12, 13, 14, 15, 16,
            17, 18, 19, 20, 21]
DEBUG = True             # imprime as teclas no console

# Knobs (Deej)
KNOB_GPIO = [26, 27, 28]
KNOB_INVERT = False      # True se girar para a direita DIMINUIR o volume (fios trocados)
KNOB_PRINT = True        # imprime os valores no console (Thonny) quando mudam
KNOB_PERIOD = 0.02       # le os knobs a cada 20 ms
KNOB_DEADBAND = 3        # so manda de novo se algum valor mudar mais que isso (escala 0-1023)
KNOB_HEARTBEAT = 0.5     # manda de qualquer jeito a cada 0,5 s (o Deej recupera se perder uma linha)

# ------------------------------------------------------------------ ATALHOS
# 20 botoes precisam de atalhos diferentes: modificadores + F13..F24
F = [Keycode.F13, Keycode.F14, Keycode.F15, Keycode.F16, Keycode.F17, Keycode.F18,
     Keycode.F19, Keycode.F20, Keycode.F21, Keycode.F22, Keycode.F23, Keycode.F24]
CA = (Keycode.CONTROL, Keycode.ALT)                       # OBS
CAS = (Keycode.CONTROL, Keycode.ALT, Keycode.SHIFT)       # Discord e extras
CS = (Keycode.CONTROL, Keycode.SHIFT)                     # sons 1 a 12
AS = (Keycode.ALT, Keycode.SHIFT)                         # sons 13 e 14


def tap(mods, n):
    return ("combo", mods + (F[n],), False)


def hold(mods, n):
    return ("combo", mods + (F[n],), True)


MODE = ("mode",)

DISCORD_ROW = [
    tap(CAS, 0),    # mutar microfone       Ctrl+Alt+Shift+F13
    tap(CAS, 1),    # ensurdecer            Ctrl+Alt+Shift+F14
    hold(CAS, 2),   # push-to-talk          Ctrl+Alt+Shift+F15 (vale enquanto segura)
    tap(CAS, 3),    # soundboard do Discord Ctrl+Alt+Shift+F16
    tap(CAS, 4),    # silenciar amigo       Ctrl+Alt+Shift+F17
]

MAIN = [
    tap(CA, 0), tap(CA, 1), tap(CA, 2), tap(CA, 3), tap(CA, 4),    # OBS: cenas 1 a 5
    tap(CA, 5), tap(CA, 6), tap(CA, 7), tap(CA, 8), tap(CA, 9),    # OBS: live, gravar, clipe, mutar mic, mutar jogo
] + DISCORD_ROW + [
    ("key", Keycode.PRINT_SCREEN),                                  # print da tela
    ("media", ConsumerControlCode.PLAY_PAUSE),                      # play/pause
    ("media", ConsumerControlCode.SCAN_NEXT_TRACK),                 # proxima musica
    tap(CAS, 5),                                                    # abrir chat
    MODE,                                                           # troca para o soundboard
]

# Soundboard: as linhas 1, 2 e 4 teclas da linha 4 viram sons. A linha do Discord fica igual.
SOUND = [tap(CS, n) for n in range(10)] + DISCORD_ROW + [
    tap(CS, 10), tap(CS, 11), tap(AS, 0), tap(AS, 1),
    MODE,
]

LAYERS = (MAIN, SOUND)
LAYER_NAMES = ("principal", "soundboard")

# ------------------------------------------------------------------ SETUP
kbd = Keyboard(usb_hid.devices)
layout = KeyboardLayoutUS(kbd)
cc = ConsumerControl(usb_hid.devices)

keys = keypad.Keys([getattr(board, "GP%d" % n) for n in KEY_GPIO],
                   value_when_pressed=False, pull=True)

led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

knobs = [analogio.AnalogIn(getattr(board, "GP%d" % n)) for n in KNOB_GPIO]
knob_smooth = [k.value / 64 for k in knobs]      # media suavizada, escala 0-1023
knob_sent = [-100] * len(knobs)
knob_last_read = 0.0
knob_last_sent = 0.0

serial = usb_cdc.data                           # None se o boot.py nao ativou a 2a porta
if serial is not None:
    serial.write_timeout = 0                    # nunca trava se o PC nao estiver lendo

layer = 0
pressed = {}          # tecla -> acao disparada (para soltar certo, mesmo se o modo mudar)

print("Stream Deco etapa 2 pronta. Modo de teste (digita texto):", TEST_TEXT)
if serial is None:
    print("AVISO: usb_cdc.data desligada. Confira o boot.py e reinicie o Pico.")


# ------------------------------------------------------------------ FUNCOES
def do_press(k, action):
    if TEST_TEXT:
        if action[0] == "mode":
            layout.write("MODO %s " % LAYER_NAMES[layer])
        else:
            layout.write("k%02d " % k)
        return
    kind = action[0]
    if kind == "combo":
        kbd.press(*action[1])
        if not action[2]:                 # atalho normal: aperta e solta
            time.sleep(0.02)
            kbd.release_all()
    elif kind == "key":
        kbd.press(action[1])
        time.sleep(0.02)
        kbd.release_all()
    elif kind == "media":
        cc.send(action[1])


def do_release(action):
    if not TEST_TEXT and action[0] == "combo" and action[2]:
        kbd.release(*action[1])


def read_knobs(now):
    """Le os knobs (com suavizacao) e manda 'a|b|c' para o Deej quando muda."""
    global knob_last_read, knob_last_sent
    if now - knob_last_read < KNOB_PERIOD:
        return
    knob_last_read = now
    vals = []
    for i, k in enumerate(knobs):
        knob_smooth[i] += (k.value / 64 - knob_smooth[i]) * 0.25      # tira o ruido
        v = int(knob_smooth[i] + 0.5)
        v = max(0, min(1023, v))
        vals.append(1023 - v if KNOB_INVERT else v)
    changed = any(abs(vals[i] - knob_sent[i]) > KNOB_DEADBAND for i in range(len(vals)))
    if not changed and now - knob_last_sent < KNOB_HEARTBEAT:
        return
    knob_last_sent = now
    if changed and KNOB_PRINT:
        print("knobs", vals)
    knob_sent[:] = vals
    if serial is not None and serial.connected:
        try:
            serial.write(("|".join(str(v) for v in vals) + "\n").encode())
        except Exception as e:
            print("erro serial:", e)


# ------------------------------------------------------------------ LOOP
while True:
    event = keys.events.get()
    while event:
        k = event.key_number
        if event.pressed:
            action = LAYERS[layer][k]
            pressed[k] = action
            if action[0] == "mode":
                layer = 1 - layer
            if DEBUG:
                print("tecla %d (GP%d) linha %d coluna %d modo %s" % (
                    k, KEY_GPIO[k], k // 5 + 1, k % 5 + 1, LAYER_NAMES[layer]))
            try:
                do_press(k, action)
            except Exception as e:        # erro de USB nunca derruba o deck
                print("erro ao enviar:", e)
        else:
            action = pressed.pop(k, None)
            if action is not None:
                try:
                    do_release(action)
                except Exception as e:
                    print("erro ao soltar:", e)
        led.value = len(pressed) > 0
        event = keys.events.get()
    read_knobs(time.monotonic())
    time.sleep(0.002)
