from playwright.sync_api import sync_playwright
from pathlib import Path
import os
p=Path(__file__).resolve().parent
with sync_playwright() as pw:
 browser=pw.chromium.launch(**({'executable_path': os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}))
 page=browser.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
 errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((p/'mix-map-v7.html').read_text())
 assert page.locator('.mxrow').count()==8
 assert page.locator('.mxflane').count()==48
 assert page.locator('.mxband').count()==31, page.locator('.mxband').count()
 print('initial rows, lanes, bands OK')
 def band(i,j):return page.locator(f'#flane{i}_{j} .mxband')
 def data(i,j):return page.evaluate(f'tracks[{i}].b[{j}]')
 band(0,0).dblclick(); assert page.locator('.mxfeditor').count()==1
 page.locator('[data-bound=low]').fill('55');page.locator('[data-bound=high]').fill('1.25k');page.locator('[data-action=apply]').click();assert data(0,0)==[55,1250]
 print('Hz numeric editor OK')
 band(0,0).dblclick();page.locator('[data-mode=oct]').click();page.locator('[data-bound=low]').select_option('1');page.locator('[data-bound=high]').select_option('3');page.locator('[data-action=apply]').click();assert abs(data(0,0)[1]/data(0,0)[0]-4)<1e-8
 print('octave editor OK')
 b=band(0,0).bounding_box();w=page.locator('#flane0_0').bounding_box()['width'];a=data(0,0);dx=w*__import__('math').log(2)/__import__('math').log(1000)
 page.mouse.move(b['x']+b['width']/2,b['y']+3);page.mouse.down();page.mouse.move(b['x']+b['width']/2+dx,b['y']+3,steps=10);page.mouse.up(); assert abs(data(0,0)[0]/a[0]-2)<1e-8
 print('body drag OK')
 b=band(0,0).bounding_box();a=data(0,0);page.mouse.move(b['x']+b['width']-2,b['y']+3);page.mouse.down();page.mouse.move(b['x']+b['width']-2+dx,b['y']+3,steps=10);page.mouse.up();assert abs(data(0,0)[1]/a[1]-2)<1e-8
 print('edge drag OK')
 lane=page.locator('#flane0_3');lane.dblclick(); assert abs(data(0,3)[1]/data(0,3)[0]-2)<1e-8
 band(0,3).dblclick();page.locator('.mxfetrash').click(); assert data(0,3) is None
 print('create/delete OK')
 for par,val in [('pan','-27'),('rms','-20.5'),('peak','-4.7')]:
  page.locator(f'[data-edit={par}][data-track="0"]').dblclick();page.locator('.mxeditor input').fill(val);page.locator('.mxeditor input').press('Enter');assert page.evaluate(f'tracks[0].{par}')==float(val)
 print('PAN / RMS / Peak readout numeric entry OK')
 page.locator('[data-edit=rms][data-track="0"]').dblclick();page.locator('.mxeditor input').fill('0');page.locator('.mxeditor input').press('Enter');assert page.evaluate('tracks[0].rms===tracks[0].peak')
 print('RMS <= peak guard OK')
 page.locator('#panrange0').dblclick();assert page.locator('.mxeditor').count()==1;page.locator('.mxeditor input').press('Escape')
 print('slider double-click opens editor OK')
 print('errors:',errors);assert not errors
 browser.close()
