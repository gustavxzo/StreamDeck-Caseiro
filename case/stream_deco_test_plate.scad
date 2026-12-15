// Stream Deco - placa de teste (pequena, imprime em ~30 min)
// Testa: 3 tamanhos de furo para switch, 3 para potenciometro e a janela + suportes do OLED.
// Abra no OpenSCAD (openscad.org), aperte F6 e exporte File > Export > Export as STL.
// A placa ja sai virada de cabeca para baixo (face de cima na mesa, suportes do OLED para cima).
// Nao foi testado em impressora.
//
// COMO LER O RESULTADO (marcas de 1, 2 e 3 pontinhos acima de cada furo, da esquerda para a direita):
//   Switches (fileira de baixo):  1 ponto = 13,8 mm | 2 = 14,0 mm | 3 = 14,2 mm
//   Potenciometros (do meio):     1 ponto = 7,0 mm  | 2 = 7,2 mm  | 3 = 7,4 mm
//   OLED (em cima): janela de 23 x 12 mm (deslocada 1,25 mm para o lado dos pinos) e 4 suportes
//   para os furos da placa. Confira se a janela mostra toda a area acesa sem cortar pixels e
//   sem aparecer a borda preta; ajuste oled_win_* se precisar.

$fn = 48;
eps = 0.01;

plate_t = 1.5;
W = 65;
D = 80;
r = 3;
pitch = 19.05;

sw_sizes = [13.8, 14.0, 14.2];
pot_sizes = [7.0, 7.2, 7.4];

// mesmos valores do case (stream_deco_case_v2.scad)
oled_win_w = 23;
oled_win_h = 12;
oled_win_dy = 1.25;     // + = lado dos pinos (topo da placa)
oled_hole_x = 23.5;
oled_hole_y = 23.8;
oled_post_h = 3;
oled_cx = W / 2;
oled_cy = 58;

module rbox(w, d, h, rad) {
  hull() for (x = [rad, w - rad], y = [rad, d - rad])
    translate([x, y, 0]) cylinder(r = rad, h = h);
}

module test_plate() {
  difference() {
    rbox(W, D, plate_t, r);
    // furos de switch
    for (i = [0 : 2])
      translate([W / 2 + (i - 1) * pitch - sw_sizes[i] / 2, 14 - sw_sizes[i] / 2, -1])
        cube([sw_sizes[i], sw_sizes[i], plate_t + 2]);
    // furos de potenciometro
    for (i = [0 : 2])
      translate([W / 2 + (i - 1) * pitch, 34, -1]) cylinder(d = pot_sizes[i], h = plate_t + 2);
    // janela do OLED
    translate([oled_cx - oled_win_w / 2, oled_cy + oled_win_dy - oled_win_h / 2, -1])
      cube([oled_win_w, oled_win_h, plate_t + 2]);
    // marcas (pontinhos rasos na face de cima)
    for (i = [0 : 2], k = [0 : i]) {
      translate([W / 2 + (i - 1) * pitch + (k - i / 2) * 3, 24, plate_t - 0.6]) cylinder(d = 1.6, h = 1);
      translate([W / 2 + (i - 1) * pitch + (k - i / 2) * 3, 41, plate_t - 0.6]) cylinder(d = 1.6, h = 1);
    }
  }
  // suportes do OLED, por baixo da placa
  for (dx = [-1, 1], dy = [-1, 1])
    translate([oled_cx + dx * oled_hole_x / 2, oled_cy + dy * oled_hole_y / 2, -oled_post_h])
      difference() {
        cylinder(d = 4.5, h = oled_post_h + eps);
        translate([0, 0, -1]) cylinder(d = 1.7, h = oled_post_h + 2);
      }
}

translate([0, D, plate_t]) rotate([180, 0, 0]) test_plate();
