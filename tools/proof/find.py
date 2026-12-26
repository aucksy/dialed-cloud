"""find.py <words>: reads shots/u.xml (what is on the screen) and prints the middle of the thing with these words, and the words."""
import html
import re
import sys

x = open('shots/u.xml', encoding='utf8', errors='replace').read()
for n in re.findall(r'<node [^>]*>', x):
    words = [html.unescape(w).strip() for w in re.findall(r'(?:text|content-desc)="([^"]*)"', n)]
    hit = next((w for w in words if re.fullmatch(sys.argv[1], w, re.I)), None)
    if hit:
        a = [int(v) for v in re.findall(r'\d+', re.search(r'bounds="([^"]*)"', n)[1])]
        print((a[0] + a[2]) // 2, (a[1] + a[3]) // 2, hit)
        break
else:
    print('  on the screen:', [w for w in re.findall(r'(?:text|content-desc)="([^"]+)"', x)], file=sys.stderr)
