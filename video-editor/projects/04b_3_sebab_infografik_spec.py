# Bang Taf — video #4 INFOGRAFIK (voice-over sahaja, tiada muka): "Gaji besar tapi loan tak lulus? 3 sebab"
OUTRO = ("FOLLOW *Bang Taf*", "Semakan kelayakan • Tekan beg biru")
G = dict(layout='gfx')
OUTRO_CHAR = 'ok'
def g(**k): d = dict(G); d.update(k); return d

P = [
 # ---- hook
 ('A',  0.78,  3.16, "Okay guys, so korang *gaji* dah *besar*", g()),
 ('A',  3.16,  7.60, "tapi dah *apply* banyak dengan *SA,* dengan *bank*", g()),
 ('A',  7.90,  9.25, "tapi tak {lulus-lulus.}", g(shake=10)),
 ('A',  9.70, 10.50, "*Kenapa?*", g(nocap=True, musicstop=0.7, notighten=True, shake=6)),
 ('A', 10.66, 12.75, "*Tiga sebab* ni korang kena tahu.", g(riser=True)),
 ('A', 12.75, 14.91, "Ramai yang {tak tahu,} yang *nombor dua.*", g()),
 # ---- sebab 1
 ('B',  0.90,  2.90, "Ok, yang *pertama,*", g(nocap=True)),
 ('B',  2.95,  7.80, "Korang kena cek dulu korang punya status *CCRIS* korang dengan *CTOS.*", g()),
 ('B',  8.27, 14.10, "Takut-takut ada loan sebelum ni yang korang apply tapi ada {tunggakan.}", g()),
 # ---- sebab 2
 ('C',  0.95,  2.80, "Yang *kedua,*", g(nocap=True)),
 ('C',  3.20,  5.70, "ramai orang buat tapi dia tak *perasan,*", g()),
 ('C',  5.70,  9.10, "iaitu *apply banyak SA* guys.", g()),
 ('C',  9.55, 12.45, "Korang submit {bersepah} korang punya dokumen.", g()),
 ('C', 12.45, 18.60, "SA A, SA B, SA C, semua SA korang bagi korang punya *dokumen.*", g()),
 # ---- sebab 3
 ('D',  2.62,  3.62, "Yang *ketiga,*", g(nocap=True)),
 ('D',  3.62,  7.00, "ramai orang tak perasan tahu, iaitu *SP letter.*", g()),
 ('D',  7.55, 15.45, "Jadi korang nak beli barang, belum gaji lagi, korang buat loan dengan *SP letter* tu, lepas tu {sangkut bayar.}", g()),
 ('D', 15.45, 17.34, "Itulah *puncanya* kadang-kadang.", g()),
 ('D', 17.36, 22.60, "Gaji dah *besar* dah guys, *RM3,000,* *RM4,000,* *RM5,000* tapi {tak lepas kereta.}", g()),
 ('D', 22.95, 29.40, "So mana yang nak *Bang Taf* bantu buat *semakan kelayakan,* korang boleh terus tekan *beg biru* dekat bawah sekarang guys.", g()),
 ('D', 30.12, 32.70, "Jangan lupa *follow* and *share* video ni guys.", g()),
]

O = [
 # ---------------- hook
 ('big', ('A', 0.80), ('A', 3.16), dict(y=760, items=[
     ("Gaji dah", 120, ('A', 1.95)), ("*BESAR*", 190, ('A', 2.70))], sfxs=[(('A', 1.95), 'pop'), (('A', 2.70), 'pop')])),
 ('char', ('A', 0.80), ('A', 3.16), dict(name='yes', sfx='kaching')),
 ('char', ('A', 3.20), ('A', 7.60), dict(name='phone', sfx='pop')),
 ('chips', ('A', 3.20), ('A', 7.60), dict(y=600, gap=160, fs=62, items=[
     ("💰", "Gaji dah *besar*", ('A', 3.20)),
     ("🤝", "Apply dengan *SA*", ('A', 6.30)),
     ("🏦", "Apply dengan *bank*", ('A', 7.20))])),
 ('stamp', ('A', 8.25), ('A', 9.25), dict(text="TAK LULUS", y=820, sfx='boom')),
 ('char', ('A', 8.40), ('A', 9.25), dict(name='shock', w=400, sfx='wahwah')),
 ('char', ('A', 9.70), ('A', 10.50), dict(name='shrug', y=620, w=520)),
 ('big', ('A', 9.72), ('A', 10.50), dict(y=1060, items=[("*KENAPA?*", 170, ('A', 9.72))], sfx='scratch')),
 ('three', ('A', 10.80), ('A', 14.91), dict(y=720, title="*3 SEBAB* loan tak lulus",
     items=[(1, ('A', 10.85)), (2, ('A', 11.00)), (3, ('A', 11.15))], hl=('A', 14.40),
     chip="Ramai *tak tahu!*", chip_at=('A', 12.95),
     sfxs=[(('A', 10.85), 'pop'), (('A', 11.00), 'pop'), (('A', 11.15), 'pop'), (('A', 12.95), 'pop'), (('A', 14.40), 'ding')])),
 ('char', ('A', 10.80), ('A', 14.40), dict(name='think')),
 ('char', ('A', 14.40), ('A', 14.91), dict(name='idea')),
 # ---------------- sebab 1
 ('bigsec', ('B', 0.92), ('B', 2.90), dict(n=1, label="PERTAMA", sfx='whoosh', sfxs=[(('B', 1.10), 'boom')])),
 ('icons', ('B', 3.00), ('B', 7.80), dict(y=560, tfs=70, tw=330, title="Cek status *dulu*", items=[
     ("🏦", "CCRIS", ('B', 5.75)), ("📋", "CTOS", ('B', 7.25))], sfxs=[(('B', 5.75), 'pop'), (('B', 7.25), 'pop')])),
 ('char', ('B', 3.00), ('B', 7.80), dict(name='laptop', sfx='pop')),
 ('char', ('B', 8.30), ('B', 14.10), dict(name='shock', y=520, w=400, sfx='pop')),
 ('chip', ('B', 9.85), ('B', 14.10), dict(emoji="💳", text="Loan *sebelum ni*", y=830, fs=64, sfx='pop')),
 ('banner', ('B', 13.15), ('B', 14.10), dict(text="⚠️ ADA TUNGGAKAN!", y=1040, fs=72, sfx='boom')),
 # ---------------- sebab 2
 ('bigsec', ('C', 0.97), ('C', 2.80), dict(n=2, label="KEDUA", sfx='whoosh', sfxs=[(('C', 1.15), 'boom')])),
 ('big', ('C', 3.25), ('C', 5.70), dict(y=720, items=[
     ("Ramai orang *buat*", 100, ('C', 3.30)), ("tapi {tak perasan}", 100, ('C', 4.95))], sfxs=[(('C', 3.30), 'pop')])),
 ('char', ('C', 4.90), ('C', 5.70), dict(name='stress', sfx='boing')),
 ('char', ('C', 5.75), ('C', 9.10), dict(name='phone', y=600, w=420, sfx='pop')),
 ('banner', ('C', 6.95), ('C', 9.10), dict(text="❌ APPLY BANYAK SA", y=960, fs=72, sfx='boom')),
 ('rain', ('C', 10.40), ('C', 12.45), dict(emoji="📄", sfx='whoosh')),
 ('big', ('C', 9.60), ('C', 12.45), dict(y=820, items=[
     ("Submit dokumen", 96, ('C', 10.10)), ("{BERSEPAH!}", 150, ('C', 10.50))], sfxs=[(('C', 10.10), 'pop')])),
 ('icons', ('C', 12.48), ('C', 18.60), dict(y=520, tfs=62, tw=290, title="Dokumen bagi *semua SA*", items=[
     ("👔", "SA A", ('C', 12.55)), ("👔", "SA B", ('C', 14.60)), ("👔", "SA C", ('C', 15.15))],
     sfxs=[(('C', 12.55), 'pop'), (('C', 14.60), 'pop'), (('C', 15.15), 'pop')])),
 ('sticker', ('C', 15.90), ('C', 18.60), dict(emoji="📄", x=540, y=1100, size=200, sfx='pop')),
 # ---------------- sebab 3
 ('bigsec', ('D', 2.64), ('D', 3.62), dict(n=3, label="KETIGA", sfx='whoosh', sfxs=[(('D', 2.80), 'boom')])),
 ('big', ('D', 3.66), ('D', 7.00), dict(y=620, items=[("Ramai *tak perasan*", 96, ('D', 3.70))], sfxs=[(('D', 3.70), 'pop')])),
 ('char', ('D', 3.66), ('D', 7.00), dict(name='think', sfx='pop')),
 ('banner', ('D', 6.00), ('D', 7.00), dict(text="📝 SP LETTER", color='gold', y=950, fs=90, sfx='ding')),
 ('list', ('D', 7.60), ('D', 15.45), dict(title="Apa jadi dengan *SP letter*", fs=48, y=470, items=[
     ("🛍️", "Nak beli barang, *belum gaji*", ('D', 7.70)),
     ("📝", "Buat loan guna *SP letter*", ('D', 10.90)),
     ("😰", "Lepas tu *sangkut bayar*", ('D', 14.04))])),
 ('char', ('D', 14.04), ('D', 15.45), dict(name='stress', sfx='wahwah')),
 ('char', ('D', 15.48), ('D', 17.34), dict(name='idea', y=1185, w=390, sfx='ding')),
 ('three', ('D', 15.48), ('D', 17.34), dict(y=780, title="*3 SEBAB* loan tak lulus",
     labels=["*CCRIS* & *CTOS*", "Apply *banyak SA*", "*SP letter*"],
     items=[(1, ('D', 15.55)), (2, ('D', 15.70)), (3, ('D', 15.85))],
     sfxs=[(('D', 15.55), 'pop'), (('D', 15.70), 'pop'), (('D', 15.85), 'pop')])),
 ('big', ('D', 17.38), ('D', 22.60), dict(y=520, items=[("Gaji dah *besar*", 100, ('D', 17.40))])),
 ('chips', ('D', 18.55), ('D', 22.60), dict(y=700, gap=130, fs=56, items=[
     ("💰", "RM3,000", ('D', 18.60)), ("💰", "RM4,000", ('D', 19.38)), ("💰", "RM5,000", ('D', 19.95))])),
 ('char', ('D', 17.40), ('D', 21.40), dict(name='car', w=470, sfx='pop')),
 ('char', ('D', 21.40), ('D', 22.60), dict(name='shrug', w=460)),
 ('sticker', ('D', 21.40), ('D', 22.60), dict(emoji="🚗", x=870, y=1010, size=170, cross=True, sfx='boom')),
 ('big', ('D', 23.00), ('D', 29.40), dict(y=500, items=[("Nak *Bang Taf* bantu?", 92, ('D', 23.40))], sfxs=[(('D', 23.40), 'pop')])),
 ('chips', ('D', 25.30), ('D', 29.40), dict(y=760, gap=160, fs=60, items=[
     ("✅", "Semakan *kelayakan*", ('D', 25.40)), ("👜", "Tekan *beg biru*", ('D', 27.70))])),
 ('char', ('D', 23.00), ('D', 29.40), dict(name='check', sfx='pop')),
 ('sticker', ('D', 28.50), ('D', 29.40), dict(emoji="👇", x=150, y=1260, size=170, sfx='pop')),
 ('chips', ('D', 30.20), ('D', 32.70), dict(row=True, dx=380, y=760, fs=64, items=[
     ("🔔", "Follow", ('D', 30.86)), ("🔁", "Share", ('D', 31.62))])),
 ('char', ('D', 30.20), ('D', 32.70), dict(name='thumbs', sfx='pop')),
]
