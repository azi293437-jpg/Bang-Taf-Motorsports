// Data model daripada proton.com, emas.proton.com dan senarai harga rasmi e.MAS, disemak 23 Dis 2026.
// v = [varian, harga OTR Semenanjung tanpa insurans, anggaran harga dengan insurans]. Untuk ubah harga, tukar nombor di sini.
// c = warna. f = bilangan sudut gambar dalam assets/360. img = gambar tunggal.
window.MODELS = [
 {id: "saga", n: "Saga", v: [["1.5 Standard", 38990, 40397], ["1.5 Executive", 44990, 46565], ["1.5 Premium", 49990, 51706]], c: [
  {"n": "Ruby Red", "hex": "#ab271a", "f": 24},
  {"n": "Marine Blue", "hex": "#125488", "f": 24},
  {"n": "Snow White", "hex": "#f2f2f2", "f": 24},
  {"n": "Armour Silver", "hex": "#bfc0c1", "f": 24},
  {"n": "Space Grey", "hex": "#575e71", "f": 24},
 ]},
 {id: "s70", n: "S70", v: [["1.5 Lite", 59800, 61800], ["1.5 Prime", 62800, 65000], ["1.5TD Premium", 79800, 82358], ["1.5TD Flagship", 89800, 92639], ["1.5TD Flagship X", 94800, 97779]], c: [
  {"n": "Marine Blue", "hex": "#125488", "f": 24},
  {"n": "Snow White", "hex": "#f2f2f2", "f": 24},
  {"n": "Armour Silver", "hex": "#bfc0c1", "f": 24},
  {"n": "Space Grey", "hex": "#575e71", "f": 24},
  {"n": "Quartz Black", "hex": "#16171a", "f": 24},
 ]},
 {id: "s70-rs", n: "S70 RS", v: [["1.5TD Premium", 80800, 83200], ["1.5TD Sportline", 84800, 87400]], shown: "Snow White", c: [
  {"n": "Snow White", "hex": "#f2f2f2"},
  {"n": "Armour Silver", "hex": "#bfc0c1"},
  {"n": "Space Grey", "hex": "#575e71"},
  {"n": "Marine Blue", "hex": "#0d478a"},
  {"n": "Quartz Black", "hex": "#16171a"},
 ]},
 {id: "x50", n: "X50", v: [["1.5TD Executive", 89800, 92639], ["1.5TD Premium", 101800, 104976], ["1.5TD Flagship", 113300, 116785], ["Sport Edition", 113300, 116785]], c: [
  {"n": "Teal Bayou Green", "hex": "#004259", "f": 24},
  {"n": "Snow White", "hex": "#f2f2f2", "f": 24},
  {"n": "Armour Silver", "hex": "#bfc0c1", "f": 24},
  {"n": "Jet Grey", "hex": "#454442", "f": 24},
  {"n": "Quartz Black", "hex": "#16171a", "f": 24},
  {"n": "Passion Red", "hex": "#ba1b1f", "f": 24, "only": "Sport Edition"},
 ]},
 {id: "x70", n: "X70", v: [["1.5TD Executive", 106800, 110116], ["1.5TD Premium", 119800, 123481]], c: [
  {"n": "Marine Blue", "hex": "#125488", "f": 24},
  {"n": "Snow White", "hex": "#f2f2f2", "f": 24},
  {"n": "Armour Silver", "hex": "#bfc0c1", "f": 24},
  {"n": "Jet Grey", "hex": "#5a5b5d", "f": 24},
 ]},
 {id: "x90", n: "X90", v: [["1.5TD Lite", 106800, 110116], ["1.5TD Prime", 116800, 120397], ["1.5TD Prime X", 122800, 126566]], c: [
  {"n": "Marine Blue", "hex": "#125488", "f": 24},
  {"n": "Snow White", "hex": "#f2f2f2", "f": 24},
  {"n": "Armour Silver", "hex": "#bfc0c1", "f": 24},
  {"n": "Jet Grey", "hex": "#5a5b5d", "f": 24},
  {"n": "Quartz Black", "hex": "#16171a", "f": 24},
 ]},
 {id: "emas-5", n: "e.MAS 5", v: [["Prime", 56800, 58707], ["Premium", 69800, 72072]], c: [
  {"n": "Marble Cream", "hex": "#dccaa4", "img": "assets/warna/emas-5-marble-cream.webp", "scene": 1},
  {"n": "Jade Green", "hex": "#a9bd98", "img": "assets/warna/emas-5-jade-green.webp", "scene": 1},
  {"n": "Quartz Rose", "hex": "#d9adb0", "img": "assets/warna/emas-5-quartz-rose.webp", "scene": 1},
  {"n": "Graphite Silver", "hex": "#a7acb3", "img": "assets/warna/emas-5-graphite-silver.webp", "scene": 1},
  {"n": "Slate Grey", "hex": "#53545f", "img": "assets/warna/emas-5-slate-grey.webp", "scene": 1},
 ]},
 {id: "emas-7", n: "e.MAS 7", v: [["Prime", 96800, 99830], ["Premium", 112800, 116279], ["Premium Plus", 118800, 122448]], c: [
  {"n": "Turquoise Green", "hex": "#8fb9bb", "img": "assets/warna/emas-7-turquoise-green.webp"},
  {"n": "Lithium White", "hex": "#eeeef0", "img": "assets/warna/emas-7-lithium-white.webp"},
  {"n": "Platinum Silver", "hex": "#a3adbd", "img": "assets/warna/emas-7-platinum-silver.webp"},
  {"n": "Slate Grey", "hex": "#565a68", "img": "assets/warna/emas-7-slate-grey.webp"},
  {"n": "Quartz Rose", "hex": "#d3a9ad", "img": "assets/warna/emas-7-quartz-rose.webp"},
  {"n": "Obsidian Black", "hex": "#17181c", "img": "assets/warna/emas-7-obsidian-black.webp"},
 ]},
 {id: "emas-7-phev", n: "e.MAS 7 PHEV", v: [["Prime", 105800, 109083], ["Premium", 119800, 123476], ["Premium Plus", 125800, 129644]], c: [
  {"n": "Emerald Green", "hex": "#3a5f45", "img": "assets/warna/emas-7-phev-emerald-green.webp"},
  {"n": "Aquamarine Blue", "hex": "#7598c4", "img": "assets/warna/emas-7-phev-aquamarine-blue.webp"},
  {"n": "Lithium White", "hex": "#eeeef0", "img": "assets/warna/emas-7-phev-lithium-white.webp"},
  {"n": "Mercury Silver", "hex": "#a9a9a9", "img": "assets/warna/emas-7-phev-mercury-silver.webp"},
  {"n": "Galena Grey", "hex": "#66686a", "img": "assets/warna/emas-7-phev-galena-grey.webp"},
  {"n": "Obsidian Black", "hex": "#17181c", "img": "assets/warna/emas-7-phev-obsidian-black.webp"},
 ]},
];
