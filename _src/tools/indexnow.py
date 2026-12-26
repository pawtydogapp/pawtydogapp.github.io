"""Tell Bing and the other IndexNow engines only about pages whose words really changed.
Run after a push is live:  python3 _src/tools/indexnow.py          (shows the list, sends nothing)
                           python3 _src/tools/indexnow.py --send   (sends it, then remembers it)
Layout, style, menu, footer and related-link changes are ignored. indexnow-sent.json holds what was last reported."""
import json, os, re, sys, urllib.request
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = 'd561a2cb0ec6dbb53af9f4229bc8a127'; HOST = 'pawtyapp.com'
now = json.load(open(os.path.join(SRC, 'texthash.json'), encoding='utf-8'))
listed = set(re.findall(r'<loc>(.*?)</loc>', open(os.path.join(SRC, '..', 'sitemap.xml'), encoding='utf-8').read()))
now = {u: h for u, h in now.items() if u in listed}
P = os.path.join(SRC, 'indexnow-sent.json')
if '--seed' in sys.argv:
    json.dump(now, open(P, 'w', encoding='utf-8'), indent=0, sort_keys=True); print('remembered', len(now)); sys.exit()
sent = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}
urls = sorted(u for u, h in now.items() if sent.get(u) != h) + sorted(set(sent) - set(now))
print(len(urls), 'changed, new or removed pages'); print('\n'.join(urls))
if '--send' in sys.argv and urls:
    body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls}).encode()
    r = urllib.request.urlopen(urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'}), timeout=30)
    print('IndexNow answered', r.status)
    json.dump(now, open(P, 'w', encoding='utf-8'), indent=0, sort_keys=True)
