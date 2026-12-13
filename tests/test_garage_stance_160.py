# Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Stance in the Car Editor Studio: wheel offset, track width and ride height.

What a save holds (not a free number):
- ride height is a part word in the handling lists susp, suspFront and suspRear (slots e6de018f, 5dabd1fe, d2ba6a19).
  ui/studio/studio-handling.json names each one Raise or Lower plus the game's amount. ST_STANCE_LIM in ui/app.js is
  the lowest and highest of those amounts. A word outside that, or not in the list, is refused.
- wheel offset and track width are part words in wheel_rim_offset and wheel_spacing (front and rear too). The only
  words offered are the ones ui/studio/studio-cars.json lists for some model.
- lift kits and ready-made stances are a row under the car with no part word. The section says so and does not write one.

Checked here, on the page's own code in Node.js (the stubs of tests/test_garage_studiolists_157.py): the Stance
section, a pick refused with Experimental off, a listed option written through the existing word swap and Merge, an
out-of-range ride height and an unknown wheel word refused, and the ride-height preview numbers. The new text is in
all 14 languages. Not tested in the game."""
import json
import pathlib
import re
import shutil
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_garage_studiolists_157 as SL  # noqa: E402
import nodescript  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
UI = ROOT / 'ui' / 'app.js'
HAND = ROOT / 'ui' / 'studio' / 'studio-handling.json'
CARS = ROOT / 'ui' / 'studio' / 'studio-cars.json'
LANGS = SL.LANGS

PREFIX = SL.SCRIPT[:SL.SCRIPT.index('eval(take("  // ---- EXPCODES\' FORK: CAR EDITOR STUDIO"')]
SCRIPT = PREFIX + r"""
eval(take("  // ---- EXPCODES' FORK: CAR EDITOR STUDIO", '  function geEditor(s, plan) {') + `
  const s = {file: 'f'}, X = gaIndex();
  SD.state = 'ok';
  SD.d = {format: 'save-garage-studio-cars/1', slots: {e6de018f: 'suspension', '5dabd1fe': 'suspension_front', d2ba6a19: 'suspension_rear', '6132676b': 'wheel_rim_offset', '2709d15c': 'wheel_spacing'},
    names: {}, fit: {},
    cars: {aabbccdd: {o: {bumper_f: ['0000000a'], suspension: ['aaaa0005', 'bbbb0009'], wheel_spacing: ['sp000001']}, n: []},
      '11223344': {o: {wheel_rim_offset: ['off00001'], wheel_spacing_front: ['spf00001'], wheel_spacing_rear: ['spr00001']}, n: []}}};
  HD.state = 'ok';
  HD.d = {format: 'save-garage-studio-handling/1',
    kinds: {susp: {cat: 'e6de018f', words: ['aaaa0005', 'bbbb0009'], also: []},
      suspFront: {cat: '5dabd1fe', words: ['cccc0001'], also: []},
      suspRear: {cat: 'd2ba6a19', words: ['dddd0001'], also: []},
      steer: {cat: '4c41a65e', words: ['ae9699a7'], also: []}},
    words: {aaaa0005: ['susp', '11223344', 'Lower 0.05'], bbbb0009: ['susp', '11223344', 'Lower 9'],
      cccc0001: ['suspFront', '11223344', 'Lower 0.04'], dddd0001: ['suspRear', '11223344', 'Raise 0.02'],
      ae9699a7: ['steer', '11223344', 'Steering angle 75°']},
    presets: {elegyFinishes: {model: '11223344', words: [], cats: {}}, tightTurning: {model: '11223344', kind: 'steer', word: 'ae9699a7', name: 'Steering angle 75°'}}};
  assert.equal(stStanceRaise('Lower 0.3'), -0.3);
  assert.equal(stStanceRaise('Raise 0.17'), 0.17);
  assert.equal(stStanceRaise('Steering angle 75°'), null);
  assert.equal(stHmvOk('susp', 'bbbb0009'), false);
  assert.equal(stHmvOk('susp', 'aaaa0005'), true);
  assert.equal(stHmvPick(s, car, 'susp', 'bbbb0009'), false);
  assert.equal(draft.mm['00000001'], undefined);
  // the car's own suspension list: only the in-range word. Offset and spacing are the game's words, not a slider.
  EXP = true; ST.cat = 'stance'; ST.on = true;
  let h = stEditor(s, {});
  assert.match(h, /data-cat="stance"/);
  assert.match(h, /Wheel offset and track width/);
  assert.match(h, /Suspension height/);
  assert.match(h, /Lift kits and ready-made stances are a row under the car with no part word/);
  assert.match(h, /data-act="st-chpick" data-slot="suspension" data-p="aaaa0005"/);
  assert.doesNotMatch(h, /bbbb0009/);
  assert.match(h, /data-act="st-chpick" data-slot="wheel_spacing" data-p="sp000001"/);
  assert.match(h, /data-act="st-mg-pick"[^>]*data-slot="wheel_rim_offset"[^>]*data-w="off00001"/);
  assert.match(h, /data-act="st-hmv" data-k="suspFront"/);
  assert.doesNotMatch(h, /data-k="steer"/);
  // Experimental off: nothing written
  EXP = false; draft.mm = {};
  stAct({dataset: {act: 'st-chpick', slot: 'wheel_spacing', p: 'sp000001'}, classList: {contains: () => false}});
  assert.equal(draft.mm['00000001'], undefined);
  stAct({dataset: {act: 'st-hmv-pick', k: 'suspFront', w: 'cccc0001'}, classList: {contains: () => false}});
  assert.equal(draft.mm['00000001'], undefined);
  // on: the car's own spacing word, and a ride height the car has no list for. An unknown word is refused.
  EXP = true;
  stAct({dataset: {act: 'st-chpick', slot: 'wheel_spacing', p: 'sp000001'}, classList: {contains: () => false}, querySelector: () => ({textContent: 'Option 1'})});
  assert.deepEqual(draft.mm['00000001']['ch:wheel_spacing'].put, ['sp000001']);
  assert.equal(draft.mm['00000001']['ch:wheel_spacing'].x, true);
  stChPut(s, car, {slot: 'wheel_spacing', options: ['sp000001']}, 'ffffffff');
  assert.deepEqual(draft.mm['00000001']['ch:wheel_spacing'].put, ['sp000001']);
  stAct({dataset: {act: 'st-hmv-pick', k: 'suspFront', w: 'cccc0001'}, classList: {contains: () => false}});
  assert.equal(draft.mm['00000001']['mg:h:suspFront'].part, 'cccc0001');
  assert.equal(draft.mm['00000001']['mg:h:suspFront'].x, true);
  assert.equal(stMgPick(s, car, '11223344', 'wheel_rim_offset', 'ffffffff'), false);
  assert.equal(draft.mm['00000001']['mg:wheel_rim_offset'], undefined);
  stAct({dataset: {act: 'st-mg-pick', m: '11223344', slot: 'wheel_rim_offset', w: 'off00001'}, classList: {contains: () => false}, querySelector: () => ({textContent: 'Option 1'})});
  assert.equal(draft.mm['00000001']['mg:wheel_rim_offset'].part, 'off00001');
  assert.equal(draft.mm['00000001']['mg:wheel_rim_offset'].fit, 'wheel_rim_offset');
  assert.equal(draft.mm['00000001']['mg:wheel_rim_offset'].x, true);
  // the 3D preview reads the ride-height word as a shift, and refuses the out-of-range one
  const look = {wheels: {}};
  stStanceRideInto(look, [parseInt('aaaa0005', 16), parseInt('bbbb0009', 16), parseInt('cccc0001', 16)]);
  assert.equal(look.wheels['front:rideHeight'].v, -0.04);   // the front word wins over the whole-car word
  assert.equal(look.wheels['rear:rideHeight'].v, -0.05);
  const ply = stStancePreviewLook(s.file, car);
  assert.equal(ply.fit.f.rideHeight, -0.04);
  assert.ok(ply.wheels['front:rideHeight'].v === -0.05 || ply.wheels['front:rideHeight'].v === -0.04);
  console.log('ok');
`);
"""


class Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hand = json.loads(HAND.read_text('utf-8'))
        cls.cars = json.loads(CARS.read_text('utf-8'))
        cls.app = UI.read_text('utf-8')

    def test_ride_height_stays_inside_the_shipped_range(self):
        lim = {}
        for kind, lo, hi in re.findall(r"(susp(?:Front|Rear)?): \[(-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?)\]", self.app):
            lim[kind] = (float(lo), float(hi))
        self.assertEqual(set(lim), {'susp', 'suspFront', 'suspRear'})
        cats = {'susp': 'e6de018f', 'suspFront': '5dabd1fe', 'suspRear': 'd2ba6a19'}
        slots = {'suspension': 'e6de018f', 'suspension_front': '5dabd1fe', 'suspension_rear': 'd2ba6a19'}
        named = {name: h for h, name in self.cars['slots'].items()}
        for kind, cat in cats.items():
            self.assertEqual(self.hand['kinds'][kind]['cat'], cat)
            self.assertEqual(named[kind and {'susp': 'suspension', 'suspFront': 'suspension_front', 'suspRear': 'suspension_rear'}[kind]], cat)
            lo, hi = lim[kind]
            for w in self.hand['kinds'][kind]['words']:
                name = self.hand['words'][w][2]
                m = re.fullmatch(r'(Raise|Lower) (0|[1-9]\d*)(?:\.(\d+))?', name)
                self.assertIsNotNone(m, name)
                v = float(m.group(2) + ('.' + m.group(3) if m.group(3) else '')) * (-1 if m.group(1) == 'Lower' else 1)
                self.assertGreaterEqual(v, lo)
                self.assertLessEqual(v, hi)
        self.assertEqual(slots['suspension'], cats['susp'])

    def test_wheel_words_are_a_closed_set(self):
        wanted = ('wheel_rim_offset', 'wheel_spacing', 'wheel_spacing_front', 'wheel_spacing_rear')
        got = {s: set() for s in wanted}
        for rec in self.cars['cars'].values():
            for s in wanted:
                got[s].update(rec.get('o', {}).get(s) or [])
        for s, ws in got.items():
            self.assertTrue(ws, s)
            self.assertTrue(all(re.fullmatch(r'[0-9a-f]{8}', w) for w in ws))

    def test_section_is_wired(self):
        a = self.app
        self.assertIn("['stance', 'Stance', 'sliders']", a)
        self.assertEqual(a.count("['stance', 'Stance', 'sliders']"), 2)   # both studio rails
        self.assertIn('stStanceRideInto(look, words)', a)
        self.assertIn('GE.viewer.mmFitWheels(GE.viewer.vehicle.root, ply)', a)
        self.assertIn('This editor does not write that row.', a)


@unittest.skipUnless(shutil.which('node'), 'Node.js is not installed')
class Behaviour(unittest.TestCase):
    def test_in_node(self):
        r = nodescript.run(['node', '-e', SCRIPT, str(UI)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-4000:] + r.stdout[-2000:])
        self.assertEqual(r.stdout.strip().splitlines()[-1], 'ok')


class Languages(unittest.TestCase):
    def test_new_text_in_every_language(self):
        new = (
            'Stance', 'Wheel offset and track width', 'Suspension height',
            'A save holds the game’s own options for wheel offset, track width and ride height, not a number you type. Each row is those options. Experimental and not tested in the game: keep a backup.',
            'Lift kits and ready-made stances are a row under the car with no part word. This editor does not write that row.',
            'Shown on the high-quality 3D model when that model knows the option. The basic model moves its wheels only when the model has wheel nodes.',
            'No option for this in the game data shipped with Save Garage.',
            'That option is outside the range the game data uses.',
        )
        self.assertEqual(len(LANGS), 14)
        for lang in LANGS:
            d = json.loads((ROOT / 'ui' / 'i18n' / ('%s.json' % lang)).read_text('utf-8'))
            for s in new:
                self.assertTrue(d.get(s), (lang, s))
                self.assertNotIn('—', d[s])
                self.assertNotIn('–', d[s])


if __name__ == '__main__':
    unittest.main()
