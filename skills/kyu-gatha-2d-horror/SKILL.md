---
name: kyu-gatha-2d-horror
description: 2D horror reel sirf code se banata hai, kaagaz ki parchhai wale scene, kirdaar, Hindi captions aur MP4. Jab user 2D horror, darawni, bhootiya ya scary reel, short, ya horror kahani ka video maange.
---

# Kyu Gatha 2D Horror

Kaagaz ki parchhaiyon wala horror: chaand, laalten, dhund, ek kirdaar, aur ek aakhri line jo dar de. Har tasveer is skill ke code se banti hai, kisi image AI ki zaroorat nahi. Nateeja 1080x1920 ki MP4.

**Baat kaise karni hai.** User jis bhasha aur lipi mein likhe, usi mein jawab do. Code, command aur file ke naam mat sunao. User ko kahani, tasveer aur video dikhao.

## Kaam ka raasta

Neeche `scripts` is skill ke folder ke andar wala scripts folder hai, use poore path ke saath chalao. Kaam ek alag folder mein karo (jaise `mkdir -p ~/reel && cd ~/reel`), kyunki skill ka folder sirf padhne ke liye hota hai.

1. **Taiyaari.** `python3 scripts/zaroori.py`. Jo cheez missing ho use ye khud install karta hai.
2. **Kahani.** `references/kahani.md` padho. Teen se paanch chhoti lines likho, user ko dikhao, aur haan milne par aage badho. Agar user kahe "seedha bana do", to apni pasand ki kahani par poori reel bana do.
3. **Awaaz (agar user de).** Script ki har caption line alag likhkar `lines.txt` banao, bina tags ke. Phir `python3 scripts/awaaz.py awaaz.mp3 lines.txt samay.json`. Tum awaaz sun nahi sakte, ye script pause dhoondhkar har line aur shabd ka samay nikaalti hai. Awaaz na ho to captions ka samay khud likho; maahaul ki aawaaz tab bhi lagti hai.
4. **reel.json.** `references/scenes.md` se scene chuno. `namoona/dakiya.json` ek poori reel ka udaharan hai, wahi dhaancha lo.
5. **Pehle dekho.** `python3 scripts/reel2d.py reel.json --sheet` se `dekho.jpg` banti hai. Use khud kholkar dekho aur neeche ki jaanch-soochi milao. Kuch atpata lage to badlo, phir dobara dekho.
6. **Poori reel.** `python3 scripts/reel2d.py reel.json reel.mp4`. Command beech mein ruk jaye to wahi dobara chalao: jo scene ban chuke hain wo dobara nahi bante.
7. **Do.** MP4 do, saath mein ek line ka title aur chhota caption. Phir poochho ki kya badalna hai.

## Jaanch-soochi

- Pehle do second mein koi hilti cheez ho (kirdaar, roshni, haath). Khaali scene se shuru mat karo.
- Har scene ka khaas pal (haath aana, aankhein khulna) uski boli ja rahi line ke saath aaye. Har scene ka samay `scenes.md` mein likha hai.
- Ek caption mein 3 se 6 shabd. Sirf ek ya do shabd `*tara*` ke andar, wahi sunehre hote hain.
- Ek hi scene lagataar do baar na aaye. Kirdaar ka chehra aakhir tak bacha kar rakho.
- Hindi ke shabd sahi jude hon aur caption kirdaar ko na dhake.

## Kya mat karna

- Khoon, maar-kaat, ya bachche ko nuksaan. Aisi reel par umr ki rok lag jaati hai, aur dar uske bina zyada lagta hai.
- Whoosh, riser ya "tyu" jaisi nakli aawaaz. Hawa, goonj, dastak aur dhadkan kaafi hain.
- Kisi film, doosre creator ya asli insaan ka kirdaar. "Pishachon Ka Gaon" ke kirdaar aur naam bhi nahi.
- Views ka vaada.

## Naya scene chahiye

Pehle dekho ki chhe taiyaar scenes mein se koi kahani ko sambhaal leta hai ya nahi; rang (`maahaul`) aur kirdaar badalne se kaafi farak aata hai. Zaroorat ho to `scripts/kuaan.py` padho aur usi tarah `khud.py` mein apna scene banao. Ek naya scene banane ke baad use kam se kam teen alag second par dekhna zaroori hai.
