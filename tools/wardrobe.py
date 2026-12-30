#!/usr/bin/env python3
"""Build every look of every face, for "wear what you pick". Runs in CI.

  wardrobe.py <validator-push-cli.jar>

Watch Face Push cannot send settings, so each look is its own APK: own package, own defaults, own token.
The looks of a face differ only in the manifest, resources.arsc and watchface.xml. Those go last in the zip,
so all looks share one head and we ship one whole APK (<key>.apk) plus a packed tail per look (<key>.var):

  UTF "DVP1"; int headLen; int count;
  count x { UTF id; UTF package; UTF token; int packedLen; int rawLen }; then the tails, raw deflate.

tools/line.json lists the faces and the settings that make looks. The first look of the first face also goes into the
watch app, as the face it brings along (DefaultFace.kt).
"""
import glob, io, itertools, json, os, re, shutil, struct, subprocess, sys, tempfile, time, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor

APP = 'com.dialedfaces.app'
FACE_CODE = '8'  # add 1 when a face that people already wear changes. 2 = 24 Dec 2026, smooth motion. 3 = 26 Dec 2026, letters. 4 = 27 Dec 2026, slots that start filled. 5 = 27 Dec 2026, a pulse and messages that live. 6 = 29 Dec 2026, what follows the hand glides. 7 = 30 Dec 2026, the new Aloft. 8 = 1.13.0, new Fluff, First Snow and Cockpit
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/app/src/main/assets/faces'
WATCH = f'{ROOT}/wear/src/main/assets'
sys.path.insert(0, f'{ROOT}/faces/forge')
from letters import own_weights  # noqa: E402

KEYSTORE = f'{ROOT}/dialed-faces.keystore'      # never the app key: Watch Face Push refuses that
LAST = ['AndroidManifest.xml', 'resources.arsc', 'res/raw/watchface.xml']
DOS = (0, (1 << 5) | 1)                         # time, date: 1980-01-01 00:00

sdk = os.environ['ANDROID_HOME']
vkey = lambda p: [int(n) for n in re.findall(r'\d+', os.path.basename(p))]
BT = sorted((p for p in glob.glob(f'{sdk}/build-tools/*') if re.fullmatch(r'[\d.]+', os.path.basename(p))), key=vkey)[-1]
JAR = f'{sdk}/platforms/android-36/android.jar'


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'::error::{os.path.basename(a[0])} failed\n{r.stdout[-6000:]}\n{r.stderr[-6000:]}')
    return r.stdout


def options(xml, key):
    """(default, all option ids) of one setting."""
    m = re.search(rf'<(Color|List|Boolean)Configuration\b(?=[^>]*\bid="{key}")(?=[^>]*\bdefaultValue="([^"]*)")[^>]*>', xml)
    if not m:
        sys.exit(f'::error::no setting "{key}"')
    if m[1] == 'Boolean':
        return m[2].upper(), ['TRUE', 'FALSE']
    body = xml[m.end():xml.index(f'</{m[1]}Configuration>', m.end())]
    ids = re.findall(r'<(?:Color|List)Option\b[^>]*?\bid="([^"]*)"', body)
    if m[2] not in ids:
        sys.exit(f'::error::"{key}" has default {m[2]}, which is not one of {ids}')
    return m[2], ids


def set_default(xml, key, value):
    xml, n = re.subn(rf'<(?:Color|List|Boolean)Configuration\b(?=[^>]*\bid="{key}")(?=[^>]*\bdefaultValue=)[^>]*>',
                     lambda m: re.sub(r'\bdefaultValue="[^"]*"', f'defaultValue="{value}"', m[0]), xml)
    assert n == 1, (key, n)
    return xml


def build_zip(entries, path):
    """entries: (name, stored, crc, raw size, data). Fixed order and time; stored files start on 4 bytes."""
    out, cd = io.BytesIO(), io.BytesIO()
    for name, stored, crc, size, data in entries:
        n, at, extra = name.encode(), out.tell(), b''
        if stored:  # the alignment field apksigner itself writes
            pad = -(at + 30 + len(n) + 6) % 4
            extra = struct.pack('<HHH', 0xd935, 2 + pad, 4) + bytes(pad)
        method = 0 if stored else 8
        out.write(struct.pack('<IHHHHHIIIHH', 0x04034b50, 20, 0, method, *DOS, crc, len(data), size, len(n), len(extra)))
        out.write(n + extra + data)
        cd.write(struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 20, 20, 0, method, *DOS, crc, len(data), size,
                             len(n), 0, 0, 0, 0, 0, at) + n)
    at = out.tell()
    out.write(cd.getvalue())
    out.write(struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(entries), len(entries), cd.tell(), at, 0))
    with open(path, 'wb') as f:
        f.write(out.getvalue())


def deflate(data):
    z = zlib.compressobj(9, zlib.DEFLATED, -15)
    return z.compress(data) + z.flush()


def entry(name, stored, data):
    return name, stored, zlib.crc32(data), len(data), data if stored else deflate(data)


def utf(s):
    b = s.encode('ascii')
    return struct.pack('>H', len(b)) + b


class Face:
    def __init__(self, name, keys, tmp):
        self.name, self.key = name, f'lucent_{name}'
        folder = next(d for d in os.listdir(f'{ROOT}/faces') if d.lower() == f'lucent-{name}')
        self.main, self.dir = f'{ROOT}/faces/{folder}/app/src/main', f'{tmp}/{name}'
        os.makedirs(self.dir)
        with open(f'{self.main}/res/raw/watchface.xml', encoding='utf-8') as f:
            self.xml = own_weights(f.read())
        opts = [options(self.xml, k) for k in keys]
        base = tuple(d for d, _ in opts)
        looks = sorted(itertools.product(*(ids for _, ids in opts)), key=lambda c: c != base)  # the default look is v000
        self.looks = [(f'v{i:03d}', dict(zip(keys, c))) for i, c in enumerate(looks)]
        self.head = None

    def pkg(self, v):
        return f'{APP}.watchfacepush.lucent.{self.name}.{v}'

    def compile(self):
        run(f'{BT}/aapt2', 'compile', '--dir', f'{self.main}/res', '-o', f'{self.dir}/r.zip')

    def link(self, v, look):
        base = f'{self.dir}/{v}'
        with open(f'{self.main}/AndroidManifest.xml', encoding='utf-8') as f:
            m = f.read()
        m = re.sub(r'<manifest\b', f'<manifest package="{self.pkg(v)}"', re.sub(r'\spackage="[^"]*"', '', m), count=1)
        with open(f'{base}.xml', 'w', encoding='utf-8') as f:
            f.write(m.replace('${applicationId}', self.pkg(v)))
        run(f'{BT}/aapt2', 'link', '-I', JAR, '--manifest', f'{base}.xml', '--min-sdk-version', '36',
            '--target-sdk-version', '36', '--version-code', FACE_CODE, '--version-name', f'1.{FACE_CODE}', '-o', f'{base}.raw', f'{self.dir}/r.zip')
        xml = self.xml
        for k, val in look.items():
            xml = set_default(xml, k, val)
        with zipfile.ZipFile(f'{base}.raw') as z:
            infos = {i.filename: i for i in z.infolist()}
            names = sorted(set(infos) - set(LAST))
            sums = [(n, infos[n].CRC) for n in names]
            if self.head is None:
                self.head = sums, [entry(n, infos[n].compress_type == 0, z.read(n)) for n in names]
            assert sums == self.head[0], f'{self.name} {v}: more than the three last files changed'
            tail = [entry(n, n == 'resources.arsc', xml.encode() if n == LAST[2] else z.read(n)) for n in LAST]
        build_zip(self.head[1] + tail, f'{base}.zip')

    def pack(self):
        apks = []
        for v, _ in self.looks:
            with open(f'{self.dir}/{v}.apk', 'rb') as f:
                apks.append(f.read())
        with zipfile.ZipFile(io.BytesIO(apks[0])) as z:
            head = z.getinfo(LAST[0]).header_offset
        head_of = apks[0][:head]
        rows, tails = b'', b''
        for (v, look), apk in zip(self.looks, apks):
            assert apk[:head] == head_of, f'{self.name} {v}: other head'
            with open(f'{self.dir}/{v}.apk.token') as f:
                token = f.read()
            t = deflate(apk[head:])
            rows += utf(';'.join(f'{k}={x}' for k, x in look.items())) + utf(self.pkg(v)) + utf(token) + struct.pack('>ii', len(t), len(apk) - head)
            tails += t
        shutil.copyfile(f'{self.dir}/v000.apk', f'{OUT}/{self.key}.apk')
        with open(f'{OUT}/{self.key}.var', 'wb') as f:
            f.write(utf('DVP1') + struct.pack('>ii', head, len(apks)) + rows + tails)

    def prove(self):
        """Read the two shipped files back like the phone does, and compare each look with its signed APK."""
        with open(f'{OUT}/{self.key}.apk', 'rb') as f:
            base = f.read()
        with open(f'{OUT}/{self.key}.var', 'rb') as f:
            text = lambda: f.read(struct.unpack('>H', f.read(2))[0]).decode()
            assert text() == 'DVP1'
            head, count = struct.unpack('>ii', f.read(8))
            rows = [(text(), text(), text(), *struct.unpack('>ii', f.read(8))) for _ in range(count)]
            for (look, pkg, token, packed, raw), (v, _) in zip(rows, self.looks, strict=True):
                tail = zlib.decompress(f.read(packed), -15)
                with open(f'{self.dir}/{v}.apk', 'rb') as s:
                    assert len(tail) == raw and base[:head] + tail == s.read(), f'{self.name} {look}: rebuilt APK differs'
            assert f.read() == b''
        v = self.looks[-1][0]
        with open(f'{self.dir}/rebuilt.apk', 'wb') as o:
            o.write(base[:head] + tail)
        run(f'{BT}/apksigner', 'verify', '--min-sdk-version', '36', f'{self.dir}/rebuilt.apk')
        seen = run(f'{BT}/aapt2', 'dump', 'packagename', f'{self.dir}/rebuilt.apk').strip()
        assert seen == self.pkg(v), seen


def main(validator):
    t0 = time.time()
    with open(f'{ROOT}/tools/line.json') as f:
        line = json.load(f)
    with open(f'{ROOT}/app/src/main/java/com/dialed/app/catalog/FaceCatalog.kt', encoding='utf-8') as f:
        text = f.read()
    hide, waits = re.search(r'const val HIDE_WAITING = (true|false)\s+private val WAITING = setOf\((.*?)\n\)', text, re.S).groups()
    later = re.search(r'private val NOT_READY = (.*)', text)
    line = {k: v for k, v in line.items() if not later or k not in re.findall(r'"(\w+)"', later[1])}
    if hide == 'true':      # they are not in the app, so they are not in the bundle
        line = {k: v for k, v in line.items() if k not in re.findall(r'\w+', waits)}
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor((os.cpu_count() or 2) + 2) as ex:
        mark = lambda what: print(f'{time.time() - t0:6.1f}s  {what}', flush=True)
        faces = [Face(n, k, tmp) for n, k in line.items()]
        list(ex.map(Face.compile, faces))
        for f in faces:
            f.link(*f.looks[0])     # fixes the shared head
        list(ex.map(lambda j: j[0].link(*j[1]), [(f, l) for f in faces for l in f.looks[1:]]))
        paths = [f'{f.dir}/{v}' for f in faces for v, _ in f.looks]
        mark(f'{len(paths)} looks linked')
        with open(f'{tmp}/sign', 'w') as o:
            o.writelines(f'{p}.zip\t{p}.apk\n' for p in paths)
        run('java', '-cp', f'{BT}/lib/apksigner.jar', f'{ROOT}/tools/wardrobe/Sign.java', KEYSTORE, f'{tmp}/sign')
        mark('signed')
        with open(f'{tmp}/check', 'w') as o:
            o.writelines(f'{p}.apk\n' for p in paths)
        try:
            run('java', '-cp', validator, f'{ROOT}/tools/wardrobe/Check.java', APP, f'{tmp}/check')
        except SystemExit as e:
            bad = sorted({f.main for f in faces if f'{f.dir}/' in str(e)})     # it never says which picture it means
            if bad: print(run('java', '-cp', validator, f'{ROOT}/tools/wardrobe/Pictures.java', *bad), flush=True)
            raise
        mark('all passed the push validator')
        with open(f'{paths[-1]}.apk.token') as f:
            token = f.read()
        said = run('java', '-jar', validator, f'--apk_path={paths[-1]}.apk', f'--package_name={APP}')
        assert 'Validation is successful' in said, said
        print('        its command line agrees;', 'same token' if f'generated token: {token}' in said else 'tokens differ from run to run')
        list(ex.map(Face.pack, faces))
        list(ex.map(Face.prove, faces))
        mark('packed, rebuilt and compared')
        first = faces[0]
        with open(f'{ROOT}/wear/src/main/java/com/dialed/app/wear/wfp/DefaultFace.kt', encoding='utf-8') as f:
            assert f'const val PACKAGE = "{first.pkg("v000")}"' in f.read(), 'DefaultFace.kt names another face'
        os.makedirs(WATCH, exist_ok=True)
        shutil.copyfile(f'{first.dir}/v000.apk', f'{WATCH}/default_watchface.apk')
        shutil.copyfile(f'{first.dir}/v000.apk.token', f'{WATCH}/default_watchface.token')
    rows, total = [], 0
    for f in faces:
        a, b = (os.path.getsize(f'{OUT}/{f.key}.{e}') for e in ('apk', 'var'))
        total += a + b
        rows.append(f'| {f.key} | {len(f.looks)} | {a // 1024} KB | {b // 1024} KB |')
    text = '\n'.join([f'### Wardrobe: {len(faces)} faces, {len(paths)} looks, {total / 1048576:.2f} MB, {time.time() - t0:.0f} s',
                      '', '| face | looks | base APK | tails |', '|---|---:|---:|---:|', *rows, ''])
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
            f.write(text + '\n')


main(os.path.abspath(sys.argv[1]))
