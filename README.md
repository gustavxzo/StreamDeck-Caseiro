# Stream Deco

Stream deck / mixer caseiro para jogos (Discord) e lives (OBS), feito com um **Raspberry Pi Pico (RP2040)** e **CircuitPython**.

- **20 teclas** que funcionam como um teclado USB comum (plug and play, sem driver).
- **3 knobs** de volume que controlam o áudio do Windows por app, através do [Deej](https://github.com/omriharel/deej).
- **2 modos** (principal e soundboard), com a linha do Discord fixa nos dois.
- **Case impresso em 3D** no estilo Stream Deck + (cunha inclinada), modelado em OpenSCAD.
- OLED 0,96" previsto (ver [Problemas encontrados](#problemas-encontrados-e-como-foram-resolvidos)).

> **Status:** em desenvolvimento. Teclas + knobs funcionando no Pico (etapa 2). OLED em espera por um módulo novo. Case modelado, ainda não impresso.

---

## Estrutura do repositório

```
stream-deco/
├── README.md
├── firmware/
│   ├── boot.py          # ativa a 2ª porta serial (usada pelo Deej)
│   ├── code.py          # versão atual: teclas (HID) + knobs (Deej) — etapa 2
│   ├── etapas/          # histórico: code.py de cada etapa
│   │   ├── code_etapa1.py
│   │   └── code_etapa2.py
│   └── testes/          # scripts de diagnóstico do OLED / I2C
│       ├── oled_test.py
│       ├── oled_test_gp22.py
│       ├── pin_test.py
│       ├── pin_test2.py
│       ├── rise_test.py
│       ├── rise_test3.py
│       └── oled_soft.py
├── case/
│   ├── stream_deco_case_v2.scad      # case completo (base + placa)
│   └── stream_deco_test_plate.scad   # placa de teste de furos (~7 g)
└── pc/
    └── deej/config.yaml # configuração do Deej
```

---

## Hardware

| Peça | Observação |
|---|---|
| Raspberry Pi Pico (RP2040), USB-C | Veio sem pinos; pinos soldados à mão |
| 20 switches Outemu Brown + keycaps | Ligados direto nos GPIOs, sem matriz e sem diodos |
| 3 potenciômetros 10 kΩ + knobs | Rosca 7 mm, eixo estriado 6 mm |
| OLED 0,96" SSD1306 I2C (0x3C) | Opcional |
| Cabos jumper, protoboard 830 furos | Para os testes de bancada |

### Pinagem

**Teclas** — um lado do switch no GPIO, o outro no GND (pull-up interno do Pico):

```
linha 1 (trás):   GP0  GP1  GP2  GP3  GP6
linha 2:          GP7  GP8  GP9  GP10 GP11
linha 3:          GP12 GP13 GP14 GP15 GP16
linha 4 (frente): GP17 GP18 GP19 GP20 GP21   (GP21 = tecla de modo)
```

**Knobs** — pino do meio no GPIO, pontas em 3V3(OUT) e GND:
`Knob 1 = GP26` · `Knob 2 = GP27` · `Knob 3 = GP28`

**OLED** — `SDA = GP4`, `SCL = GP5`, `VDD = 3V3(OUT)` (pino 36, **não** o 3V3_EN do pino 37), `GND`.
⚠️ A placa do OLED usada tem a ordem **VDD, GND, SCK, SDA** (diferente da mais comum GND, VDD).

**GP22** fica livre, reservado para LEDs WS2812B no futuro.

> GP4 e GP5 ficaram reservados para o I2C, por isso a linha 1 pula de GP3 para GP6.

---

## Atalhos

Cada tecla manda uma combinação com **F13 a F24** (teclas que nenhum teclado comum tem), então não há conflito com atalhos de jogos ou do sistema. Basta configurar esses atalhos no OBS / Discord / soundboard.

**Modo principal**

| Linha | Função | Atalho |
|---|---|---|
| 1 | OBS: cenas 1 a 5 | Ctrl+Alt+F13 … F17 |
| 2 | OBS: Live · Gravar · Clipe · Mutar mic · Mutar jogo | Ctrl+Alt+F18 … F22 |
| 3 | Discord: Mutar · Ensurdecer · Push-to-talk (segura) · Soundboard · Silenciar amigo | Ctrl+Alt+Shift+F13 … F17 |
| 4 | Print · Play/Pause · Próxima música · Abrir chat · **MODO** | PrtSc · teclas de mídia · Ctrl+Alt+Shift+F18 · — |

**Modo soundboard:** as linhas 1 e 2 e as 4 primeiras teclas da linha 4 viram 14 sons
(sons 1–12: `Ctrl+Shift+F13…F24`; sons 13–14: `Alt+Shift+F13/F14`). A linha do Discord continua igual.

**Knobs:** 1 = Discord · 2 = app em foco (jogo) · 3 = microfone.

---

## Instalação do firmware

1. Instale o **CircuitPython 10.x** no Pico (segure BOOTSEL ao conectar e arraste o `.uf2`).
2. Do *CircuitPython Library Bundle* 10.x, copie **só a pasta `adafruit_hid`** para `lib/` no Pico.
3. Copie `firmware/boot.py` e `firmware/code.py` para a raiz do Pico.
4. **Desconecte e conecte o Pico de novo** (o `boot.py` só vale depois de um reset completo).

No `code.py`:

- `TEST_TEXT = True` → cada tecla **digita um texto** (`k07 `) em vez de mandar atalhos. Seguro para testar fios soltos com o Bloco de Notas aberto.
- `TEST_TEXT = False` → modo real, manda os atalhos.
- `KNOB_INVERT = True` se girar o knob para a direita diminuir o volume.

O LED da placa acende enquanto uma tecla está apertada, e o console (Thonny) mostra `tecla N (GPxx) linha L coluna C modo ...`.

## Software no PC (Windows)

- **Deej** (0.9.10): `deej.exe` + `pc/deej/config.yaml` na mesma pasta. Em `com_port`, use a porta COM do Pico que **não** é o console.
- **OBS Studio**, **Discord**: configurar os atalhos da tabela acima.
- **VB-Cable** (instalar como administrador e reiniciar) + **EXP Soundboard** (plano B: Resanance), para os sons irem para o Discord.

---

## Case (impressão 3D)

Feito em [OpenSCAD](https://openscad.org): abra o `.scad`, escolha a peça em `part` (`"base"` ou `"plate"`), F6 e *File > Export > STL*.

- Cunha inclinada a 15°, 120 × 126 mm no chão, 16 mm na frente e ~50 mm atrás.
- Knobs e OLED na frente, 20 teclas (5 × 4, passo 19,05 mm) atrás, USB-C pela parede de trás.
- ~110 g de PLA. Base com o fundo na mesa; placa já sai de cabeça para baixo. **Sem suportes.**
- Antes da placa final, imprimir `stream_deco_test_plate.scad`: testa 3 furos de switch (13,8 / 14,0 / 14,2 mm), 3 de potenciômetro (7,0 / 7,2 / 7,4 mm) e a janela do OLED. Marcas de 1, 2 e 3 pontinhos identificam cada tamanho. Depois, ajuste os valores marcados `(CONFIRA)` no arquivo.

---

## Problemas encontrados e como foram resolvidos

### 1. Pinos do Pico não encaixavam na protoboard
O Pico veio sem pinos. Depois de soldados, ele não encaixou na protoboard.
**Contorno:** 40 cabos macho-fêmea, com o lado fêmea nos pinos do Pico e o macho na protoboard, reproduzindo a posição que o Pico teria encaixado (pinos 1–20 na fileira *c*, pinos 40–21 na fileira *f*). Para testar teclas sem switches: um fio fixo no GND e a outra ponta encostada no furo da coluna do GPIO.

### 2. Thonny: "Device is busy" e porta serial confusa
- Salvar com o programa rodando dava *Device is busy*. **Solução:** clicar em STOP antes de salvar.
- Com o `boot.py`, o Windows mostra **duas portas COM** (ex.: COM6 e COM7). Uma é o console (Thonny), a outra é a de dados (Deej). **Identificação:** a que o Thonny usa é o console; a outra vai no `config.yaml` do Deej.
- A unidade `CIRCUITPY` às vezes não aparece no Explorer. **Contorno:** abrir os arquivos pelo Thonny (*Arquivo > Abrir > dispositivo CircuitPython*).

### 3. Sem módulo `framebuf` no CircuitPython 10.3.2
O driver SSD1306 mais simples depende de `framebuf`, que **não existe** nesta versão (`ImportError`).
**Contorno:** fonte 5×7 própria embutida no código (ou as bibliotecas `displayio` do bundle).

### 4. Firmware recriado em etapas
Uma primeira versão "tudo junto" (teclas + knobs + OLED) ficava travando por causa do I2C, e era difícil saber qual parte falhava.
**Solução:** recomeçar do zero em etapas independentes, cada uma testada no Pico antes da próxima:
1. Teclas + HID (com `TEST_TEXT` para teste seguro) — ✅
2. Knobs + serial do Deej — ✅
3. OLED, isolado e opcional, com `try/except` em tudo para nunca derrubar o deck — ⏸️
4. Juntar tudo — a fazer

Erros de USB/serial são capturados no loop, e a porta de dados usa `write_timeout = 0`, então o deck nunca trava se o Deej não estiver aberto.

### 5. OLED: timeout no I2C → vazamento nas linhas SDA/SCL do módulo
**Sintoma:** o I2C dava timeout (em português, *"timeout é longo demais"*, que é o *Clock stretch too long*: o SCL não volta ao nível alto a tempo).

**Como foi investigado, passo a passo:**

| Teste | Resultado | Conclusão |
|---|---|---|
| Scan I2C por software | Achou `0x3C` (com SDA/SCL trocados: `[]`) | Fiação e endereço corretos |
| `busio.I2C` (hardware) | Timeout sempre (`ETIMEDOUT`) | — |
| `bitbangio.I2C` | 1ª operação funciona; abrir o I2C de novo dá timeout | Comportamento instável |
| Velocidades 100k / 255k / 400k | Só 255000 funcionou | Linhas lentas para subir |
| Desligar as teclas (`keypad`) | Nada mudou | Teclas não são a causa |
| Escrita direta em 0x3C | 25 comandos de inicialização passam; `show()` (1025 bytes) dá timeout | Falha em transferências longas |
| GP4, GP5 e GP22 testados sozinhos | OK | Pinos do Pico estão bons |
| **Tempo de subida** dos pinos com pull-up interno | Nada ligado: 30–150 µs (normal). OLED só com VDD/GND: normal. **Com o cabo SDA do módulo ligado: 3,5 ms ou não sobe.** Mesmo trocando o cabo. SCL igual. | **SDA e SCL do módulo vazam para o GND** |

Também se confirmou que o módulo **não tinha pull-ups funcionando** (sem o pull-up interno do Pico, o I2C nem respondia) — essa era a origem dos timeouts do começo.

**Diagnóstico:** havia um **vazamento** nas linhas SDA/SCL do próprio módulo OLED, puxando-as para o GND. Com isso a linha não sobe a tempo e o I2C falha nas transferências mais longas.

**Contorno:**
- O deck funciona normalmente **sem o OLED**; o código final vai tratá-lo como opcional.
- Um módulo SSD1306 0,96" I2C novo será usado com um driver I2C por software, usando o **pull-up interno** do Pico, a 10 kHz (tela inteira em ~0,3 s).
- Fios curtos (~10 cm) direto do Pico ao OLED, sem passar pela protoboard, para reduzir capacitância.
- Se o módulo novo tiver pull-ups funcionando, o `busio` (I2C por hardware) deve voltar a funcionar.

#### Scripts de diagnóstico (`firmware/testes/`)

Todos rodam isolados (salvar no Pico com o próprio nome, **não** como `code.py`; no Thonny: STOP, abrir, F5) e imprimem o resultado no console.

| Script | O que faz |
|---|---|
| `oled_test.py` | Confere o nível dos fios, destrava o barramento (9 pulsos no SCL) se o SDA estiver preso, tenta `busio` e depois `bitbangio`, faz scan e desenha uma tela de teste. |
| `oled_test_gp22.py` | Mesmo teste com o SCL movido para o GP22 (só `bitbangio`), para descartar problema no GP5. |
| `pin_test.py` / `pin_test2.py` | Puxa um pino para baixo e solta, um de cada vez, sem nada ligado, para verificar se o pino do Pico está bom. |
| `rise_test.py` | Mede quanto tempo SDA e SCL levam para voltar ao nível alto, sem pull-up interno. |
| `rise_test3.py` | Mesma medição com o pull-up interno ligado, em GP4, GP5 e GP22 (GP22 como referência sem nada ligado). Foi o teste que mostrou o vazamento. |
| `oled_soft.py` | Driver I2C feito em software com o pull-up interno do Pico (sem resistor externo), fonte 5×7 embutida e envio da tela em blocos de 32 bytes. É o que vai ser usado com o módulo novo. |

### 6. Pinos do Pico soldados para baixo × altura dos suportes no case
Os pinos ficaram com a parte longa para baixo (~8,5 mm abaixo da placa), mas os suportes do Pico no case têm 4 mm — os pinos bateriam no fundo.
**Solução planejada:** `pico_post_h` ≈ 10 mm (a abertura do USB-C sobe junto, porque `usb_z` depende desse valor). Se usar conectores Dupont em vez de solda, serão necessários ~15–20 mm ou um recorte no fundo.

---

## Próximos passos

- [ ] Testar todas as 20 teclas e passar para `TEST_TEXT = False`
- [ ] OLED com o módulo novo (etapa 3)
- [ ] Juntar tudo num `code.py` final (etapa 4)
- [ ] Instalar e configurar Deej, VB-Cable, soundboard, OBS e Discord
- [ ] Ajustar `pico_post_h` e imprimir a placa de teste
- [ ] Soldar os switches, imprimir a placa final e montar
- [ ] (Futuro) LEDs WS2812B por tecla no GP22, com keycaps translúcidos

## Créditos

- [Deej](https://github.com/omriharel/deej) — mixer de volume por app (o firmware imita o formato serial `a|b|c` do Deej original para Arduino).
- [Adafruit CircuitPython](https://circuitpython.org) e `adafruit_hid`.
