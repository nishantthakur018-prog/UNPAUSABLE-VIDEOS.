"""Draw every scene start, transition and the end, at the final size, to catch crashes before a long render."""
import sys; sys.argv = ['film', 'audio/times.json']
import film
n = 0
for s, tr, fn, kw in film.TL:
    for d in (0, 1e-6, 1 / 30, .1, .22, .44, .46, .6, 1.0): film.frame(s + d); n += 1
    film.frame(max(0, s - 1 / 30)); n += 1
for t in (film.END - .5, film.END - 1 / 30): film.frame(t); n += 1
for i in range(int(film.END * 30)):            # every real frame time of the 1080p render
    if any(abs(i / 30 - s) < .5 for s, *_ in film.TL): film.frame(i / 30); n += 1
print('ok', n)
