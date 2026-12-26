"""Bungkus models/*.glb jadi models/*.json (base64) kerana sesetengah hos tak menghidangkan .glb.
Jalankan semula selepas mana-mana model dibina."""
import base64, glob, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
for f in sorted(glob.glob(os.path.join(D, '*.glb'))):
    with open(f, 'rb') as a, open(f[:-4] + '.json', 'w') as b:
        json.dump({'glb': base64.b64encode(a.read()).decode()}, b)
