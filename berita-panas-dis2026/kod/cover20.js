/* cover TikTok: semua yang penting dalam y 240..1680 (potongan grid 3:4) */
const CB=1470;
const CVS={
6:{bg:'red',st:['shock',300],a:'DUIT RM100',b:'LUPUT 31 DIS!',c:'CHECK MYKAD KORANG',p:()=>mykad(590,1010,440,2,{lap:0})},
7:{bg:'navy',st:['point',270,620],a:'PROTON S70 RS',b:'REBAT RM5,000',c:'TAMAT 31 DISEMBER',p:()=>{s70(790,1530,1120,2);txt('gambar hiasan: S70 biasa',800,985,32,{font:'PJS',fill:'#fff'})}},
8:{bg:'gold',st:['shock',300],a:'MAYBANK2U',b:'TAK BOLEH BUKA?',c:'BUKAN LINE KORANG ROSAK',p:()=>laptop(600,1090,430,2,(w,h)=>{g.strokeStyle=COL.gold;g.lineWidth=20;g.beginPath();g.arc(w/2,h*.4,52,.4,5);g.stroke();txt('tak dapat dibuka',w/2,h*.86,38,{font:'PJS',fill:LN})})},
9:{bg:'navy',st:['stress',290],a:'"SAYA DARI BANK"',b:'LETAK TELEFON!',c:'ITU SCAMMER',p:()=>troll(820,1470,1.35,2)},
10:{bg:'red',st:['shock',300],a:'MASUK SINGAPURA',b:'RM161 SEHARI!',c:'S$50 MULAI 1 JANUARI',p:()=>{jalan(0,1370,110);car(580,1210,.58,COL.gold,0)}},
11:{bg:'cream',st:['think',290],a:'ADA SAMAN JPJ?',b:'TAK BOLEH BALIK!',c:'KERETA SINGAPURA, 4 JANUARI',p:()=>{jalan(0,1370,110);car(520,1240,.5,COL.red,0);palang(970,1420,9,0,440)}},
12:{bg:'gold',st:['yes',290],a:'PELEPASAN CUKAI',b:'NAIK RM12,000',c:'TENGOK SLIP GAJI KORANG',p:()=>slip(640,1000,370,3,[['Gaji','RM ...',0],['Cukai','TURUN?',0,COL.green],['Bersih','NAIK?',0,COL.green]],{h:430})},
13:{bg:'red',st:['think',290],a:'DUIT KWSP',b:'CUKUP RM300K?',c:'SASARAN BARU UMUR 60',p:()=>tabung(660,980,330,2,.5)},
14:{bg:'navy',st:['stress',290],a:'NAK BELI KERETA',b:'HILANG RM109,750',c:'JANGAN KENA MACAM NI',p:()=>kain(580,1260,.56,0)},
15:{bg:'cream',st:['smug',290],a:'SAMAN RM500',b:'BUKAN ESOK!',c:'MULA TAHUN 2029',p:()=>cal(630,1020,370,'2029','TAHUN',9)},
16:{bg:'gold',st:['idea',280],a:'SETTLE LOAN AWAL',b:'JIMAT KE TAK?',c:'TANYA BANK 2 BENDA NI',p:()=>tabung(680,980,320,2,.85)},
17:{bg:'red',st:['stress',290],a:'LOAN KERETA',b:'KENA REJECT!',c:'JANGAN APPLY LAGI DULU',p:()=>slip(640,1000,370,3,[['Nama','...',0],['Kereta','...',0],['Status','REJECT',0,COL.red]],{tajuk:'BORANG LOAN',h:430})},
18:{bg:'navy',st:['shock',300],a:'KERETA BANJIR',b:'TAK COVER?!',c:'CHECK SPECIAL PERILS',p:()=>{hujan(1.3);car(570,1180,.58,COL.red,0);airC(1330)}},
19:{bg:'gold',st:['yes',290],a:'TOL SEPARUH HARGA',b:'4 & 5 FEBRUARI',c:'BALIK KAMPUNG CNY',p:()=>{jalan(0,1370,110);car(520,1240,.5,COL.red,0);palang(970,1420,9,1,400)}},
20:{bg:'cream',st:['yes',290],a:'GAJI MINIMUM',b:'RM2,000!',c:'BUKAN SEMUA ORANG DAPAT',p:()=>cal(630,1020,370,'2027','JUN',9)},
21:{bg:'red',st:['think',290],a:'METER KERETA',b:'KENA PUSING?',c:'CARA NAK KESAN',p:()=>{odo(600,1000,400,40000,2);car(570,1240,.56,COL.cream,0)}},
22:{bg:'navy',st:['shock',300],a:'MYVI BARU',b:'BILA KELUAR?',c:'JANGAN BAYAR DEPOSIT DULU',p:()=>kain(580,1260,.56,0)},
23:{bg:'gold',st:['shock',300],a:'KERETA EV DAH',b:'KENA ROAD TAX!',c:'ADA YANG BAWAH RM100',p:()=>cas(870,1450,1,2)},
24:{bg:'cream',st:['shock',300],a:'KUOTA PETROL',b:'ORANG LAIN GUNA?',c:'CARA CHECK BUDI95',p:()=>pam(770,1460,.92,2,'1.99')},
25:{bg:'red',st:['point',290],a:'MEMANDU MABUK',b:'BAYAR MANGSA!',c:'CADANGAN, BELUM LULUS',p:()=>tukul(760,1420,1.05,.95)}};
Object.assign(CVS,{
26:{bg:'red',st:['shock',290],a:'PROTON X30',b:'DAH SAH!',c:'HARGA BILA PULAK?',p:()=>suv(540,1290,.62,'#fff',0,1)},
27:{bg:'gold',st:['shrug',300],a:'KERETA HYBRID',b:'KENA CAS KE?',c:'PROTON X30 HYBRID',p:()=>cas(850,1460,.98,2)},
28:{bg:'navy',st:['shock',540,600],a:'X30 LAWAN',b:'ATIVA!',c:'SIAPA MENANG?',p:()=>{suv(-30,1340,.44,'#fff',0,1);g.save();g.translate(1110,0);g.scale(-1,1);suv(0,1340,.44,COL.red,0);g.restore()}},
29:{bg:'red',st:['yes',300],a:'PROTON JUAL',b:'215,642 KERETA',c:'REKOD SAGA PECAH!',p:()=>car(560,1300,.6,COL.gold,0)},
30:{bg:'gold',st:['shock',290],a:'3 KERETA BARU',b:'PROTON 2027',c:'KORANG TUNGGU MANA?',p:()=>kain(590,1330,.56,2)},
31:{bg:'red',st:['stress',300],a:'ROAD TAX MyEG',b:'DAH TAK BOLEH!',c:'4 CARA LAIN',p:()=>phone(680,960,290,2,(w,h)=>{rr(14,14,w-28,90,[32,32,0,0],COL.navy);txt('RENEW',w/2,82,58);tick(w/2,h*.5,80,false);txt('GAGAL',w/2,h*.82,80,{fill:COL.red})},{rot:.06})},
32:{bg:'navy',st:['stress',300],a:'LESEN MATI?',b:'RM1.99 HILANG!',c:'CHECK LESEN KORANG',p:()=>pam(780,1470,.92,2,'3++',{col:COL.red})},
33:{bg:'gold',st:['think',300],a:'RON95 KE RON97?',b:'BEZA RM68!',c:'MANA PATUT ISI?',p:()=>{pam(690,1470,.74,2,'95',{l:'RON95',col:'#D9A400'});pam(925,1470,.74,2,'97',{l:'RON97',col:COL.green})}},
34:{bg:'red',st:['stress',290],a:'JANGAN BAGI AI',b:'AKAUN BANK!',c:'PESAN BANK NEGARA',p:()=>robot(800,1460,1.05,2)},
35:{bg:'gold',st:['yes',300],a:'STR 2027',b:'BILA MASUK?',c:'JAWAPAN JUJUR',p:()=>cal(650,1030,350,'?','2027',2)}});
const airC=y=>{for(const[o,a,c]of[[0,20,'#2F6FA8'],[44,16,'#3F8CCB']]){g.fillStyle=c;g.beginPath();g.moveTo(0,CB+60);for(let x=0;x<=W;x+=20)g.lineTo(x,y+o+Math.sin(x*.012+o)*a);g.lineTo(W,CB+60);g.fill()}};
window.cover20=n=>{const c=CVS[n],ink=INK[c.bg],ac=ACC[c.bg];g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.fillStyle=COL[c.bg];g.fillRect(0,0,W,H);
 g.fillStyle=c.bg=='navy'?'rgba(255,255,255,.05)':'rgba(0,0,0,.055)';for(let i=-3;i<9;i++){const x=i*240;poly([[x+470,0],[x+580,0],[x+110,CB+60],[x,CB+60]],g.fillStyle)}
 const sh=c.bg=='navy'||c.bg=='red'?'rgba(0,0,0,.45)':'rgba(0,0,0,.16)';
 const baris=(s,y,z,f)=>{txt(s,W/2+9,y+11,z,{max:980,rot:-.02,fill:sh});txt(s,W/2,y,z,{max:980,rot:-.02,fill:f})};
 c.p();img(c.st[0],c.st[1],CB+34,c.st[2]||640);
 baris(c.a,605,190,ink);baris(c.b,865,226,ac);
 img('logo',540,395,250);
 g.fillStyle=COL.black;poly([[0,CB+16],[W,CB-16],[W,H],[0,H]],COL.black);poly([[0,CB+8],[W,CB-24],[W,CB-6],[0,CB+26]],COL.gold);
 txt(c.c,W/2,1612,118,{max:900,fill:'#fff'})};
