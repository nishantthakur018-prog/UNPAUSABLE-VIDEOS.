# PART 1: what is done, what is not

**Done and checked:** full 40.0 s preview, 720x1280, picture + sound, 1,200 frames, none missing. Rendered at 360x640 with 15 new pictures a second, then enlarged.
Sound -15.4 LUFS, peak -1.9 dB. The speech checker understood every spoken line. The last frame runs into the first.
The poster words are real type. Only free tools; nothing downloaded for the sound.

**Not done:** final render (waits for Nishant's yes); no person has watched it on a phone yet.
**Weak spots to improve in the final:** hands and shoulders look stiff, Daniel's run is simple, the shopkeeper wears a brown shirt instead of a cardigan,
Daniel has a striped shirt instead of a black sweater, his hair is too smooth in the close-up, no motion blur, no glass reflections or drops.

**Licence:** people are built from MakeHuman data (package `makehuman-data` 1.1.1). Its copyright file puts exported characters under CC0. We build them with
our own script from the same data, not with the MakeHuman app. The data itself is AGPL, so it is not stored in this project.

**Order of work:** voice.py, make_poster.py photo, make_poster.py poster, film.py frames, sound.py, titles.py. `MH` and `FU` must point to the people data.
