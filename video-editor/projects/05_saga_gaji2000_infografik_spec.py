# Bang Taf — video #5 INFOGRAFIK (voice-over, stiker set baru, gambar Saga dari user — plat diblur, watermark dicrop): "Gaji RM2,000 boleh miliki Proton Saga"
OUTRO = ("FOLLOW *Bang Taf*", "Proton Saga • Tekan beg biru")
G = dict(layout='gfx')
OUTRO_CHAR = 'laugh'
def g(**k): d = dict(G); d.update(k); return d

P = [
 # ---- hook
 ('A',  1.25,  3.45, "Ok, korang bergaji *RM2,000*", g()),
 ('A',  3.45,  6.70, "nak dapatkan kereta yang *pantas,*", g()),
 ('A',  6.70,  8.20, "yang *cepat,* ada *ready stock,*", g()),
 ('A',  8.82, 10.01, "kita ada *Saga* kan.", g(riser=True)),
 # ---- gaji & bulanan
 ('A', 10.88, 14.78, "Ok, gaji *RM2,000* bersih hingga *RM1,700,*", g()),
 ('A', 15.34, 17.20, "korang dapat miliki *Saga* ni,", g()),
 ('A', 17.20, 20.97, "*monthly* dia serendah daripada *RM500* ke atas kan.", g()),
 # ---- CTA
 ('A', 21.80, 24.49, "So mana nak dapatkan kereta *Saga 1.5* ni,", g()),
 ('A', 25.04, 26.10, "ada *ready stock,*", g(nocap=True)),
 ('A', 26.10, 27.92, "boleh terus tekan *beg biru* dekat bawah.", g()),
]

O = [
 # ---------------- hook
 ('big', ('A', 1.30), ('A', 3.45), dict(y=760, items=[
     ("Gaji", 120, ('A', 2.30)), ("*RM2,000*", 190, ('A', 2.70))], sfxs=[(('A', 2.30), 'pop'), (('A', 2.70), 'kaching')])),
 ('char', ('A', 1.30), ('A', 3.45), dict(name='point', sfx='pop')),
 ('chips', ('A', 3.50), ('A', 8.20), dict(y=600, gap=160, fs=62, items=[
     ("⚡", "Kereta *pantas*", ('A', 5.62)),
     ("⏱️", "*Cepat* dapat", ('A', 6.86)),
     ("✅", "Ada *ready stock*", ('A', 7.60))])),
 ('char', ('A', 3.50), ('A', 8.20), dict(name='think', sfx='pop')),
 ('card', ('A', 8.85), ('A', 10.01), dict(img='saga_front', w=920, y=560, rot=-2, sfx='whoosh')),
 ('big', ('A', 8.85), ('A', 10.01), dict(y=420, items=[("*PROTON SAGA*", 110, ('A', 9.46))], sfxs=[(('A', 9.46), 'ding')])),
 ('char', ('A', 8.85), ('A', 10.01), dict(name='yes', y=1290, w=360, sfx='pop')),
 # ---------------- gaji & bulanan
 ('big', ('A', 10.92), ('A', 14.78), dict(y=720, items=[
     ("Gaji *RM2,000*", 110, ('A', 11.88)), ("bersih hingga", 80, ('A', 12.34)), ("*RM1,700*", 170, ('A', 13.30))],
     sfxs=[(('A', 11.88), 'pop'), (('A', 13.30), 'pop')])),
 ('char', ('A', 10.92), ('A', 14.78), dict(name='check', y=1270, w=390, sfx='pop')),
 ('big', ('A', 15.38), ('A', 17.20), dict(y=420, items=[("Boleh miliki *SAGA!*", 96, ('A', 15.58))], sfxs=[(('A', 16.36), 'ding')])),
 ('card', ('A', 15.38), ('A', 17.20), dict(img='saga_rear', w=900, y=560, rot=2, sfx='whoosh')),
 ('char', ('A', 15.38), ('A', 17.20), dict(name='thumbs', y=1300, w=330, sfx='pop')),
 ('big', ('A', 17.24), ('A', 20.97), dict(y=720, items=[
     ("*Monthly* serendah", 92, ('A', 17.26)), ("*RM500*", 200, ('A', 19.32)), ("ke atas", 80, ('A', 20.12))],
     sfxs=[(('A', 17.26), 'pop'), (('A', 19.32), 'kaching')])),
 ('char', ('A', 17.24), ('A', 19.30), dict(name='smug', y=1270, w=390, sfx='pop')),
 ('char', ('A', 19.30), ('A', 20.97), dict(name='shock', y=1270, w=380, sfx='boing')),
 # ---------------- CTA
 ('big', ('A', 21.84), ('A', 24.49), dict(y=420, items=[("Kereta *SAGA 1.5*", 100, ('A', 22.62))], sfxs=[(('A', 22.88), 'pop')])),
 ('card', ('A', 21.84), ('A', 24.49), dict(img='saga_interior', w=900, y=560, rot=-2, sfx='whoosh')),
 ('char', ('A', 21.84), ('A', 24.49), dict(name='car', y=1300, w=400, sfx='pop')),
 ('card', ('A', 25.06), ('A', 26.10), dict(img='saga_front', w=880, y=500, rot=1, sfx='whoosh')),
 ('stamp', ('A', 25.20), ('A', 26.10), dict(text="READY STOCK", y=980, sfx='boom')),
 ('char', ('A', 25.06), ('A', 26.10), dict(name='thumbs', y=1300, w=330)),
 ('chips', ('A', 26.14), ('A', 27.92), dict(y=760, gap=160, fs=66, items=[("👜", "Tekan *beg biru*", ('A', 26.56))])),
 ('char', ('A', 26.14), ('A', 27.92), dict(name='point', sfx='pop')),
 ('sticker', ('A', 27.20), ('A', 27.92), dict(emoji="👇", x=150, y=1260, size=170, sfx='pop')),
]
