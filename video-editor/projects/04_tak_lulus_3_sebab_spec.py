# Bang Taf — video #4 FULL: "Gaji besar tapi loan tak lulus? 3 sebab" (IMG_1473 + 1474 + 1475 + 1476)
OUTRO = ("FOLLOW *Bang Taf*", "Semakan kelayakan • Tekan beg biru")
OUTRO_T = 6.0

P = [
 # ---- hook (IMG_1473)
 ('A',  0.78,  3.16, "Okay guys, so korang *gaji* dah *besar*", dict(z=1.12, z2=1.22, nocap=True)),
 ('A',  3.16,  7.60, "tapi dah *apply* banyak dengan *SA,* dengan *bank*", dict(z=1.12, z2=1.18)),
 ('A',  7.90,  9.25, "tapi tak {lulus-lulus.}", dict(z=1.35, nocap=True, shake=7)),
 ('A',  9.70, 10.50, "*Kenapa?*", dict(z=1.6, nocap=True, musicstop=0.7, notighten=True)),
 ('A', 10.66, 12.75, "*Tiga sebab* ni korang kena tahu.", dict(layout='pip', riser=True)),
 ('A', 12.75, 14.91, "Ramai yang {tak tahu,} yang *nombor dua.*", dict(layout='pip')),
 # ---- sebab 1 (IMG_1474)
 ('B',  0.90,  2.90, "Ok, yang *pertama,*", dict(z=1.25, nocap=True)),
 ('B',  2.95,  7.80, "Korang kena cek dulu korang punya status *CCRIS* korang dengan *CTOS.*", dict(layout='pip')),
 ('B',  8.27, 14.10, "Takut-takut ada loan sebelum ni yang korang apply tapi ada {tunggakan.}", dict(z=1.05, z2=1.15)),
 # ---- sebab 2 (IMG_1475)
 ('C',  0.95,  2.80, "Yang *kedua,*", dict(z=1.25, nocap=True)),
 ('C',  3.20,  5.70, "ramai orang buat tapi dia tak *perasan,*", dict(z=1.05)),
 ('C',  5.70,  9.10, "iaitu *apply banyak SA* guys.", dict(z=1.2, z2=1.28)),
 ('C',  9.55, 12.45, "Korang submit {bersepah} korang punya dokumen.", dict(z=1.0, z2=1.06)),
 ('C', 12.45, 18.60, "SA A, SA B, SA C, semua SA korang bagi korang punya *dokumen.*", dict(layout='pip')),
 # ---- sebab 3 (IMG_1476)
 ('D',  2.62,  3.62, "Yang *ketiga,*", dict(z=1.25, nocap=True)),
 ('D',  3.62,  7.00, "ramai orang tak perasan tahu, iaitu *SP letter.*", dict(z=1.05, z2=1.15)),
 ('D',  7.55, 15.55, "Jadi korang nak beli barang, belum gaji lagi, korang buat loan dengan *SP letter* tu, lepas tu {sangkut bayar.}", dict(layout='pip')),
 ('D', 15.45, 17.34, "Itulah *puncanya* kadang-kadang.", dict(layout='pip')),
 ('D', 17.36, 22.60, "Gaji dah *besar* dah guys, *RM3,000,* *RM4,000,* *RM5,000* tapi {tak lepas kereta.}", dict(z=1.05, z2=1.12)),
 ('D', 22.95, 29.40, "So mana yang nak *Bang Taf* bantu buat *semakan kelayakan,* korang boleh terus tekan *beg biru* dekat bawah sekarang guys.", dict(z=1.0, z2=1.08)),
 ('D', 30.12, 32.70, "Jangan lupa *follow* and *share* video ni guys.", dict(z=1.12)),
]

O = [
 # hook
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
 # sebab 1
 ('banner', ('B', 1.95), ('B', 2.90), dict(text="1️⃣ SEBAB PERTAMA", color='gold', y=1400, sfx='whoosh')),
 ('icons', ('B', 3.00), ('B', 7.80), dict(y=360, title="Cek status *dulu*", items=[
     ("🏦", "CCRIS", ('B', 5.75)), ("📋", "CTOS", ('B', 7.25))])),
 ('banner', ('B', 13.15), ('B', 14.10), dict(text="⚠️ Loan lama ada TUNGGAKAN", y=400, sfx='boom')),
 ('sticker', ('B', 13.30), ('B', 14.10), dict(emoji="😬", x=850, y=620, size=150)),
 # sebab 2
 ('banner', ('C', 1.00), ('C', 2.80), dict(text="2️⃣ SEBAB KEDUA", color='gold', y=1400, sfx='whoosh')),
 ('sticker', ('C', 5.00), ('C', 5.70), dict(emoji="🤦", x=840, y=600, size=160, sfx='pop')),
 ('banner', ('C', 6.95), ('C', 9.10), dict(text="❌ APPLY BANYAK SA", y=400, sfx='boom')),
 ('rain', ('C', 10.45), ('C', 12.45), dict(emoji="📄", sfx='whoosh')),
 ('icons', ('C', 12.48), ('C', 18.60), dict(y=360, title="Dokumen bagi *semua SA*", items=[
     ("👔", "SA A", ('C', 12.55)), ("👔", "SA B", ('C', 14.60)), ("👔", "SA C", ('C', 15.15))])),
 # sebab 3
 ('banner', ('D', 2.66), ('D', 3.62), dict(text="3️⃣ SEBAB KETIGA", color='gold', y=1400, sfx='whoosh')),
 ('banner', ('D', 6.00), ('D', 7.00), dict(text="📝 SP LETTER", color='gold', y=400, sfx='ding')),
 ('list', ('D', 7.60), ('D', 15.50), dict(title="Apa jadi dengan *SP letter*", fs=44, y=330, items=[
     ("🛍️", "Nak beli barang, *belum gaji*", ('D', 7.70)),
     ("📝", "Buat loan guna *SP letter*", ('D', 10.90)),
     ("😰", "Lepas tu *sangkut bayar*", ('D', 14.04))])),
 ('three', ('D', 15.50), ('D', 17.34), dict(y=600, title="*3 SEBAB* loan tak lulus",
     labels=["*CCRIS* & *CTOS*", "Apply *banyak SA*", "*SP letter*"],
     items=[(1, ('D', 15.55)), (2, ('D', 15.70)), (3, ('D', 15.85))],
     sfxs=[(('D', 15.55), 'pop'), (('D', 15.70), 'pop'), (('D', 15.85), 'pop')])),
 ('chips', ('D', 18.55), ('D', 21.40), dict(row=True, y=380, fs=40, items=[
     ("💰", "RM3,000", ('D', 18.60)), ("💰", "RM4,000", ('D', 19.38)), ("💰", "RM5,000", ('D', 19.95))])),
 ('sticker', ('D', 21.45), ('D', 22.60), dict(emoji="🚗", x=540, y=430, size=190, cross=True, sfx='boom')),
 ('chips', ('D', 25.30), ('D', 29.40), dict(y=380, gap=110, fs=44, items=[
     ("✅", "Semakan *kelayakan*", ('D', 25.40)), ("👜", "Tekan *beg biru*", ('D', 27.70))])),
 ('sticker', ('D', 28.50), ('D', 29.40), dict(emoji="👇", x=170, y=1560, size=150, sfx='pop')),
 ('chips', ('D', 30.80), ('D', 32.70), dict(row=True, y=380, fs=44, items=[
     ("🔔", "Follow", ('D', 30.86)), ("🔁", "Share", ('D', 31.62))])),
]
