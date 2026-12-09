import json,re,difflib
SCRIPT={
1:"Kereta kau dah mula buat hal? Pagi-pagi nak pergi kerja, tiba-tiba enjin susah hidup. Aircond pula kadang-kadang sejuk, kadang-kadang panas. Belum masuk bab kereta rosak tengah jalan!",
2:"Bulan ini tukar bateri. Bulan depan masuk bengkel lagi. Sekali repair, ratus-ratus ringgit boleh melayang. Paling sakit, bila kereta buat hal, kerja terganggu, masa terbuang dan duit simpanan pun makin berkurang.",
3:"Kau sebenarnya bukan sekadar ada masalah kereta. Bila kereta selalu buat hal, kerja boleh terganggu, masa bersama keluarga pun terjejas. Duit yang sepatutnya kau simpan untuk masa depan, akhirnya terpaksa digunakan untuk baiki kereta.",
4:"Jadi, mungkin dah tiba masa kau pertimbangkan untuk tukar kepada kereta yang lebih sesuai dengan keperluan harian. Kenalkan, Proton Saga! Kereta sedan yang praktikal untuk kegunaan harian, pergi kerja, urusan keluarga dan perjalanan seharian.",
5:"Proton Saga boleh jadi pilihan untuk kau yang perlukan kereta sedan bagi kegunaan harian. Nak pergi kerja, uruskan keluarga atau bergerak ke sana sini. Yang penting, pilih kereta berdasarkan keperluan dan kemampuan kewangan kau, bukan semata-mata ikut gaya orang lain.",
6:"Kalau kau tengah fikir nak tukar kereta, jangan buat keputusan seorang diri. Komen SAGA atau hubungi Bang Taf. Aku bantu kau semak pilihan, anggaran bayaran bulanan dan kelayakan pembiayaan berdasarkan situasi kewangan kau. Jangan tunggu kereta lama betul-betul tersadai baru nak fikir jalan penyelesaian. Proton Saga, masa untuk kau bergerak dengan lebih yakin!",
}
norm=lambda w: re.sub(r'[^a-z]','',w.lower())
W=json.load(open('edit/words.json'))
res={}
for i in range(1,7):
    # merge whisper '-x' continuation tokens
    ww=[]
    for w,s,e in W[str(i)]:
        if w.startswith('-') and ww: ww[-1][0]+=w; ww[-1][2]=e
        else: ww.append([w,s,e])
    # split 'kesana' style? keep
    sw=SCRIPT[i].split()
    a=[norm(x) for x in sw]; b=[norm(x[0]) for x in ww]
    t=[[None,None] for _ in sw]
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal' or (tag=='replace' and i2-i1==j2-j1):
            for k in range(i2-i1): t[i1+k]=[ww[j1+k][1],ww[j1+k][2]]
        elif tag=='replace' and j2>j1:
            s0,e0=ww[j1][1],ww[j2-1][2]; n=i2-i1
            for k in range(n): t[i1+k]=[s0+(e0-s0)*k/n, s0+(e0-s0)*(k+1)/n]
    # interpolate missing
    for k in range(len(t)):
        if t[k][0] is None:
            prev=next((t[j][1] for j in range(k-1,-1,-1) if t[j][1] is not None),0)
            nxt=next((t[j][0] for j in range(k+1,len(t)) if t[j][0] is not None),prev+0.3)
            t[k]=[prev,(prev+nxt)/2 if nxt>prev else prev+0.2]
    res[i]=[[w,round(s,3),round(e,3)] for w,(s,e) in zip(sw,t)]
    miss=sum(1 for op in sm.get_opcodes() if op[0]!='equal')
    print(i,'non-equal ops',miss,[ (w,s) for w,s,e in res[i] if w.lower().strip('.,!?') in ('kenalkan,','kenalkan','komen','hubungi','duit','nak','proton','bang')])
json.dump(res,open('edit/aligned.json','w'),ensure_ascii=False)
