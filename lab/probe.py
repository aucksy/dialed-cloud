"""Makes lab/probe: a plain face with our own live numbers at the left (each one can be tapped) and slots of the system at the right. For lab/why.py."""
import os, shutil

main = 'lab/probe/app/src/main'
for d in ('raw', 'values', 'xml', 'drawable-nodpi'):
    os.makedirs(f'{main}/res/{d}', exist_ok=True)
old = 'Lucent-Pebbles/app/src/main'
shutil.copy(f'{old}/AndroidManifest.xml', main)
for d in ('xml', 'drawable'):
    if os.path.isdir(f'{old}/res/{d}'):
        shutil.copytree(f'{old}/res/{d}', f'{main}/res/{d}', dirs_exist_ok=True)
shutil.copy(f'{old}/res/drawable-nodpi/preview.png', f'{main}/res/drawable-nodpi')


def t(x, y, s, exp, col='#ffffffff', fmt='%s', w=170):
    return (f'<PartText x="{x}" y="{y}" width="{w}" height="40"><Text align="START" ellipsis="FALSE"><Font family="SYNC_TO_DEVICE" size="26" color="{col}">'
            f'<Template>{s} {fmt}<Parameter expression="{exp}"/></Template></Font></Text></PartText>')


def slot(i, x, y, w, who, kind, name, empty):
    return (f'<ComplicationSlot slotId="{i}" x="{x}" y="{y}" width="{w}" height="44" supportedTypes="SHORT_TEXT EMPTY" displayName="@string/s" isCustomizable="TRUE">'
            f'<DefaultProviderPolicy defaultSystemProvider="{who}" defaultSystemProviderType="{kind}"/><BoundingBox x="0" y="0" width="{w}" height="44"/>'
            f'<Complication type="SHORT_TEXT">{t(0, 0, name, "[COMPLICATION.TEXT]", "#ff80ff80", w=w)}</Complication><Complication type="EMPTY">{empty}</Complication></ComplicationSlot>')


s = ''
for i, (n, e, go) in enumerate([('S', '[STEP_COUNT]', 'BATTERY_STATUS'), ('H', '[HEART_RATE]', 'HEALTH_HEART_RATE'), ('N', '[UNREAD_NOTIFICATION_COUNT]', 'MESSAGE'),
                                ('B', '[BATTERY_PERCENT]', 'BATTERY_STATUS'), ('E', '[HEART_RATE]', 'HEALTH_HEART_RATE')]):
    s += f'<Group name="own{i}" x="50" y="{110 + i * 50}" width="170" height="44"><Launch target="{go}"/>{t(0, 0, n, e)}</Group>'
for i, p in enumerate(['HEART_RATE', 'UNREAD_NOTIFICATION_COUNT', 'STEP_COUNT', 'WATCH_BATTERY', 'SUNRISE_SUNSET', 'WORLD_CLOCK', 'DAY_OF_WEEK']):
    s += slot(i + 1, 240, 70 + i * 46, 190, p, 'SHORT_TEXT', p[:3], t(0, 0, p[:3] + ' EMPTY', '[DAY]', '#ffff8080', '%d', 190))
s += slot(8, 50, 310, 170, 'EMPTY', 'EMPTY', '8', '<Group name="nothing" x="0" y="0" width="10" height="10" alpha="0"><PartDraw x="0" y="0" width="10" height="10"><Rectangle x="0" y="0" width="10" height="10"><Fill color="#ff000000"/></Rectangle></PartDraw></Group>')
s += t(200, 400, '', '[SECOND]', fmt='%d')
with open(f'{main}/res/raw/watchface.xml', 'w', encoding='utf8') as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<WatchFace width="480" height="480" clipShape="CIRCLE"><Metadata key="CLOCK_TYPE" value="DIGITAL"/>'
            f'<Metadata key="PREVIEW_TIME" value="10:08:36"/><Scene backgroundColor="#ff000000">{s}</Scene></WatchFace>\n')
with open(f'{main}/res/values/strings.xml', 'w') as f:
    f.write('<resources><string name="app_name">Probe</string><string name="s">Slot</string></resources>\n')
