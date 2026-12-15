"""Exercise both quote bars with synthetic data and Chromium touch input."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / "index.html").read_text()
html = html.replace("render(); grow();\ntry{ const sw=", """
db.folders=[{id:'f',name:'test'}];
db.chars=[{id:'a',name:'架空A'},{id:'b',name:'架空B'}];
openFolder('f');
composerTags=['a','b'];
renderComposerTags();
window.openTestEdit=()=>editMemo({id:'m',text:'',tags:['a','b']});
try{ const sw=""")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page(viewport={"width":390,"height":844},has_touch=True,
                            is_mobile=True,service_workers="block")
    page.route("**/*",lambda r:r.fulfill(content_type="text/html",body=html)
               if r.request.url=="https://test.invalid/" else r.abort())
    page.goto("https://test.invalid/")
    for field,bar in [('#input','#composerQuickBar'),('#editArea','#editQuickBar')]:
        if field=='#editArea':
            page.evaluate('openTestEdit()')
        area=page.locator(field)
        area.fill('前後')
        area.evaluate("""el=>{
          el.setSelectionRange(1,1);
          window.blurs=0;
          el.onblur=()=>window.blurs++;
          window.nativeTaps=0;
          document.addEventListener('touchend',e=>{
            if(!e.defaultPrevented)window.nativeTaps++;
          },{once:true});
        }""")
        def chip(cid):
            return page.locator(f'{bar} [data-qi="{cid}"]')
        def chip_style():
            return chip('a').evaluate("""el=>{
              const s=getComputedStyle(el);
              return [s.backgroundColor,s.color,s.opacity,s.webkitTapHighlightColor,s.appearance];
            }""")
        initial=chip_style()
        assert initial[2:]==['1','rgba(0, 0, 0, 0)','none']
        chip('a').tap()
        assert chip_style()==initial
        assert area.input_value()=='前架空A「」後'
        assert area.evaluate("el=>el.selectionStart===5&&el.selectionEnd===5")
        assert page.evaluate("nativeTaps===0"), "tap still goes through native click/focus"
        page.keyboard.insert_text('台詞')
        page.keyboard.press('ArrowRight')
        chip('b').tap()
        assert area.input_value()=='前架空A「台詞」架空B「」後'
        area.evaluate('el=>el.setSelectionRange(1,el.value.length-1)')
        chip('').click()
        assert area.input_value()=='前「」後'
        assert area.evaluate("el=>el===document.activeElement&&blurs===0")
        rect=chip('a').bounding_box()
        # Hit the transparent padding, rounded corner and empty bar space.
        for dx,dy in [(30,-6),(1,1),(30,34)]:
            area.evaluate('el=>el.select()')
            x,y=rect['x']+dx,rect['y']+dy
            assert page.evaluate("p=>document.elementFromPoint(...p).dataset.qi", [x,y])=='a'
            page.touchscreen.tap(x,y)
            assert area.input_value()=='架空A「」'
        other=chip('b').bounding_box()
        page.touchscreen.tap((rect['x']+rect['width']+other['x'])/2,rect['y']+14)
        assert area.input_value()=='架空A「」'
        assert area.evaluate("el=>el===document.activeElement&&blurs===0")
        area.fill('前「」後')
        area.evaluate('el=>el.setSelectionRange(2,2)')
        session=page.context.new_cdp_session(page)
        for event,dx in [('touchStart',0),('touchMove',35),('touchEnd',0)]:
            points=[] if event=='touchEnd' else [{'x':rect['x']+10+dx,'y':rect['y']+12}]
            session.send('Input.dispatchTouchEvent',{'type':event,'touchPoints':points})
        assert area.input_value()=='前「」後'
        area.evaluate('el=>el.blur()')
        chip('a').tap()
        assert area.evaluate("el=>el===document.activeElement&&el.value==='前「架空A「」」後'")
    print('quote bars PASS')
    browser.close()
