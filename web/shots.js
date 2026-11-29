// Thirty-two fixed camera angles for reviewing an object, plus the three straight-on views used to overlay
// reference photographs. Load from the asset page's console:  await (await import('./shots.js')).shoot(save)
// where save(name, pngDataAddress) stores one picture.
const M = 1 / 25.4, CZ = 163.43 / 2 * M;
const at = y => CZ + (81.715 - y) * M;                  // height of a point y millimetres below the top

export const SHOTS = [
  // name, azimuth, elevation, distance, target, horizontal field of view, width, height
  ['s01_front', 0, 0, 60, [0, 0, CZ], 4.4, 700, 1100], ['s02_back', 180, 0, 60, [0, 0, CZ], 4.4, 700, 1100],
  ['s03_right', 90, 0, 60, [0, 0, CZ], 4.4, 700, 1100], ['s04_left', -90, 0, 60, [0, 0, CZ], 4.4, 700, 1100],
  ['s05_top', 0, 89, 60, [0, 0, at(0)], 4.4, 900, 500], ['s06_bottom', 0, -89, 60, [0, 0, 0], 4.4, 900, 500],
  ['s07_front_right', 40, 10, 22, [0, 0, CZ], 20, 700, 1000], ['s08_front_left', -40, 10, 22, [0, 0, CZ], 20, 700, 1000],
  ['s09_back_right', 140, 10, 22, [0, 0, CZ], 20, 700, 1000], ['s10_back_left', -140, 10, 22, [0, 0, CZ], 20, 700, 1000],
  ['s11_front_high', 15, 40, 20, [0, 0, CZ], 22, 700, 1000], ['s12_back_high', 165, 40, 20, [0, 0, CZ], 22, 700, 1000],
  ['s13_front_low', -20, -35, 20, [0, 0, CZ], 22, 700, 1000], ['s14_back_low', 200, -35, 20, [0, 0, CZ], 22, 700, 1000],
  ['s15_back_from_bottom', 180, -62, 13, [0, 0.1, 1.6], 24, 900, 650], ['s16_buttons', -112, 16, 14, [-1.5, 0, at(48)], 20, 900, 600],
  ['s17_side_button', 68, 10, 7, [1.53, 0, at(55.5)], 13, 900, 600], ['s18_camera_control', 112, 8, 7, [1.53, 0, at(111.8)], 13, 900, 600],
  ['s19_camera_straight', 180, 0, 30, [0, 0.2, at(24)], 7.8, 900, 600], ['s20_camera_low', 172, -32, 10, [0, 0.2, at(24)], 24, 900, 600],
  ['s21_shelf_profile', 90, 0, 30, [0, 0.2, at(26)], 5, 600, 900], ['s22_island', 0, 0, 10, [0, -0.17, at(9)], 12, 900, 450],
  ['s23_bottom_screen', 0, 0, 12, [0, -0.17, at(148)], 17, 900, 600], ['s24_port', 4, -72, 8, [0, 0, 0.05], 24, 900, 500],
  ['s25_corner', 140, 52, 8, [1.3, 0.1, at(8)], 18, 900, 700], ['s26_one_lens', 165, 12, 6, [0.97, 0.35, at(14.4)], 9, 900, 700],
  ['s27_flash_sensor', 188, 6, 6, [-0.99, 0.28, at(24)], 14, 900, 700], ['s28_logo', 160, 14, 8, [0, 0.18, at(102)], 12, 900, 700],
  ['s29_antenna', 118, 22, 7, [1.45, 0.1, at(147)], 14, 900, 600], ['s30_volume', -70, 8, 8, [-1.53, 0, at(52)], 17, 900, 600],
  ['s31_shelf_corner', 163, -6, 6, [1.2, 0.2, at(40)], 13, 900, 700], ['s32_shelf_join_right', -163, -6, 6, [-1.2, 0.2, at(40)], 13, 900, 700],
];

export const OVERLAY = [['ov_front', 0], ['ov_back', 180], ['ov_right', 90]].map(([name, az]) =>
  [name, az, 0, 300, [0, 0, CZ], 2 * Math.atan(90 / 25.4 / 2 / 300) * 180 / Math.PI, 900, 1800]);

export async function shoot(save, list = SHOTS) {
  let n = 0;
  for (const [name, az, el, d, t, hfov, w, h] of list) {
    const a = az * Math.PI / 180, e = el * Math.PI / 180;
    const pos = [t[0] + d * Math.sin(a) * Math.cos(e), t[1] - d * Math.cos(a) * Math.cos(e), t[2] + d * Math.sin(e)];
    if (await save(name, window.assetShot({ pos, target: t, hfov, w, h }))) n++;
  }
  window.assetRestore();
  return n;
}
