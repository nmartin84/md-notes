"""Regression tests for Fieldnotes' clipboard handlers.

Use real Chromium selections, keyboard events and a private origin filesystem.
Synthetic ClipboardEvents keep the machine's clipboard and notebooks untouched.
"""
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
    def idle():
        p.wait_for_function('!loading')
        p.keyboard.press('Control+s')
        p.wait_for_function('!changed.size')
    def start():
        click('pick')
        p.wait_for_selector('.empty-note')
        click('new')
        p.fill('#composer [name=title]','Paste')
        p.press('#composer [name=title]','Enter')
        p.wait_for_selector('#rendered')
        p.wait_for_function("document.activeElement===editor()")
    def paste(text=None,html=None,file=False,target='#rendered',before=False):
        return p.locator(target).evaluate(r"""(el,[text,html,file,before])=>{
          const dt=new DataTransfer();
          if(text!==null)dt.setData('text/plain',text);
          if(html!==null)dt.setData('text/html',html);
          if(file)dt.items.add(new File([Uint8Array.from(atob('R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw=='),c=>c.charCodeAt(0))],'clip.gif',{type:'image/gif'}));
          const opts={bubbles:true,cancelable:true};
          const e=before?new InputEvent('beforeinput',{...opts,dataTransfer:dt,inputType:'insertFromPaste'}):
                  new ClipboardEvent('paste',{...opts,clipboardData:dt});
          return !el.dispatchEvent(e)
        }""",[text,html,file,before])
    def select_all():
        p.focus('#rendered')
        p.keyboard.press('Control+a')
    def raw():return p.evaluate("docs[current].md")
    start()
    def disk():
        idle()
        return p.evaluate("async()=> (await docs[current].handle.getFile()).text()")
    def replace(text):
        select_all()
        assert paste(text)
    def follow(expected):
        assert p.evaluate("document.activeElement===editor() && editor().isContentEditable && !!selected() && !composing && !loading")
        p.keyboard.type('EDIT')
        assert 'EDIT' in p.inner_text('article'),expected[-90:]
        assert raw()==expected,(raw()[-90:],expected[-90:])
        assert disk()==expected
    def select(text):
        p.evaluate("""text=>{
          const walk=document.createTreeWalker(editor(),NodeFilter.SHOW_TEXT);
          while(walk.nextNode()){
            const n=walk.currentNode,at=n.data.indexOf(text);
            if(at<0)continue;
            getSelection().setBaseAndExtent(n,at,n,at+text.length);
            return;
          }
          throw Error('Missing selection '+text)
        }""",text)
    def copy(action='copy'):
        return p.evaluate("""type=>{
          const dt=new DataTransfer();
          editor().dispatchEvent(new ClipboardEvent(type,{bubbles:true,cancelable:true,clipboardData:dt}));
          return dt.getData('text/plain')
        }""",action)

    # Fresh note, Windows newlines, non-ASCII, paragraph and selection replacement.
    assert paste("One\r\n\r\nTwo 👩‍💻")
    follow('One\n\nTwo 👩‍💻EDIT')
    select("One")
    assert paste("Alpha",html='<h1>This fallback should be ignored</h1>')
    assert raw()=='Alpha\n\nTwo 👩‍💻EDIT'
    p.keyboard.press('Control+z')
    assert raw()=='One\n\nTwo 👩‍💻EDIT'
    p.keyboard.press('Control+Shift+z')
    assert raw()=='Alpha\n\nTwo 👩‍💻EDIT'
    select("Two")
    paste('Second',before=True)
    assert disk()=='Alpha\n\nSecond 👩‍💻EDIT'
    select_all()
    base=raw()
    paste()
    assert raw()==base
    paste(html='<style>body{display:none}</style><script>window.unsafe=1</script>')
    assert raw()==base
    paste(html='<p>Build <b>steps</b></p><p>Test<br>Ship</p>')
    follow('Build steps\nTest\nShipEDIT')
    select_all()
    paste('A\tB\r\n1\t2',html='<table><tr><td>A</td></tr></table>',file=True)
    follow('A\tB\n1\t2EDIT')
    assert p.evaluate('attachments.size')==0
    select_all()
    paste(html='<table><tr><td>One</td><td>Two</td></tr><tr><td>3</td><td>4</td></tr></table>')
    follow('One\tTwo\n3\t4EDIT')
    replace('\ufeffNul\x00 and\u200b zero-width\rline')
    follow('Nul and zero-width\nlineEDIT')
    p.reload()
    p.wait_for_selector('#rendered')
    assert raw()=='Nul and zero-width\nlineEDIT'

    # A key pressed immediately after a structural paste used to disappear
    # into hidden Markdown, or turn a closing delimiter into code.
    table='| Service | Status |\n|---|---|\n| Data | OK |'
    for block in [table,table+'\n','```sql\nselect * from events\n```',
                  '~~~python\nprint(1)\n~~~','```mermaid\nflowchart LR\nA-->B\n```',
                  '![Missing](absent.png)','---','[ref]: https://example.test','> [!TIP]']:
        replace('# Paste\n\n'+block)
        assert raw()=='# Paste\n\n'+block
        p.keyboard.press('Control+z')
        p.keyboard.press('Control+y')
        follow('# Paste\n\n'+block.rstrip('\n')+'\n\nEDIT')
        replace('One\n\nReplace here\n\nThree')
        select('Replace here')
        paste(block)
        follow('One\n\n'+block.rstrip('\n')+'\n\nEDIT\n\nThree')
    replace(table)
    select('OK')
    paste('a|b\nnext')
    follow(table.replace('OK',r'a\|b nextEDIT'))
    assert p.locator('tbody td').count()==2
    replace('```sql\nold\n```')
    select('old')
    paste('select 1;\r\n```\r\n-- end')
    follow('````sql\nselect 1;\n```\n-- endEDIT\n````')
    assert p.locator('.codePanel').count()==1

    # Copy the actual body across files, never the banner, date or code toolbar.
    original='# Runbook\n\n> [!NOTE] Check logs\n> Look for errors.\n\n- [ ] Report\n\n```js\nlet n=3;\n```'
    replace(original)
    select_all()
    assert copy()==original
    text=copy('cut')
    assert raw()=='' and text==original
    p.keyboard.press('Control+z')
    assert disk()==original
    click('new')
    p.fill('#composer [name=title]','Copy')
    p.press('#composer [name=title]','Enter')
    p.wait_for_function('document.activeElement===editor()')
    replace(text)
    follow(original+'\n\nEDIT')
    assert p.locator('article .task').count()==1
    assert p.locator('article .callout').count()==1

    # Use actual rendered ranges with different start/end nodes. Keep the
    # DataTransfer across notes to test all the formats, not only plain text.
    def drag(first,last=None,reverse=False):
        p.evaluate("""([first,last,reverse])=>{
          const a=editor().querySelector(first),b=editor().querySelector(last);
          editor().focus();
          if(reverse)getSelection().setBaseAndExtent(b,b.childNodes.length,a,0);
          else getSelection().setBaseAndExtent(a,0,b,b.childNodes.length);
        }""",[first,last or first,reverse])
    def transfer(action='copy'):
        return p.evaluate("""type=>{
          window.clip=new DataTransfer();
          const e=new ClipboardEvent(type,{bubbles:true,cancelable:true,clipboardData:window.clip});
          editor().dispatchEvent(e);
          if(!e.defaultPrevented)throw Error('Native UI text would be copied');
          return window.clip.getData('text/plain')
        }""",action)
    def insert():
        p.evaluate("""()=>editor().dispatchEvent(new ClipboardEvent('paste',
                     {bubbles:true,cancelable:true,clipboardData:window.clip}))""")
    rich=('# Release\n\n## Deployment\n\nRead **bold words** and *italics*, ~~old~~, ==marked== and `a.b`. '
          'See [SQL guide](Paste.md#sql).\n\n> [!TIP] Remember\n> Make a backup.\n\n'
          '- [x] Validate\n- [ ] Deploy\n\n'+table+'\n\n```sql\nselect id from users\n```')
    replace(rich)
    for first,last,expected in [
        ('h1',None,'# Release'),('h2',None,'## Deployment'),
        ('strong','em','**bold words** and *italics*'),
        ('s',None,'~~old~~'),('mark',None,'==marked=='),('p code',None,'`a.b`'),
        ('a',None,'[SQL guide](Paste.md#sql)'),
        ('h4','blockquote p','> [!TIP] Remember\n> Make a backup.'),
        ('li:first-child','li:last-child','- [x] Validate\n- [ ] Deploy'),
        ('th:first-child','td:last-child',table),
        ('pre code',None,'```sql\nselect id from users\n```'),
        ('h1','pre code',rich)]:
        drag(first,last,True)
        assert transfer()==expected,first
    html=p.evaluate("window.clip.getData('text/html')")
    assert '<strong>bold words</strong>' in html and '<table>' in html and '<pre>' in html
    assert 'Add tags' not in html and '<button' not in html and 'data-offset' not in html
    select('words')
    assert transfer()=='**words**'
    insert()
    assert raw()==rich
    select('bold words')
    assert transfer('cut')=='**bold words**'
    assert raw()==rich.replace('**bold words**','')
    p.keyboard.press('Control+z')
    assert raw()==rich
    drag('h2','li:last-child')
    portion=rich[rich.index('## Deployment'):rich.index('\n\n| Service')]
    assert transfer()==portion
    p.keyboard.press('Control+End')
    insert()
    assert disk()==rich+'\n\n'+portion
    assert p.locator('article .callout').count()==2 and p.locator('article .task').count()==4
    p.keyboard.press('Control+z')
    assert raw()==rich
    replace('***both words*** and [**heavy** label](Paste.md)')
    select('th wor')
    assert transfer()=='***th wor***'
    select('both words')
    assert transfer('cut')=='***both words***'
    assert raw()==' and [**heavy** label](Paste.md)'
    select('heavy')
    assert transfer()=='[**heavy**](Paste.md)'
    replace('Paste here')
    select('here')
    insert()
    assert disk()=='Paste [**heavy**](Paste.md)'
    assert p.locator('article a strong').inner_text()=='heavy'
    replace('prefix')
    paste(file=True)
    p.wait_for_function("!loading && docs[current].md.includes('clip.gif')")
    drag('.mediaRow')
    assert transfer()=='![clip](Attachments/clip.gif)'
    cross=rich+'\n\n![clip](Attachments/clip.gif)\n\n`[example](Paste.md)`'
    replace(cross)
    select_all()
    assert transfer()==cross
    idle()
    click('new')
    p.fill('#composer [name=title]','Nested')
    p.select_option('#destination','Notes')
    p.press('#composer [name=title]','Enter')
    p.wait_for_function("document.activeElement===editor()")
    select_all()
    insert()
    expected=cross.replace('](Paste.md#sql)','](../Paste.md#sql)').replace('](Attachments/','](../Attachments/')
    assert disk()==expected,raw()
    assert p.locator('article a[data-act^="note:"]').count()==1
    p.wait_for_function("document.querySelector('article .noteImage')?.naturalWidth===1")
    assert p.locator('article .callout').count()==1 and p.locator('article .task').count()==2
    assert p.locator('article table').count()==1 and p.locator('article pre code').inner_text()=='select id from users'
    # The menu command should also work on a note that is not open.
    p.evaluate("""()=>Object.defineProperty(navigator,'clipboard',{value:{write:async items=>{
        const dt=new DataTransfer();
        for(const type of items[0].types)dt.setData(type,await (await items[0].getType(type)).text());
        window.clip=dt;window.menuCopied=true;
    }}})""")
    src=p.evaluate("paths.get('Copy.md')")
    p.evaluate("id=>manageNote(id)",src)
    click('copyNote:'+str(src))
    p.wait_for_function('window.menuCopied')
    assert p.evaluate("window.clip.getData('text/plain')")==cross
    replace('Replace me')
    select_all()
    insert()
    assert disk()==expected
    p.reload()
    p.wait_for_selector('#rendered')
    assert raw()==expected
    assert p.locator('article table').count()==1 and p.locator('article .task').count()==2
    p.evaluate("goto(paths.get('Copy.md'))")

    # Copying a tracked task must leave both copies independently editable.
    marker='0123456789abcdef'
    pair=('- [ ] <!--fn:'+marker+' flag=critical--> Validate\n'
          '- [ ] <!--fn:fedcba9876543210 after='+marker+'--> Deploy')
    replace(pair)
    select_all()
    pair_copy=copy()
    replace(pair_copy)
    assert raw()==pair
    p.keyboard.press('Control+End')
    paste('\n\n'+pair_copy)
    board=p.evaluate("()=>{const b=taskBoard();return [b.duplicates.size,b.rows.filter(t=>t.id===current&&t.text==='Deploy').map(t=>t.wait[0])]}")
    assert board[0]==0 and len(board[1])==2 and board[1][0]!=board[1][1],board
    assert disk().startswith(pair)

    # Interrupted IME and a temporarily unavailable selection.
    replace('Hello world')
    select('world')
    p.evaluate("editor().dispatchEvent(new CompositionEvent('compositionstart',{bubbles:true}))")
    paste('replacement')
    p.evaluate("editor().dispatchEvent(new CompositionEvent('compositionend',{bubbles:true,data:'stale'}))")
    follow('Hello replacementEDIT')
    p.evaluate("getSelection().removeAllRanges()")
    paste('Next')
    follow('Hello replacementEDIT\n\nNextEDIT')

    # Image-only paste must import, release the busy lock and restore typing.
    replace('Image')
    paste(file=True)
    p.wait_for_function("!loading && docs[current].md.includes('clip%202.gif')")
    p.wait_for_function("document.querySelector('article img.noteImage')?.naturalWidth===1")
    follow('Image\n\n![clip 2](Attachments/clip%202.gif)\n\nEDIT')
    # A rejected attachment must also leave the editor usable.
    replace('Keep this')
    p.evaluate("""()=>{
        const dt=new DataTransfer();
        dt.items.add(new File([new Uint8Array([0,255])],'broken.md'));
        editor().dispatchEvent(new ClipboardEvent('paste',{bubbles:true,cancelable:true,clipboardData:dt}));
    }""")
    p.wait_for_function('!loading')
    follow('Keep thisEDIT')

    # Large log with Markdown-like tokens, then save, reconnect and edit.
    log='```text\n'+('2026-12-17T08:22:00Z [info] Load 42 mapped (a|b) => done\n'*2000)+'```'
    replace(log)
    follow(log+'\n\nEDIT')
    p.reload()
    p.wait_for_selector('#rendered')
    assert raw()==log+'\n\nEDIT'
    select('EDIT')
    paste('Still editable')
    follow(log+'\n\nStill editableEDIT')
    assert not errors
    click('tab:scratch')
    p.focus('#draft')
    paste(html='<p>From clipboard</p>',target='#draft')
    assert p.input_value('#draft')=='From clipboard'
    paste(' no\x00 nulls',target='#draft')
    assert p.input_value('#draft')=='From clipboard no nulls'
    browser.close()
print('Clipboard workflows passed')
