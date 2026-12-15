// Stream Deco - case v2 (estilo Stream Deck +: cunha inclinada, knobs na frente)
// Raspberry Pi Pico + 20 switches (5x4) + 3 potenciometros + OLED 0.96" + LED opcional
// Todas as medidas em mm.
//
// COMO USAR (OpenSCAD, gratuito, openscad.org):
//   1. Abra este arquivo.
//   2. Troque "part" abaixo para "base" ou "plate" (uma de cada vez).
//   3. Aperte F6 (render) e depois File > Export > Export as STL.
//   4. "all" serve so para conferir a montagem na tela.
//
// Impressao: base com o fundo na mesa; placa virada de cabeca para baixo
// (o modulo "plate" ja sai na posicao certa). Sem suportes.
// ATENCAO: nao foi testado em impressora. Confira os itens (CONFIRA).

part = "all";   // "all" | "base" | "plate"

$fn = 48;
eps = 0.01;

// ----- Teclas -----
cols = 5;
rows = 4;
pitch = 19.05;          // distancia entre centros das teclas
sw_hole = 14.0;         // furo do switch: 14 x 14

// ----- Case -----
W = 120;                // largura
wall = 2.4;
floor_t = 2.4;
plate_t = 1.5;          // placa fina, para os switches encaixarem
corner_r = 3;
tilt = 15;              // inclinacao da face de cima (graus)
front_h = 16;           // altura da frente da face de cima

// ----- Layout ao longo da inclinacao (y = distancia da borda da frente) -----
strip_y = 26;           // centro da faixa de knobs + OLED (a mais perto de voce)
key_y0 = 46;            // onde comecam as teclas
keys_end_y = key_y0 + rows * pitch;
L = keys_end_y + 8;     // comprimento da placa na inclinacao
D = L * cos(tilt) + 0.4;   // profundidade no chao
key_x0 = (W - cols * pitch) / 2;

// ----- Knobs -----
// Medido: rosca 7 mm, eixo 6 mm x 13 mm, corpo 16,5 x 7,5 mm, knob 14,5 mm (base) x 17 mm (altura)
pot_hole = 7.2;         // (CONFIRA na placa de teste) rosca do potenciometro = 7 mm
knob_x = [62, 84, 106]; // 22 mm entre centros
knob_y = strip_y;

// ----- OLED -----
// Medido: placa 25 x 27 mm; vidro 25 x 13,5 mm; do topo da placa ate o vidro 5,5 mm;
// do vidro ate a base da placa 8,6 mm (soma 27,6: sobra de ~0,6 mm de medida).
// Orientacao: lado dos pinos (topo da placa) virado para o FUNDO do case (+y), para o texto ficar de pe.
// oled_cx/oled_cy = centro da PLACA (os suportes sao simetricos em volta dele).
// A janela e menor que o vidro (23 x 12 contra 25 x 13,5) para esconder a borda preta.
// O centro do vidro fica ~1,25 mm acima do centro da placa (13,5 - (5,5 + 13,5 / 2)), por isso dy positivo.
oled_cx = 30;
oled_cy = strip_y;
oled_win_w = 23;        // (CONFIRA) janela da tela
oled_win_h = 12;        // (CONFIRA)
oled_win_dy = 1.25;     // (CONFIRA) deslocamento da janela em y (+ = lado dos pinos, para o fundo)
oled_hole_x = 23.5;     // (CONFIRA) distancia entre furos da placa
oled_hole_y = 23.8;
oled_post_h = 3;

// ----- Pico (no fundo, USB-C na parede de tras) -----
pico_cx = 60;
pico_cy = D - wall - 0.5 - 25.5;
pico_post_h = 4;        // PENDENTE: subir para ~10 (pinos do Pico soldados para baixo)
usb_w = 11;
usb_h = 6.5;
usb_z = floor_t + pico_post_h + 3.2;   // altura do centro do conector USB-C

// ----- LED (opcional: fendas na frente, para brilho por baixo do case) -----
led_slots = false;      // fendas desligadas; mude para true se quiser de volta
slot_n = 5;
slot_w = 14;
slot_gap = 6;
slot_h = 2.5;
slot_z = floor_t;

// ----- Parafusos M3 nos 4 cantos (medidos na placa) -----
posts = [[6.4, 6.4], [W - 6.4, 6.4], [6.4, L - 6.4], [W - 6.4, L - 6.4]];

module rbox(w, d, h, r) {
  hull() for (x = [r, w - r], y = [r, d - r])
    translate([x, y, 0]) cylinder(r = r, h = h);
}

// referencia: origem na borda da frente, no plano da face de cima, inclinada
module on_slope() { translate([0, 0, front_h]) rotate([tilt, 0, 0]) children(); }

// tudo que esta abaixo do plano onde a placa se apoia
module below_plane() {
  on_slope() translate([-1, -300, -300 - plate_t]) cube([W + 2, 600, 300]);
}

module outer() {
  intersection() {
    rbox(W, D, 200, corner_r);
    below_plane();
  }
}

module base() {
  difference() {
    union() {
      difference() {
        outer();
        translate([wall, wall, floor_t]) rbox(W - 2 * wall, D - 2 * wall, 200, 0.6);
      }
      // colunas dos parafusos, perpendiculares a placa
      intersection() {
        outer();
        on_slope() for (p = posts)
          translate([p[0], p[1], -80]) cylinder(d = 8, h = 80 - plate_t);
      }
      // suportes do Pico
      for (dx = [-5.7, 5.7], dy = [-23.5, 23.5])
        translate([pico_cx + dx, pico_cy + dy, floor_t - eps]) cylinder(d = 5, h = pico_post_h + eps);
    }
    // furos-guia dos parafusos M3
    on_slope() for (p = posts)
      translate([p[0], p[1], -plate_t - 14]) cylinder(d = 2.6, h = 15);
    // furos-guia dos suportes do Pico (parafuso M2)
    for (dx = [-5.7, 5.7], dy = [-23.5, 23.5])
      translate([pico_cx + dx, pico_cy + dy, floor_t + 0.8]) cylinder(d = 1.6, h = pico_post_h);
    // abertura do USB-C
    translate([pico_cx - usb_w / 2, D - wall - 1, usb_z - usb_h / 2]) cube([usb_w, wall + 2, usb_h]);
    // fendas do LED
    if (led_slots) {
      x0 = (W - (slot_n * slot_w + (slot_n - 1) * slot_gap)) / 2;
      for (i = [0 : slot_n - 1])
        translate([x0 + i * (slot_w + slot_gap), -1, slot_z]) cube([slot_w, wall + 2, slot_h]);
    }
  }
}

module plate() {
  difference() {
    rbox(W, L, plate_t, corner_r);
    // switches
    for (i = [0 : cols - 1], j = [0 : rows - 1])
      translate([key_x0 + pitch * (i + 0.5) - sw_hole / 2, key_y0 + pitch * (j + 0.5) - sw_hole / 2, -1])
        cube([sw_hole, sw_hole, plate_t + 2]);
    // potenciometros
    for (x = knob_x) translate([x, knob_y, -1]) cylinder(d = pot_hole, h = plate_t + 2);
    // janela do OLED
    translate([oled_cx - oled_win_w / 2, oled_cy + oled_win_dy - oled_win_h / 2, -1])
      cube([oled_win_w, oled_win_h, plate_t + 2]);
    // parafusos
    for (p = posts) translate([p[0], p[1], -1]) cylinder(d = 3.4, h = plate_t + 2);
  }
  // suportes do OLED, por baixo da placa
  for (dx = [-1, 1], dy = [-1, 1])
    translate([oled_cx + dx * oled_hole_x / 2, oled_cy + dy * oled_hole_y / 2, -oled_post_h])
      difference() {
        cylinder(d = 4.5, h = oled_post_h + eps);
        translate([0, 0, -1]) cylinder(d = 1.7, h = oled_post_h + 2);
      }
}

// placa montada em cima da base (so para visualizar)
module plate_assembled() { on_slope() translate([0, 0, -plate_t]) plate(); }

// placa virada de cabeca para baixo, para imprimir com a face de cima na mesa
module plate_print() { translate([0, L, plate_t]) rotate([180, 0, 0]) plate(); }

if (part == "base") base();
else if (part == "plate") plate_print();
else { base(); plate_assembled(); }
