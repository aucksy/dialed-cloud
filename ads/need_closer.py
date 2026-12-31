"""Brings the small pictures of the faces of closer.py from the full folder (laptop only)."""
import math, sys
import need, shots
import closer as K
if __name__ == '__main__':
    st = []
    for i, w in enumerate(K.W):
        D = (K.W[i + 1]['at'] if i + 1 < K.N else K.END) - w['at']
        for q in range(-45, int(D * K.FPS) + 3):
            u = q / K.FPS; t = K.tm(w['sec'] + u)
            st.append({'dial': dict(face=w['face'], conf=w['conf'], date=w.get('date', '2026-06-17'), time=t, tilt=round(w['sway'] * math.sin(2 * math.pi * u / 4) * 2) / 2)})
        st.append({'dial': dict(K.state(i)['dial'])})      # the moment of the still pictures
    need.films(st, sys.argv[1], True)
