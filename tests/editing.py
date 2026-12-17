"""Keyboard, cut and filename regressions in an isolated Chromium workspace."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page(viewport={"width":1366,"height":900})
    p.set_default_timeout(3500)
    errors=[]
    p.on('pageerror',lambda e:(print(e.stack),errors.append(e)))
    p.add_init_script("""window.showDirectoryPicker=async()=>(await navigator.storage.getDirectory()).getDirectoryHandle('Paste tests',{create:true})""")
    p.route('https://fieldnotes.test/**',lambda route:route.fulfill(path='index.html',content_type='text/html'))
    p.goto('https://fieldnotes.test/')
    def click(a):p.locator('[data-act="'+a+'"]:visible').first.click()
    def idle():p.wait_for_function('!loading&&!changed.size')
    def start():
        click('pick')
        p.wait_for_selector('.empty-note')
        click('new')
        p.fill('#composer [name=title]','Paste')
        p.press('#composer [name=title]','Enter')
        p.wait_for_selector('#rendered')
        p.wait_for_function("document.activeElement===editor()")
    def select_all():
        p.focus('#rendered')
        p.keyboard.press('Control+a')
    def raw():return p.evaluate("docs[current].md")
    start()
    key=p.keyboard.press
    def check(expected):
        assert raw()==expected,(raw(),expected)
        assert p.evaluate('editor().isContentEditable')
    def load(text):
        select_all()
        p.keyboard.insert_text(text)
        check(text)
    def pos(a,b=None):
        p.evaluate("([a,b])=>restore(a,b)",[a,a if b is None else b])
    def cut(css=None):
        return p.evaluate("""css=>{
            if(css){
                const r=document.createRange();
                r.selectNodeContents(editor().querySelector(css));
                getSelection().removeAllRanges();getSelection().addRange(r);
            }
            window.data=new DataTransfer();
            const e=new ClipboardEvent('cut',{bubbles:true,cancelable:true,clipboardData:data});
            editor().dispatchEvent(e);
            if(!e.defaultPrevented)throw Error('Unhandled cut');
            return data.getData('text/plain')
        }""",css)
    def paste():
        p.evaluate("""()=>editor().dispatchEvent(new ClipboardEvent('paste',
                      {bubbles:true,cancelable:true,clipboardData:data}))""")
    def disk():
        key('Control+s')
        idle()
        return p.evaluate("async()=> (await docs[current].handle.getFile()).text()")

    check('')
    assert p.inner_text('#pageTitle')=='Paste'
    assert p.locator('#pageTitle').evaluate("""el=>!el.isContentEditable&&
        !editor().contains(el)&&getComputedStyle(el).userSelect==='none'""")
    load('# An independent heading\n\nBody')
    select_all()
    assert cut()=='# An independent heading\n\nBody'
    assert p.inner_text('#pageTitle')=='Paste'
    key('Control+z')
    assert disk()=='# An independent heading\n\nBody'
    click('options')
    p.locator('#modal [data-act^="rename:"]').click()
    p.fill('#modal [name=title]','Log.2026')
    p.click('#modal [type=submit]')
    p.wait_for_function("document.querySelector('#pageTitle')?.textContent==='Log.2026'")
    assert p.inner_text('#rendered h1')=='An independent heading'

    block='start\n\n```js\nconst x=42;\n```\n\nend'
    for at,k in [(block.index('end'),'Backspace'),(5,'Delete'),
                 (block.index('const'),'Backspace'),(block.index(';')+1,'Delete')]:
        load(block)
        pos(at)
        key(k)
        check(block)
        key('q')
        check(block[:at]+'q'+block[at:])
        assert p.locator('.codePanel').count()==1
    load(block)
    assert cut('pre code')=='const x=42;'
    check(block.replace('const x=42;',''))
    key('q')
    check(block.replace('const x=42;','q'))
    key('Control+z')
    key('Control+z')
    check(block)
    key('Control+y')
    paste()
    check(block)
    pos(block.index('x='),block.index('end')+1)
    assert cut()=='```js\nx=42;\n```\n\ne'
    check('start\n\n```js\nconst \n```\n\nnd')
    key('Control+z')
    pos(3,block.index('x='))
    assert cut()=='rt\n\n```js\nconst \n```'
    check('sta\n\n```js\nx=42;\n```\n\nend')
    load('```js\n```\n\nafter')
    pos(6)
    key('x')
    check('```js\nx\n```\n\nafter')
    key('Backspace')
    key('Backspace')
    key('z')
    check('z\n\nafter')
    load('  ~~~js\n  one\n  ~~~')
    p.select_option('#rendered .language','sql')
    check('  ~~~sql\n  one\n  ~~~')
    key('Shift+Tab')
    check('  ~~~sql\none\n  ~~~')
    key('Tab')
    check('  ~~~sql\n  one\n  ~~~')
    key('Control+Enter')
    key('z')
    check('  ~~~sql\n  one\n  ~~~\n\nz')
    load('```js')
    key('Enter')
    key('x')
    key('Enter')
    key('y')
    check('```js\nx\ny\n```')
    # Reopening an editor with the caret at EOF must not append to the
    # invisible closing delimiter, even with no trailing newline.
    pos(len(raw()))
    key('Backspace')
    key('q')
    check('```js\nx\ny\n```\n\nq')
    load('- Parent\n  ```js')
    key('Enter')
    key('x')
    check('- Parent\n  ```js\n  x\n  ```')
    assert p.locator('li .codePanel').count()==1

    for label,end in [('**bold**','**'),('*word*','*'),('[link](url)','](url)')]:
        line='- '+label
        load(line)
        pos(len(line)-len(end))
        key('Enter')
        key('x')
        check(line+'\n- x')

    for bullet in ['- ','- [ ] ','1. ']:
        second=bullet.replace('1.','2.')
        third=bullet.replace('1.','3.')
        text=bullet+'Alpha\n'+second+'Beta\n'+third+'Gamma'
        load(text)
        assert cut('li:nth-child(2)')==second+'Beta'
        check(bullet+'Alpha\n'+second+'Gamma')
        paste()
        check(text)
        assert p.locator('#rendered li').count()==3
        assert cut('li:nth-child(3)')==third+'Gamma'
        check(bullet+'Alpha\n'+second+'Beta')
        paste()
        check(text)
        key('Control+z')
        key('Control+z')
        key('Control+z')
        key('x')
        check(bullet+'Alpha\n'+second+'xGamma')
        load(text)
        key('Enter')
        key('Enter')
        key('z')
        check(text+'\n\nz')
        load(text)
        pos(text.index('Beta'))
        key('Backspace')
        check(bullet+'Alpha\n\nBeta\n\n'+second+'Gamma')
        assert p.locator('#rendered li').count()==2
    load('1. First\n2. Last')
    pos(8)
    key('Enter')
    key('x')
    check('1. First\n2. x\n3. Last')
    pos(8)
    key('Delete')
    check('1. Firstx\n2. Last')
    load('- Parent\n- Child')
    key('Tab')
    check('- Parent\n  - Child')
    assert p.locator('li li').count()==1
    key('Shift+Tab')
    check('- Parent\n- Child')
    task='- [x] <!--fn:0123456789abcdef--> Done'
    load('- [ ] First\n'+task+'\n- [ ] Last')
    assert cut('li:nth-child(2)')==task
    paste()
    check('- [ ] First\n'+task+'\n- [ ] Last')
    load(task)
    key('Enter')
    key('x')
    check(task+'\n- [ ] x')
    key('Enter')
    key('Enter')
    key('y')
    assert disk()==task+'\n- [ ] x\n\ny'

    # Existing matching title lines stay on disk, outside the editable range.
    old='---\r\ntags: ["Ops"]\r\n---\r\n# Legacy\r\n\r\nExisting'
    p.evaluate("async text=>goto(await addDoc('Legacy','',text))",old)
    assert p.inner_text('#pageTitle')=='Legacy'
    assert p.locator('#rendered h1').count()==0
    select_all()
    assert cut()=='Existing'
    key('x')
    assert disk()==old.replace('Existing','x')
    assert not errors,errors
    browser.close()
    print('Editing workflows passed')
