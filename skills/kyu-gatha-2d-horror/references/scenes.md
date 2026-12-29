# Scenes aur reel.json

## Dhaancha

```json
{
  "watermark": "@aapka_handle",
  "label": "कुआँ, पार्ट 1",
  "maahaul": "neela",
  "timing": "samay.json",
  "audio": "awaaz.mp3",
  "scenes": [
    {"drishya": "raasta", "t": [0, 3.4], "kirdaar": "dakiya"},
    {"drishya": "darwaaza", "t": [3.4, 6.9], "maahaul": "laal"}
  ],
  "ambience": [["goonj", 0, 7, 1], ["dastak", 4.2, null, 1]]
}
```

- `t`: poori reel ka shuru aur ant second. Ek scene ka ant agle ka shuru ho, beech mein khaali jagah nahi.
- Awaaz ho to `timing` aur `audio` do. `awaaz_shuru: 0.4` likhne se awaaz 0.4 second baad shuru hoti hai.
- Awaaz na ho to un dono ki jagah `"captions": [{"text": "...", "t": 0.3, "step": 0.23}]`. `t` pehle shabd ka second hai, `step` do shabdon ke beech ka fasla.
- `label` upar baayin taraf chhota sa series ka naam hai. `label`, `watermark` aur `ambience` chhod bhi sakte ho.

## Chhe scenes

Second har scene ke andar ke hain (0 = us scene ka shuru).

| drishya | Kya hota hai | Options | Kab kya | Lambai |
|---|---|---|---|---|
| `raasta` | Bade chaand ke saamne laalten lekar koi chalta hai | `kirdaar`: `dakiya`, `aurat` (tairti hui, pair ulte), `buzurg` (lathi ke saath) | shuru se | 2.4 se 4 |
| `darwaaza` | Purana darwaaza, neeche se roshni | `cheez`: `chitthi`, `haath`, `khaali`. `pair`: `true`, `false` | 0.3 pairon ki parchhai, 1.1 chitthi ya ungliyan, 3.0 pair gaayab | 3.3 se 4 |
| `chitthi` | Lifaafe par shabd apne aap likhe jaate hain | `likha`: teen lines, `mohar`: do, `ticket`: ek, `haath`: `true`, `false` | 0.3 se 2.1 likhai, 2.5 upar se haath ki parchhai | 3.4 se 4.2 |
| `khidki` | Khidki ke bahar koi uthta hai | `kirdaar`: `dakiya`, `aurat` | 0.6 sir, 1.0 laalten, 1.3 aankhein, 2.2 sir jhukta hai aur muskaan | 3.2 se 4 |
| `jhoola` | Khaali jhoola, andhera, phir us par koi baitha hai | `kirdaar`: `aurat`, `khaali`. `kab`: kis second par dikhe | `kab` par jhatka, uske 0.6 baad laal aankhein | 3.6 se 5 |
| `kuaan` | Baalti upar aati hai, phir ungliyan, phir sir | | 1.5 ungliyan, 2.0 sir, 2.9 aankhein | 3.8 se 4.5 |

**Kisi bhi scene ka khaas pal caption ke aakhri shabd ke saath milao.** Jaise khidki mein aankhein 1.3 par khulti hain, to scene ko us shabd se 1.3 second pehle shuru karo.

`likha` ki teesri line 22 akshar tak rakho, warna lifaafe se bahar jaati hai.

## Rang: maahaul

`neela` (raat), `laal` (khatra), `hara` (shraap, jungle), `bhoora` (purani yaad). Poori reel ke liye upar likho, aur kisi ek scene ko alag rang dena ho to us scene mein. Ek hi reel mein do se zyada rang mat lo; doosra rang twist ke liye bachao.

## Aawaazein: ambience

`[naam, shuru, ant, zor]`. Zor 0 se 1.5. Jo ek baar bajti hain unme ant ki jagah `null`.

- Lagataar: `goonj` (gehri gunj), `hawa`, `baarish`, `dhadkan`
- Ek baar: `dastak` (teen thap), `ghanti`

`goonj` aur `hawa` har reel mein apne aap hoti hain, jab tak tum apni list na do. Aakhri do second mein `dhadkan` achhi lagti hai.

## Kuch theek na lage to

| Dikkat | Upaay |
|---|---|
| Caption do se zyada lines mein | Shabd kam karo, ya `"caption_size": 0.115` |
| Caption kirdaar ko dhakta hai | `"caption_y": 0.86` |
| Awaaz aur caption nahi milte | `lines.txt` ki lines wahi hon jo boli gayi hain, usi kram mein |
| Khaas pal jaldi nikal gaya | Us scene ka shuru thoda pehle karo |
