# Bang Taf — "Bank dah lulus loan kereta = kau mampu?" (video #3, bahan marketing, plat nombor diblur)
OUTRO = ("FOLLOW *Bang Taf*", "Semakan kelayakan PERCUMA • Link di bio")
OUTRO_BG = ('x50', 60)
P = [
 # ---------------- HOOK
 ('A',   0.52,   2.45, "Aku nak tanya *satu soalan*.", dict(z=1.0, z2=1.05, nocap=True)),
 ('A',   4.33,   9.62, "Kalau bank dah *luluskan* loan kereta kau, maksudnya kau dah *mampu* beli kereta tu ke?", dict(z=1.0, z2=1.08, nocap=True)),
 ('A',  11.73,  13.00, "{Tak semestinya.}", dict(z=1.25, nocap=True, shake=8, musicstop=0.9)),
 # ---------------- PENGALAMAN
 ('A',  20.66,  24.38, "Aku cakap macam ni sebab dalam dunia *jual kereta*,", dict(z=1.0, z2=1.05)),
 ('A',  24.80,  27.18, "aku dah jumpa macam-macam jenis *pelanggan* dah.", dict(layout='blur')),
 ('A',  29.00,  33.66, "Ada yang gaji *RM3,000* nak beli kereta *RM80,000*.", dict(layout='pip')),
 ('A',  34.40,  41.62, "Ada yang gaji *RM5,000* tapi masih fikir banyak kali sebelum nak tukar kereta.", dict(layout='pip')),
 ('A',  42.74,  48.70, "Dan ada juga yang sebenarnya *layak* beli kereta mahal tapi dia pilih kereta yang lebih rendah.", dict(layout='pip')),
 # ---------------- POINT
 ('A',  57.17,  59.50, "Korang tahu apa *beza* dia?", dict(z=1.2, riser=True)),
 ('A',  60.50,  65.60, "Orang yang *bijak* bukan semestinya orang yang mampu beli kereta {paling mahal},", dict(z=1.0, z2=1.06)),
 ('A',  67.11,  75.95, "tapi orang yang tahu berapa banyak duit yang dia *patut keluarkan* untuk sebuah kereta tanpa {korbankan} kehidupan sendiri.", dict(z=1.12)),
 ('A',  78.31,  85.80, "Sebab lepas bayar kereta, kau masih lagi nak kena bayar *rumah*, *makan*, *minyak*, *toll*, *servis* dan macam-macam lagi guys.", dict(layout='pip')),
 ('A',  90.98,  95.10, "Sebab tu kalau kau tanya aku sebagai *sales advisor Proton*,", dict(z=1.0)),
 ('A',  95.95, 100.50, "aku lebih suka customer aku bayar kereta yang dia *selesa* nak bayar setiap bulan.", dict(z=1.0)),
 ('A', 100.62, 104.85, "Daripada dia beli kereta mahal-mahal tapi setiap hujung bulan kena {ikat perut}.", dict(z=1.15, z2=1.25)),
 # ---------------- PENUTUP + CTA
 ('A', 110.44, 112.45, "*Ingat* satu benda,", dict(z=1.25, nocap=True, riser=True)),
 ('A', 112.68, 118.50, "*Bank* tengok kelayakan kau, tapi kau sendiri kena tengok *kemampuan hidup* kau macam mana.", dict(layout='pip')),
 ('A', 119.51, 121.80, "Macam mana, korang *setuju* tak dengan video ni?", dict(z=1.1)),
 ('A', 121.85, 125.20, "Kalau setuju, boleh *komen*, *like* and *share*.", dict(z=1.0)),
 ('A', 125.95, 130.60, "Nak buat *semakan kelayakan percuma*, boleh terus tekan *beg biru* ataupun *link di bio*.", dict(z=1.0)),
]

O = [
 # hook
 ('title', ('A', 0.52), ('A', 9.62), dict(lines=["Bank *LULUS* loan,", "maksudnya kau", "*MAMPU* beli kereta?"], sfx='whoosh')),
 ('banner', ('A', 11.73), ('A', 13.00), dict(text="❌ TAK SEMESTINYA", y=1380, sfx='boom')),
 # pengalaman (B-roll: urusan & pelanggan Bang Taf)
 ('broll', ('A', 22.55), ('A', 24.38), dict(name='deal', maxf=46, sfx='whoosh')),  # source has a white transition after frame ~50
 ('collage', ('A', 24.80), ('A', 27.18), dict(items=[('cust1', ('A', 24.85)), ('cust2', ('A', 25.25)), ('cust3', ('A', 25.60)), ('cust4', ('A', 25.95))], sfx='whoosh')),
 ('list', ('A', 29.00), ('A', 48.70), dict(title="Pelanggan yang aku jumpa", fs=40, y=390, items=[
     ("💸", "Gaji *RM3,000* → kereta *RM80,000*", ('A', 30.2)),
     ("🤔", "Gaji *RM5,000*, fikir banyak kali", ('A', 35.9)),
     ("😎", "*Layak* mahal, pilih lebih rendah", ('A', 44.4))])),
 # point
 ('sticker', ('A', 57.17), ('A', 59.50), dict(emoji="🤔", x=850, y=480, size=170, sfx='pop')),
 ('strike', ('A', 62.90), ('A', 65.60), dict(emoji="💰", text="Mampu beli kereta {paling mahal}", fs=46, y=1560, strike_at=('A', 64.9), sfx='pop')),
 ('broll', ('A', 68.60), ('A', 73.50), dict(name='s70', sfx='whoosh')),
 ('chip', ('A', 70.90), ('A', 73.50), dict(emoji="💡", text="Tahu berapa *patut keluarkan*", y=1560, sfx='ding')),
 ('chip', ('A', 73.55), ('A', 75.95), dict(emoji="⚖️", text="Tanpa *korbankan* hidup sendiri", y=1560, sfx='pop')),
 ('bills', ('A', 78.31), ('A', 85.80), dict(title="Lepas bayar kereta, kena bayar:", y=400, more=('A', 84.6), items=[
     ("🏠", "Rumah", ('A', 80.96)), ("🍛", "Makan", ('A', 82.28)), ("⛽", "Minyak", ('A', 82.92)), ("🛣️", "Toll", ('A', 83.25)), ("🔧", "Servis", ('A', 83.86))])),
 ('broll', ('A', 93.25), ('A', 95.10), dict(name='sale', sfx='whoosh')),
 ('broll', ('A', 96.60), ('A', 100.50), dict(name='x50', sfx='whoosh')),
 ('chip', ('A', 98.90), ('A', 100.50), dict(emoji="✅", text="Bayar yang *selesa* setiap bulan", y=1560, sfx='ding')),
 ('chip', ('A', 103.10), ('A', 104.85), dict(emoji="❌", text="Hujung bulan *ikat perut*", y=1560)),
 ('sticker', ('A', 104.10), ('A', 104.85), dict(emoji="😩", x=840, y=480, size=170, sfx='wahwah')),
 # penutup
 ('banner', ('A', 110.44), ('A', 112.45), dict(text="💡 INGAT SATU BENDA", color='gold', y=1380, sfx='ding')),
 ('cmp2', ('A', 112.68), ('A', 118.50), dict(y=640, items=[
     ('🏦', 'Bank tengok', 'KELAYAKAN', (40, 110, 230), ('A', 113.1)),
     ('🙋', 'Kau kena tengok', 'KEMAMPUAN HIDUP', (30, 150, 80), ('A', 116.3))], sfx='whoosh')),
 ('sticker', ('A', 120.30), ('A', 121.80), dict(emoji="💬", x=850, y=480, size=160, sfx='pop')),
 ('chips', ('A', 123.20), ('A', 125.20), dict(row=True, y=1560, items=[("💬", "Komen", ('A', 123.2)), ("❤️", "Like", ('A', 124.3)), ("🔁", "Share", ('A', 124.86))])),
 ('broll', ('A', 125.95), ('A', 130.60), dict(name='drive', sfx='whoosh')),
 ('chips', ('A', 126.60), ('A', 130.60), dict(y=430, gap=120, fs=46, items=[
     ("✅", "Semakan kelayakan *PERCUMA*", ('A', 126.6)), ("👜", "Tekan *beg biru*", ('A', 128.3)), ("🔗", "*Link di bio*", ('A', 129.8))])),
]
