// Our own names for the VKB Gladiator NXT EVO grips, not those of any device map
// or community tool, as those misname several of the grip's buttons.
// The friendly name, then the code on the grip in brackets, then any direction.
// No code where the grip labels the control clearly, or has none.
const named = (friendly, code, then) => `${friendly}${code ? ` (${code})` : ''}${then ? ` ${then}` : ''}`;
const hat = (friendly, code, first, push) => {
  const out = {};
  ['↑', '→', '↓', '←'].forEach((d, i) => { out[`Joy_${first + i}`] = named(friendly, code, d); });
  out[`Joy_${push}`] = named(friendly, code, 'push');
  return out;
};
export const gladiator = {
  Joy_1: 'Main trigger half',
  Joy_2: 'Main trigger full',
  Joy_3: named('Red button', 'A2'),
  Joy_4: named('Side button', 'B1'),
  Joy_5: named('Pinky button', 'D1'),
  ...hat('Centre hat', 'A3', 6, 10),
  ...hat('Top hat', 'A4', 11, 15),
  ...hat('Thumb hat', 'C1', 16, 20),
  Joy_31: named('Thumb hat', 'C1', 'long press'),
  Joy_21: 'Rapid-fire trigger ↑',
  Joy_22: 'Rapid-fire trigger ↓',
  Joy_23: 'Sw1 ↑',
  Joy_24: 'Sw1 ↓',
  Joy_25: 'En1 ↑',
  Joy_26: 'En1 ↓',
  Joy_27: 'F1',
  Joy_28: 'F2',
  Joy_29: 'F3',
  Pos_Joy_RYAxis: named('Ministick', 'A1', '↑'),
  Neg_Joy_RYAxis: named('Ministick', 'A1', '↓'),
  Pos_Joy_RXAxis: named('Ministick', 'A1', '→'),
  Neg_Joy_RXAxis: named('Ministick', 'A1', '←'),
  Joy_RXAxis: named('Ministick', 'A1', '↔'),
  Joy_RYAxis: named('Ministick', 'A1', '↕'),
  Joy_XAxis: 'Stick ↔',
  Joy_YAxis: 'Stick ↕',
  Joy_RZAxis: 'Stick twist',
  Joy_ZAxis: 'Wheel',
};
// A full pull of the main trigger always passes the half pull first, so a
// binding of half + full is just the full pull.
export const implied = { Joy_2: ['Joy_1'] };
// Xbox controller (up on a stick is its negative Y).
export const pad = {
  GamePad_FaceDown: 'A', GamePad_FaceRight: 'B', GamePad_FaceLeft: 'X', GamePad_FaceUp: 'Y',
  GamePad_LBumper: 'LB', GamePad_RBumper: 'RB', GamePad_LTrigger: 'LT', GamePad_RTrigger: 'RT',
  Pos_GamePad_LTrigger: 'LT', Pos_GamePad_RTrigger: 'RT', GamePad_Back: 'Back', GamePad_Start: 'Start',
  GamePad_LThumb: 'LS push', GamePad_RThumb: 'RS push',
  GamePad_DPadUp: 'D-pad ↑', GamePad_DPadDown: 'D-pad ↓', GamePad_DPadLeft: 'D-pad ←', GamePad_DPadRight: 'D-pad →',
  GamePad_LStickX: 'LS ↔', GamePad_LStickY: 'LS ↕', GamePad_RStickX: 'RS ↔', GamePad_RStickY: 'RS ↕',
  Pos_GamePad_LStickX: 'LS →', Neg_GamePad_LStickX: 'LS ←', Neg_GamePad_LStickY: 'LS ↑', Pos_GamePad_LStickY: 'LS ↓',
  Pos_GamePad_RStickX: 'RS →', Neg_GamePad_RStickX: 'RS ←', Neg_GamePad_RStickY: 'RS ↑', Pos_GamePad_RStickY: 'RS ↓',
};
// The two VKB grips' device ids in the .binds files. VKB sets these from each
// grip's configuration, so check them if the grips are reconfigured.
export const sides = { '231D0200': 'R', '231D0201': 'L' };
// Keyboard keys whose name in the .binds file isn't what's printed on the key
// (en-GB layout). Others drop "Key_", so Key_F1 is F1.
export const kb = {
  SemiColon: ';', Apostrophe: "'", Hash: '#', Grave: '`', LeftBracket: '[', RightBracket: ']', Minus: '-', Equals: '=',
  Period: '.', Comma: ',', LeftArrow: '←', RightArrow: '→', UpArrow: '↑', DownArrow: '↓',
  LeftShift: 'Left Shift', RightShift: 'Right Shift', LeftControl: 'Left Ctrl', LeftAlt: 'Left Alt', PageUp: 'Page Up', PageDown: 'Page Down',
};
export const mouse = { Mouse_1: 'Left click', Mouse_2: 'Right click', Mouse_3: 'Middle click' };
