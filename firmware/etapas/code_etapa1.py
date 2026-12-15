# Stream Deco - code.py  (ETAPA 1: so as 20 teclas, sem OLED e sem knobs)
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
# COMO TESTAR SEM OS SWITCHES: ligue um fio ao GND e encoste a outra ponta no
# GPIO da tecla. O console (Thonny) mostra qual tecla foi, e o LED da placa acende
# enquanto a tecla esta "apertada".

import time
import board
import digitalio
import keypad
import usb_hid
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

layer = 0
pressed = {}          # tecla -> acao disparada (para soltar certo, mesmo se o modo mudar)

print("Stream Deco etapa 1 pronta. Modo de teste (digita texto):", TEST_TEXT)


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
    time.sleep(0.002)
