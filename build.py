import base64, subprocess, glob, gzip, xml.etree.ElementTree as ET

repo = base64.b64decode('aHR0cHM6Ly9naXRodWIuY29tL2lwdHYtb3JnL2VwZy5naXQ=').decode()
subprocess.run(['git', 'clone', '--depth', '1', repo], check=True)
subprocess.run(['npm', 'install'], cwd='epg', check=True)

sites = [
    ('sites/polsatbox.pl/polsatbox.pl', '../pl.xml'),
    ('sites/tv.wp.pl/tv.wp.pl', '../pl2.xml'),
    ('sites/://sky.com', '../uk.xml'),
    ('sites/://tvguide.com', '../us.xml')
]

for s, out in sites:
    subprocess.run(['npx', 'epg-grabber', '--config=' + s + '.config.js', '--channels=' + s + '.channels.xml', '--output=' + out, '--days=2'], cwd='epg')

root = ET.Element('tv')
seen = set()
for p in glob.glob('*.xml'):
    try:
        t = ET.parse(p).getroot()
        for c in t.findall('channel'):
            cid = c.get('id')
            if cid and cid not in seen:
                seen.add(cid)
                root.append(c)
        for pr in t.findall('programme'):
            root.append(pr)
        print('OK:', p)
    except Exception as e:
        print('ERR:', p, e)

print('SUMA KANALOW:', len(seen))
with gzip.open('guide.xml.gz', 'wb') as f:
    f.write(ET.tostring(root, encoding='utf-8', xml_declaration=True))
