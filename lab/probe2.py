"""Makes lab/probe: who gets the tap when a slot stands above our own number, and what does the pulse show before its first beat? For lab/why.py."""
head, body = open('lab/probe.py', encoding='utf-8').read().split("\ns = ''\n")
exec(head)
NOTHING = '<Group name="nothing" x="0" y="0" width="10" height="10" alpha="0"><PartDraw x="0" y="0" width="10" height="10"><Rectangle x="0" y="0" width="10" height="10"><Fill color="#ff000000"/></Rectangle></PartDraw></Group>'
own = lambda i, x, y, w, go, words: f'<Group name="own{i}" x="{x}" y="{y}" width="{w}" height="44"><Launch target="{go}"/>{words}</Group>'
s = own(1, 60, 100, 170, 'HEALTH_HEART_RATE', t(0, 0, 'A', '[HEART_RATE]'))
s += slot(1, 60, 100, 170, 'WATCH_BATTERY', 'SHORT_TEXT', '............', NOTHING)  # a picked source above our own number
s += own(2, 60, 150, 170, 'HEALTH_HEART_RATE', t(0, 0, 'B', '[HEART_RATE] &gt; 30 ? round([HEART_RATE]) : 0', fmt='%d')) + slot(2, 60, 150, 170, 'EMPTY', 'EMPTY', 'B', NOTHING)
s += ('<Condition><Expressions><Expression name="none">[HEART_RATE] &lt; 30</Expression></Expressions><Compare expression="none">' + t(60, 200, 'C none', '[HEART_RATE]')
      + '</Compare><Default>' + t(60, 200, 'C beat', '[HEART_RATE]') + '</Default></Condition>')
s += own(3, 60, 250, 170, 'MESSAGE', t(0, 0, 'N', '[UNREAD_NOTIFICATION_COUNT]')) + slot(3, 60, 250, 170, 'DAY_AND_DATE', 'SHORT_TEXT', '..........', NOTHING)
s += slot(4, 260, 100, 170, 'UNREAD_NOTIFICATION_COUNT', 'SHORT_TEXT', 'N', NOTHING).replace(
    '<Complication type="SHORT_TEXT">', '<Complication type="SHORT_TEXT"><Group name="go" x="0" y="0" width="170" height="44"><Launch target="MESSAGE"/>', 1).replace('</Complication>', '</Group></Complication>', 1)
s += slot(5, 260, 150, 170, 'STEP_COUNT', 'SHORT_TEXT', 'S', NOTHING)
s += own(5, 260, 150, 170, 'SETTINGS', t(110, 0, '', '[SECOND]', fmt='%d', w=60))  # our own above a slot
s += own(6, 260, 200, 170, 'MESSAGE', t(0, 0, 'M', '[UNREAD_NOTIFICATION_COUNT]')) + own(7, 290, 200, 170, 'SETTINGS', t(80, 0, 'P', '[SECOND]', fmt='%d', w=90))  # two of our own, one above the other
s += t(200, 400, '', '[SECOND]', fmt='%d')
exec(body[body.index('\nwith open(') + 1:])
