import requests,bs4
from urllib.parse import urljoin
from pathlib import Path
u='https://svs.gsfc.nasa.gov/4720/'
s=bs4.BeautifulSoup(requests.get(u,timeout=15).content,'html.parser')
link=next(a['href'] for a in s.select('a[href]') if a['href'].endswith('lroc_color_poles_2k.tif'))
print(link)
r=requests.get(urljoin(u,link),timeout=30)
r.raise_for_status()
from PIL import Image
import io
Image.open(io.BytesIO(r.content)).convert('RGB').save('lunar.png')
