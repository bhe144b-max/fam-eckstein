import base64, os, re, shutil, sys, urllib.request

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

os.makedirs('public', exist_ok=True)

password = os.environ.get('SITE_PASSWORD', '').strip()
if password and len(password) < 8:
    sys.exit('SITE_PASSWORD is too short. Use at least 8 characters.')


def lock(page):
    """Encrypt a page so it can only be read with the family password."""
    if not password:
        return page
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600000).derive(password.encode())
    data = base64.b64encode(salt + iv + AESGCM(key).encrypt(iv, page.encode(), None)).decode()
    return open('lock.html', encoding='utf-8').read().replace('__DATA__', data)


for source, target in [('template.html', 'index.html'), ('photos.html', 'photos.html'),
                       ('contacts.html', 'contacts.html'), ('password.html', 'password.html')]:
    page = open(source, encoding='utf-8').read()
    page = page.replace('__ALBUM_LINK__', link.replace('"', '%22')).replace('__PHOTOS__', gallery)
    open('public/' + target, 'w', encoding='utf-8').write(lock(page))
if not password:
    print('::warning::No SITE_PASSWORD secret, so the site is NOT password protected.')
shutil.copy('background.mp4', 'public/')
print(len(photos), 'photos')
