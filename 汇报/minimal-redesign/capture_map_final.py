from playwright.sync_api import sync_playwright
import pathlib

url = pathlib.Path(r'c:/Users/Lenovo/WorkBuddy/数境/shujing-app/index.html').as_uri()
out = pathlib.Path(r'c:/Users/Lenovo/WorkBuddy/数境/汇报/minimal-redesign')
HIDE = "#topbar,#quest,#stick,#actBtn,#moveHint,#pcHint,#actHint,#banner,#toast,#upbar,#news,#fps{display:none!important}"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r'C:/Program Files/Google/Chrome/Application/chrome.exe', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.add_init_script("""
      try{
        localStorage.setItem('himath_lastmode','adv');
        localStorage.setItem('genji_v1_intro','1');
        localStorage.setItem('genji_blaze_v1_intro','1');
        localStorage.setItem('genji_fps','0');
      }catch(e){}
    """)
    pg.goto(url)
    pg.wait_for_timeout(2200)
    if pg.evaluate("!document.getElementById('news').hidden"):
        pg.click('#news .btn')
    pg.wait_for_timeout(500)
    pg.add_style_tag(content=HIDE)
    pg.evaluate("drawMiniMap=function(){};")
    pg.evaluate("""(()=>{
      const R = REGIONS[0].rect;
      const tx = R[0]+R[2]/2-30, ty = R[1]+R[3]/2-150;
      let best=null,bd=1e9;
      for(let y=ty-90;y<=ty+90;y+=10) for(let x=tx-90;x<=tx+90;x+=10){
        if(walkable(x,y)){const d=(x-tx)**2+(y-ty)**2; if(d<bd){bd=d;best=[x,y];}}
      }
      if(best){state.x=best[0]; state.y=best[1];}
      return best;
    })()""")
    pg.wait_for_timeout(1500)
    pg.screenshot(path=str(out / 'map_bg3.png'))
    print('ok', pg.evaluate("({cx:cam.x,cy:cam.y,x:state.x,y:state.y})"))
    b.close()
