"""Everfield townsfolk: idle (SE/SW, 4f) + walk SE / walk SW (6f) for every villager.
All share charbase.Body so walk timing and proportions are identical."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charbase import Body, standard_set, SHADOW_C
import items as I

FARMER_M = dict(hat='straw', hat2=('r1', 'r1', 'r0'), hair=('w2', 'w1', 'w0'),
                top=('r2', 'r1', 'r0'), over='overalls', bottom=('b2', 'b1', 'b0'),
                acc_ramp=('y1', 'y1', 'y1'))
FARMER_F = dict(hat='straw', hat2=('g2', 'g2', 'g1'), hair=('o1', 'o1', 'w1'), hair_style='braid',
                top=('g3', 'g2', 'g1'), legwear='skirt', bottom=('g3', 'g2', 'g1'),
                over='apron', over_ramp=('k', 'k', 's2'))

CHARS = {
    'farmer_m': FARMER_M,
    'farmer_f': FARMER_F,
    'child': dict(size='child', hat='cap', hat_ramp=('r2', 'r1', 'r0'), hat2=('r0', 'r0', 'r0'),
                  hair=('w2', 'w2', 'w1'), top=('y2', 'y1', 'y0'), sleeve='short',
                  legwear='shorts', bottom=('b1', 'b1', 'b0')),
    'elder': dict(hair_style='bald', hair=('k', 'k', 's2'), beard='full', beard_ramp=('k', 'k', 's2'),
                  top=('w4', 'w4', 'w3'), over='vest', over_ramp=('g2', 'g1', 'g0'),
                  acc_ramp=('y1', 'y1', 'y1'), bottom=('s1', 's1', 's0'), lean=1,
                  hold=dict(na=(0, 6)), idle_items=[('front', I.cane())], walk_items=[('front', I.cane())]),
    'merchant': dict(hat='felt', hat_ramp=('r1', 'r1', 'r0'), hat2=('y1', 'y1', 'y0'),
                     hair=('w1', 'w1', 'w0'), beard='mustache', top=('y2', 'y2', 'y1'),
                     over='coat', over_ramp=('g3', 'g2', 'g1'), acc_ramp=('y1', 'y1', 'y0'),
                     bottom=('w2', 'w2', 'w1'), ramps=dict(pack=('w3', 'w2', 'w1'), roll=('r1', 'r1', 'r0')),
                     idle_items=[('back', I.backpack()), ('front', I.coinbag())],
                     walk_items=[('back', I.backpack()), ('front', I.coinbag())]),
    'blacksmith': dict(tw=10, hair_style='bald', hair=('w1', 'w1', 'w0'), beard='full',
                       beard_ramp=('o1', 'o1', 'w1'), top=('s0', 's0', 'ol'), sleeve='none',
                       over='apron', over_ramp=('w3', 'w2', 'w1'), bottom=('s1', 's1', 's0'),
                       shoe=('w0', 'w0', 'ol'), boots=True,
                       idle_items=[('front', I.hammer())], walk_items=[('front', I.hammer())]),
    'baker': dict(tw=9, hat='chef', hat_ramp=('k', 'k', 's2'), hair=('w1', 'w1', 'w0'), beard='mustache',
                  top=('b2', 'b2', 'b1'), over='apron', over_ramp=('k', 'k', 's2'),
                  bottom=('w2', 'w2', 'w1'), ramps=dict(bread=('w4', 'w3', 'w2')),
                  hold=dict(na=(2, 5)),
                  idle_items=[('front', I.bread())], walk_items=[('front', I.bread())]),
    'fisher': dict(hat='souwester', hat_ramp=('y2', 'y1', 'y0'), hair=('s2', 's2', 's1'),
                   beard='full', beard_ramp=('s2', 's2', 's1'), top=('b1', 'b1', 'b0'),
                   bottom=('s1', 's1', 's0'), shoe=('s0', 's0', 'ol'), boots=True,
                   hold=dict(na=(2, 4), ne=(-1, 3)),
                   idle_items=[('head', I.rod_shoulder())], walk_items=[('head', I.rod_shoulder())]),
    'shepherd': dict(hat='felt', hat_ramp=('w3', 'w2', 'w1'), hat2=('w1', 'w1', 'w0'),
                     hair=('w1', 'w1', 'w0'), top=('w4', 'w4', 'w3'), over='coat',
                     over_ramp=('g2', 'g1', 'g0'), acc_ramp=('w4', 'w4', 'w3'), bottom=('w2', 'w2', 'w1'),
                     hold=dict(na=(-1, 5)),
                     idle_items=[('front', I.crook())], walk_items=[('front', I.crook())]),
    'beekeeper': dict(hat='veil', hat_ramp=('k', 'k', 's2'), hat2=('y1', 'y1', 'y0'),
                      acc_ramp=('s1', 's1', 's1'), hair=('w2', 'w1', 'w0'),
                      top=('k', 'k', 's2'), bottom=('k', 'k', 's2'), shoe=('y0', 'y0', 'w1'), boots=True,
                      hold=dict(na=(2, 5)),
                      idle_items=[('front', I.smoker())], walk_items=[('front', I.smoker())]),
    'miller': dict(hat='miller', hat_ramp=('s2', 's2', 's1'), hat2=('s1', 's1', 's0'),
                   hair=('w2', 'w2', 'w1'), top=('w4', 'w4', 'w3'), over='apron',
                   over_ramp=('k', 'k', 's2'), bottom=('w2', 'w2', 'w1'),
                   ramps=dict(sack=('k', 's2', 's1')),
                   hold=dict(na=(0, -2), ne=(-2, 3)),
                   idle_items=[('head', I.sack_shoulder())], walk_items=[('head', I.sack_shoulder())]),
    'kid_with_dog': dict(size='child', hair_style='pigtails', hair=('y1', 'y1', 'y0'), hat2=('r1', 'r1', 'r0'),
                         top=('g3', 'g3', 'g2'), sleeve='short', legwear='skirt', bottom=('r1', 'r1', 'r0'),
                         ramps=dict(dog=('w4', 'w3', 'w2'), ear='w1', tongue='r1'),
                         shadows=[(15.5, 43.5, 5.2, 2.0), (25.0, 43.5, 4.6, 1.6)],
                         idle_items=[('front', I.dog(False))], walk_items=[('front', I.dog(True))]),
    'mayor': dict(tw=10, hat='top', hat_ramp=('s1', 's0', 's0'), hat2=('r1', 'r1', 'r0'),
                  hair=('s2', 's2', 's1'), beard='mustache', top=('k', 'k', 's2'),
                  over='coat', over_ramp=('b1', 'b0', 'b0'), acc='sash', acc_ramp=('r1', 'r1', 'r0'),
                  bottom=('s0', 's0', 's0'), shoe=('w1', 'w1', 'w0')),
}

if __name__ == '__main__':
    only = sys.argv[1:]
    for name, spec in CHARS.items():
        if only and name not in only:
            continue
        standard_set(name, Body(spec))
        print('built', name)
