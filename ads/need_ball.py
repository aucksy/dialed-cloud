"""Brings the small pictures of the faces of ball.py from the full folder (laptop only)."""
import sys
import need, shots
import ball as K
if __name__ == '__main__':
    st = [{'dial': dict(face=w['face'], conf=w['conf'], date=w['date'], time=K.tm(K.SEC0 + q / 15), tilt=0)} for w in K.W for q in range(-3, int(K.END * 15) + 3) if K.W.index(w) == 0 or q / 15 > w['land'] - .8]
    st += [{'dial': dict(K.state(i)['dial'])} for i in range(K.N)]
    need.films(st, sys.argv[1], True)
