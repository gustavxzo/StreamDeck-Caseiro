# Stream Deco - boot.py
# Liga a segunda porta serial (usb_cdc.data), usada pelo Deej para ler os knobs.
# Depois de salvar este arquivo, desligue e ligue o Pico de novo.
import usb_cdc

usb_cdc.enable(console=True, data=True)
