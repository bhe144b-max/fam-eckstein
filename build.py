import os, re, shutil, sys, urllib.request

link = os.environ.get('ALBUM_LINK', '').strip()
if not link.startswith(('https://photos.app.goo.gl/', 'https://photos.google.com/')):
    sys.exit('Add your album link as a secret named ALBUM_LINK.')

request = urllib.request.Request(link, headers={'User-Agent': 'Mozilla/5.0'})
page = urllib.request.urlopen(request, timeout=60).read().decode('utf-8', 'replace')
found = re.findall(r'\["(https://lh3\.googleusercontent\.com/pw/[A-Za-z0-9_\-]+)",\d+,\d+', page)
photos = list(dict.fromkeys(found))
if not photos:
    sys.exit('No photos found. The old website stays online.')

gallery = ''.join(
    f'<a href="{u}=w1600" target="_blank" rel="noopener noreferrer">'
    f'<img src="{u}=w400-h400-c" alt="Family photo" loading="lazy" referrerpolicy="no-referrer"></a>'
    for u in photos)

html = open('template.html', encoding='utf-8').read()
html = html.replace('__ALBUM_LINK__', link.replace('"', '%22')).replace('__PHOTOS__', gallery)
os.makedirs('public', exist_ok=True)
open('public/index.html', 'w', encoding='utf-8').write(html)
shutil.copy('background.mp4', 'public/')
print(len(photos), 'photos')
