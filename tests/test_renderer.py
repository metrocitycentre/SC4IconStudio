import sys, json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from sc4studio.engine import CATALOG,render,palette
from PIL import Image
class ReferenceTests(unittest.TestCase):
    def test_all_menu_submenu_fixtures(self):
        for m,menu in enumerate(CATALOG['menus']):
            for s,sub in enumerate(menu['submenus']):
                with self.subTest(menu=menu['name'],sub=sub['name']):
                    actual=render(m,s,sub['icons'][0])
                    reference=Image.open(ROOT/f'tests/fixtures/menu-{m}-sub-{s}.png').convert('RGBA')
                    self.assertEqual(actual.size,reference.size)
                    self.assertEqual(actual.getchannel('A').tobytes(),reference.getchannel('A').tobytes())
                    for box in ((0,0,44,44),(88,0,132,44)):
                        self.assertEqual(actual.crop(box).tobytes(),reference.crop(box).tobytes())
                    self.assertEqual(actual.size,reference.size)
    def test_zoning_palettes(self):
        self.assertEqual([palette(1,i) for i in range(3)],[1,5,6])
        for i,name in enumerate(['residential','commercial','industrial']):
            icon=CATALOG['menus'][1]['submenus'][i]['icons'][0]
            ref=Image.open(ROOT/f'tests/fixtures/zoning-{name}.png').convert('RGBA')
            for box in ((0,0,44,44),(88,0,132,44)):
                self.assertEqual(render(1,i,icon).crop(box).tobytes(),ref.crop(box).tobytes())
    def test_foreground_brightness_only(self):
        from sc4studio.engine import render_sprite,SPRITES
        sprite=bytearray(3872);sprite[(22*44+22)*2]=255
        im=render_sprite(0,0,bytes(sprite))
        normal=im.getpixel((44+22,22));active=im.getpixel((88+22,22));highlight=im.getpixel((132+22,22))
        self.assertEqual(normal[:3],(199,205,221));self.assertEqual(highlight[:3],(255,255,255));self.assertEqual(active[:3],(247,248,250))
    def test_output_properties(self):
        im=render(0,0,CATALOG['menus'][0]['submenus'][0]['icons'][0])
        self.assertEqual(im.size,(176,44))
        self.assertLess(im.getchannel('A').getextrema()[0],255)
if __name__=='__main__': unittest.main()
