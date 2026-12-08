# Bang Taf — video #4 "Gaji besar tapi loan tak lulus? 3 sebab" (edit penuh: tips + motion graphics)
OUTRO = ("FOLLOW *Bang Taf*", "Tips loan & kereta Proton")
OUTRO_T = 6.0

P = [
 ('A',  0.78,  3.16, "Okay guys, so korang *gaji* dah *besar*", dict(z=1.12, z2=1.22, nocap=True)),
 ('A',  3.16,  7.60, "tapi dah *apply* banyak dengan *SA,* dengan *bank*", dict(z=1.12, z2=1.18)),
 ('A',  7.90,  9.25, "tapi tak {lulus-lulus.}", dict(z=1.35, nocap=True, shake=7)),
 ('A',  9.70, 10.50, "*Kenapa?*", dict(z=1.6, nocap=True, musicstop=0.7, notighten=True)),
 ('A', 10.66, 12.75, "*Tiga sebab* ni korang kena tahu.", dict(layout='pip', riser=True)),
 ('A', 12.75, 14.91, "Ramai yang {tak tahu,} ia *nombor dua.*", dict(layout='pip')),
]

O = [
 ('title', ('A', 0.78), ('A', 3.16), dict(lines=["Gaji dah *BESAR,*", "tapi loan", "*TAK LULUS?*"], sfx='whoosh')),
 ('sticker', ('A', 2.55), ('A', 3.16), dict(emoji="💰", x=850, y=560, size=150, sfx='kaching')),
 ('chips', ('A', 3.20), ('A', 7.60), dict(y=360, gap=96, fs=40, items=[
     ("💰", "Gaji dah *besar*", ('A', 3.20)),
     ("🤝", "Apply dengan *SA*", ('A', 6.30)),
     ("🏦", "Apply dengan *bank*", ('A', 7.20))])),
 ('stamp', ('A', 8.30), ('A', 9.25), dict(text="TAK LULUS", sfx='boom')),
 ('sticker', ('A', 8.70), ('A', 9.25), dict(emoji="😭", x=830, y=560, size=170, sfx='wahwah')),
 ('banner', ('A', 9.72), ('A', 10.50), dict(text="🤔 KENAPA?", color='gold', y=1400, sfx='scratch')),
 ('three', ('A', 10.80), ('A', 14.91), dict(y=600, title="*3 SEBAB* loan tak lulus",
     items=[(1, ('A', 10.85)), (2, ('A', 11.00)), (3, ('A', 11.15))], hl=('A', 14.40),
     chip="Ramai *tak tahu!*", chip_at=('A', 12.95),
     sfxs=[(('A', 10.85), 'pop'), (('A', 11.00), 'pop'), (('A', 11.15), 'pop'), (('A', 12.95), 'pop'), (('A', 14.40), 'ding')])),
]
