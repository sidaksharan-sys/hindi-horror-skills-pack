# Engine reference

A film is a list `SH = [(start, end, shot_function), ...]`; each `shot(f, t, T)` gets the frame `f`, time in the shot `t` and film time `T`. y is up, 1 unit is about 50 cm, an adult is about 3.4 high with eyes near y 3.0, facing +z at yaw 0. `python3 anim.py sheet out.png 1,2.5,7 270` draws stills.

## Frame calls
- `cam(f,T,from,to,u,target,target2=None,fov,roll,foc=focus point,ap=blur)` moving handheld camera; `u=S_(0,length,t)`. `fov` is vertical: 40 for faces, 46-54 for wide.
- `f.light(pos, target, cone deg or 180, (r,g,b), radius of reach, haze, shadow map size or 0, softness)`. Key light 2-6, fill below 1.
- `f.amb(top, bottom)`, `f.fog(colour, density .03-.06)`, `f.sky(moon direction)`, `f.post(exposure, vignette, grain, T, saturation, red, fade)`. Exposure 1.3-1.5.
- `f.I(mesh, material, matrix, [8 morph values] + parameters)`; `Tm(R,(x,y,z),scale)` builds the matrix, `rx ry rz` rotate.
- Helpers from `ac.py`: `box` (walls, tessellated), `cube` (small things), `rod(a,b,r)`, `fill` (soft light on faces), `dust`, `embers`, `jit` (shake), `S_` (smooth step), `lerp`, `wob`, `blinks`, `black`.
- Use `box`, not `cube`, for anything passing behind the camera: big triangles crossing the camera plane vanish.

## Characters: `man(f,pos,yaw,scale,h=(turn,nod,tilt),who=...,face={...})`
- `who`: `boy` (young face), `man` (moustache), `dadi` (old; beard unless `bare`), `chu` (gaunt witch). `churail()` is a complete witch with reversed feet.
- Girl/woman: `who='boy', face=dict(girl=1)` long hair, `girl=2` pigtails. Child: scale .245, `hs=1.12`. Doll: scale .12, `hs=1.55`.
- Clothes: `kh` shirt colour, `pant`, `frock=[length,colour,pattern,accent]` when standing, `lap=(colour,accent)` when sitting, `strapc` sash, `gear` belt and bag, `hat='cap'|'turban'`, `sehra=(lift,)`, `bride=True`.
- Pose: `R`, `L` hand targets in body units (shoulder (±1,-2.2,0), hip y -4.8, ground y -9.2, forward +z), `ph` walk phase, `lean`, `crouch` with `feet=[(.36,0,2,0),(-.36,0,1.9,0)]` to sit. Hands: `h_relax h_grip h_claw h_reach`.
- Face: `jaw smile brow worry lid(wide) blink gaze pupil iris white(dead eyes) glow dead(0-1 grey cracked skin) burn(ember cracks) tears fang tone stretch squint`.
- `lp('voice',T,face)` adds lip-sync. It is skipped when `face` already has `jaw`, so give the scare its own `jaw`.
- `f.char(...)` is a cheap head-and-shoulders figure with a shawl, good for crowds.
- `f.Hm` is the head matrix after `man()`: use it to attach a bindi, glasses and so on.

## Materials
0 skin, 2 hair, 3 cloth (rgb, pattern 0-3, accent, scale), 4 wood (stretch xyz, brightness), 5 stone, 7 cracked earth, 8 clay, 9 flame, 10 metal (rgb), 11 thatch, 13 rope, 15 flat colour + glow (rgb, glow rgb), 16 bark, 17 flowers, 18 wet mud, 20 uniform, 21 brushed steel, 22 tiles (rgb, size, rgb2), 23 painted wall (top rgb, split height, bottom rgb).

## Meshes
People parts, `tree1 tree2 grass thatch post beam well lantern kettle glass stove bench counter log flameb hstone mound bell seat door mala petals sehra_a/b quad slab cube cyl ring disc t_0..t_9`, and `sh00..sh21`: a body under a sheet, lying to sitting up. Everything is in `kit/base/mesh`.

Letters: `python3 build_all.py "RAJU" "MORGUE"` in `kit/base` adds `t_raju`, `t_morgue`.

New props: write a distance function in a new `modelN.py` (`from model9 import *`) with `ell cap sph smin smax nz`, then `march(f, low corner, high corner, step)` and `save(name,v,n,t)`. A prop takes 5-10 lines; look at `model9.py`.

## Mistakes to avoid
- Lantern, post or bell in front of a face or a date.
- Same spot light on a pale character and a dark room: lower the light, not the exposure.
- Pushing in too far: at the end of the move the forehead and chin must still be inside the frame.
- A skirt mesh on a seated person tears; use `lap`.
- Only 16 material values exist (index 0-15).
