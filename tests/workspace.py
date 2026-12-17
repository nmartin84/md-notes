from pathlib import Path
# Run from the project root with Playwright. Uses a private Chromium profile,
# a browser-managed filesystem, and simulated picker and permission prompts.
# No external server or user notebooks are accessed.
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1366,'height':900})
    page.set_default_timeout(3000)
    errors=[]
    page.on('pageerror',lambda err: (print('ERROR',err.stack),errors.append(str(err))))
    page.on('console',lambda m: print(m.text) if m.type=='error' else None)
    url=Path('index.html').resolve().as_uri()
    page.goto(url)
    page.wait_for_selector('#start .panel')
    print(page.evaluate('[isSecureContext,typeof showDirectoryPicker,typeof navigator.storage?.getDirectory]'))
    page.screenshot(path='previews/setup.png')
    page.get_by_role('button',name='Switch to dark mode').click()
    page.get_by_role('button',name='Switch to light mode').click()
    page.add_init_script("""window.showDirectoryPicker=async()=>{
        const dir=await navigator.storage.getDirectory();
        return dir.getDirectoryHandle('Field research',{create:true});
    };""")
    def click(action):page.locator('[data-act="'+action+'"]:visible').first.click()
    def fill(name,value):page.locator('[name="'+name+'"]:visible').fill(value)
    def submit():page.locator('[type=submit]:visible').click()
    def replace_note(text):
        page.focus('#rendered')
        page.keyboard.press('Control+a')
        page.keyboard.insert_text(text)
    def select_phrase(phrase):
        page.evaluate("""phrase=>{
          const root=document.querySelector('#rendered');
          root.focus();
          const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
          while(walk.nextNode()){
            const n=walk.currentNode,at=n.data.indexOf(phrase);
            if(at<0)continue;
            getSelection().setBaseAndExtent(n,at,n,at+phrase.length);
            return;
          }
          throw Error('No text '+phrase);
        }""",phrase)
        page.wait_for_selector('#formatBar')
    def style(key):
        page.locator('#formatBar [data-style="'+key+'"]').click()
    def saved():
        page.wait_for_function('!loading && !changed.size')
    def disk(name):
        return page.evaluate('async name=> (await (await root.getFileHandle(name)).getFile()).text()',name)
    def external(name,value):
        page.evaluate('''async ([name,body])=>{
         const w=await (await root.getFileHandle(name,{create:true})).createWritable();
         await w.write(body);await w.close()
        }''',[name,value])
    try:
        page.route('https://fieldnotes.test/**', lambda route:route.fulfill(path='index.html',content_type='text/html'))
        page.goto('https://fieldnotes.test/index.html')
        click('pick')
        page.wait_for_selector('.empty-note')
        assert page.evaluate('docs.length')==0
        click('guide')
        page.wait_for_selector('article .callout')
        assert page.locator('article input').count()==3
        assert page.locator('article table').count()==1
        assert page.locator('[data-act^="mode:"]').count()==0
        page.screenshot(path='previews/guide.png')
        source=disk('Markdown guide.md')
        select_phrase('Select a phrase')
        page.screenshot(path='previews/formatting.png')
        style('bold')
        saved()
        assert disk('Markdown guide.md')==source.replace('Select a phrase','**Select a phrase**')
        assert page.evaluate('getSelection().toString()')=='Select a phrase'
        style('bold')
        saved()
        assert disk('Markdown guide.md')==source
        select_phrase('Mirror Lake')
        style('mark')
        saved()
        assert disk('Markdown guide.md')==source.replace('Mirror Lake','==Mirror Lake==')
        page.keyboard.press('Control+z')
        saved()
        assert disk('Markdown guide.md')==source
        click('new')
        page.wait_for_selector('#composer .cover')
        assert page.locator('input[name=title]:visible').evaluate("e=>e===document.activeElement")
        page.screenshot(path='previews/create.png')
        fill('title','My first note')
        page.keyboard.press('Enter')
        page.wait_for_selector('#rendered')
        page.wait_for_function('document.activeElement===editor()')
        page.wait_for_selector('.document .cover')
        assert page.evaluate("Math.abs(editor().getBoundingClientRect().width-document.querySelector('.document').clientWidth)<2")
        page.screenshot(path='previews/fresh-note.png')
        page.keyboard.type('An inline **note**')
        saved()
        assert disk('My first note.md')=='# My first note\n\nAn inline **note**'
        assert page.locator('#rendered strong').inner_text()=='note'
        page.keyboard.press('Enter')
        page.keyboard.type('New line')
        saved()
        assert disk('My first note.md').endswith('**note**\n\nNew line')
        page.keyboard.press('Enter')
        page.keyboard.type('- [ ] Write a task')
        page.keyboard.press('Enter')
        page.keyboard.type('Another task')
        saved()
        assert disk('My first note.md').endswith('New line\n\n- [ ] Write a task\n- [ ] Another task')
        assert page.locator('#rendered li.task').count()==2
        select_phrase('New line')
        page.keyboard.press('Control+i')
        assert page.locator('#rendered em').inner_text()=='New line'
        page.keyboard.press('Backspace')
        assert page.evaluate("docs[current].md.includes('**note**\\n\\n\\n\\n- [ ]')")
        page.keyboard.press('Control+z')
        page.keyboard.press('Control+z')
        for key,tag in [('strike','s'),('code','code'),('heading','h2'),('quote','blockquote')]:
            select_phrase('New line')
            style(key)
            assert 'New line' in page.locator('#rendered '+tag).inner_text()
            page.keyboard.press('Control+z')
        select_phrase('New line')
        style('link')
        fill('url','https://example.com')
        submit()
        saved()
        assert '[New line](https://example.com)' in disk('My first note.md')
        select_phrase('New line')
        page.keyboard.press('Escape')
        page.wait_for_selector('#formatBar',state='hidden')
        page.set_viewport_size({'width':360,'height':812})
        select_phrase('Write a task')
        rect=page.locator('#formatBar').bounding_box()
        assert rect['x']>=0 and rect['x']+rect['width']<=360
        style('mark')
        saved()
        assert '- [ ] ==Write a task==' in disk('My first note.md')
        page.set_viewport_size({'width':1366,'height':900})
        page.wait_for_selector('#left')
        replace_note('# Title\n\nDrag this text')
        page.wait_for_selector('#rendered p:not(.tail) [data-offset]')
        page.locator('#rendered p:not(.tail) [data-offset]').scroll_into_view_if_needed()
        box=page.locator('#rendered p:not(.tail) [data-offset]').bounding_box()
        page.mouse.move(box['x']+1,box['y']+6)
        page.mouse.down()
        page.mouse.move(box['x']+box['width']-1,box['y']+6,steps=10)
        page.mouse.up()
        style('bold')
        saved()
        assert disk('My first note.md')=='# Title\n\n**Drag this text**'
        select_phrase('this')
        style('bold')
        saved()
        assert disk('My first note.md')=='# Title\n\n**Drag** this **text**'
        replace_note('# My first note\n\n- [ ] test **me**\n\n~~~txt\n- [ ] hidden\n~~~\n\n> [!TIP] Test\n> hello')
        saved()
        print('saved',disk('My first note.md'))
        click('tab:tasks')
        assert page.locator('.taskrow').count()==3
        page.locator('.taskrow').filter(has_text='test me').locator('input').click()
        saved()
        assert '- [x] test **me**' in disk('My first note.md')
        page.reload()
        page.wait_for_selector('article')
        print('reopened',page.locator('article h1').inner_text())
        assert page.evaluate('docs.length')==2
        click('tab:projects')
        click('newProject')
        fill('name','Winter')
        fill('date','2027-02')
        submit()
        page.wait_for_selector('dialog #projectState')
        saved()
        click('projectNote:0')
        fill('title','Project note')
        click('subfolder')
        fill('sub','Studies')
        submit()
        page.wait_for_selector('#rendered')
        saved()
        click('options')
        page.locator('dialog [data-act^="pin:"]').click()
        saved()
        print('metadata',disk('.fieldnotes.json'))
        click('tab:scratch')
        page.fill('#draft','A thought\n\n- [ ] Book tickets')
        click('capture')
        page.wait_for_selector('.scrap')
        saved()
        page.reload()
        page.wait_for_selector('article')
        assert page.locator('article h1').inner_text()=='Project note'
        assert page.locator('#right').get_by_text("Winter").is_visible()
        click('tab:scratch')
        assert page.locator('.scrap').count()==1
        page.locator('.scrap [data-act^="promote:"]').click()
        fill('title','Moved')
        submit()
        page.wait_for_selector('article')
        saved()
        click('tab:scratch')
        assert page.locator('.scrap').count()==0
        click('tab:notes')
        click('new')
        fill('title','Moved')
        page.locator('#composer [name=folder]').select_option('Notes')
        submit()
        page.wait_for_selector('#composer .warn')
        click('cancelNew')
        click('newIn:0')
        fill('title','Season log')
        fill('tags','Fieldwork, #testing, testing')
        click('cover')
        click('landscape:2')
        submit()
        saved()
        assert disk('Season log.md')=='---\ntags: ["Fieldwork","testing"]\n---\n# Season log\n\n'
        page.wait_for_function('document.activeElement===editor()')
        page.keyboard.insert_text('Watch for migrating birds near the north shore. #spring')
        saved()
        assert not page.locator('[data-act="tag:spring"]').count()
        click('tags')
        fill('tags','Forest, observations')
        page.keyboard.press('Enter')
        saved()
        assert disk('Season log.md')=='---\ntags: ["Forest","observations"]\n---\n# Season log\n\nWatch for migrating birds near the north shore. #spring'
        page.reload()
        page.wait_for_selector('article')
        click('search')
        page.fill('#query','Season log.md')
        page.locator('#results button').first.click()
        assert page.locator('article .meta .chip').count()==2
        assert page.locator('.banner canvas').get_attribute('aria-label')=='Pine forest'
        page.screenshot(path='previews/tagged.png')
        click('tags')
        fill('tags','')
        page.locator('.tagForm [type=submit]').click()
        saved()
        assert disk('Season log.md')=='# Season log\n\nWatch for migrating birds near the north shore. #spring'
        external('Existing.md','---\ntitle: Example\ntags:\n  - old\n  - second\npriority: 2\n---\n# Existing\n\n- [ ] A #body task')
        click('workspace')
        click('refresh')
        page.wait_for_function("docs.some(d=>d.title==='Existing')&&!loading")
        click('search')
        page.fill('#query','Existing.md')
        page.locator('#results button').first.click()
        assert page.locator('article .meta .chip').count()==2
        click('tags')
        fill('tags','fresh')
        page.keyboard.press('Enter')
        page.locator('article input[type=checkbox]').first.click()
        saved()
        assert disk('Existing.md')=='---\ntitle: Example\ntags: ["fresh"]\npriority: 2\n---\n# Existing\n\n- [x] A #body task'
        external('Another.md','\ufeff# Another\r\n\r\n- [ ]  Testing\r\n  - [ ] Nested\r\n')
        click('workspace')
        click('refresh')
        page.wait_for_function("docs.some(d=>d.title==='Another')&&!loading")
        click('search')
        page.fill('#query','Another.md')
        page.locator('#results button').first.click()
        page.locator('article input').first.click()
        saved()
        assert disk('Another.md')=='# Another\r\n\r\n- [x]  Testing\r\n  - [ ] Nested\r\n'
        assert page.evaluate("async ()=>[...new Uint8Array(await (await docs[current].handle.getFile()).arrayBuffer())].slice(0,3)")==[239,187,191]
        external('Another.md','# External change\r\n')
        replace_note('# Personal edit')
        page.wait_for_selector('#alerts button')
        assert disk('Another.md')=='# External change\r\n'
        click('recover')
        page.once('dialog',lambda dialog: dialog.accept())
        click('discard')
        saved()
        assert page.locator('article h1').inner_text()=='External change'
        replace_note('\n# Rapid changes')
        page.keyboard.press('Control+s')
        replace_note('\n# Latest edit\n\n[Linked note](Studies/Project%20note.md)\n\n<script>alert(1)</script>')
        saved()
        assert disk('Another.md').startswith('\r\n# Latest edit')
        assert page.locator('article h1').inner_text()=='Latest edit'
        assert page.locator('article script').count()==0
        page.locator('article a').first.click()
        assert page.locator('article h1').inner_text()=='Project note'
        assert 'Another' in page.locator('#right').inner_text()
        click('tab:projects')
        click('project:0')
        page.select_option('#projectState','On hold')
        saved()
        assert 'On hold' in disk('.fieldnotes.json')
        click('close')
        click('tab:tasks')
        click('addTask')
        fill('task','Write report')
        submit()
        page.wait_for_selector('.taskrow:has-text("Write report")')
        saved()
        # A note may belong to an existing project without being one itself.
        click('tab:notes')
        assert page.locator('[data-act="fileType:note"]').get_attribute('aria-pressed')=='true'
        original=page.evaluate("docs[current].md")
        click('fileType:project')
        saved()
        assert page.locator('[data-act="fileType:project"]').get_attribute('aria-pressed')=='true'
        assert page.evaluate("docs[current].md===docs[current].raw") and page.evaluate("docs[current].md")==original
        page.reload()
        page.wait_for_selector('#rendered')
        assert page.locator('[data-act="fileType:project"]').get_attribute('aria-pressed')=='true'
        assert page.locator('article h1').inner_text()=='Project note'
        click('tab:projects')
        assert page.locator('.project').count()==2
        card=page.locator('.project').filter(has_text='Studies/Project note.md')
        assert '0 of 1 tasks' in card.inner_text()
        assert page.locator('.project').filter(has_text='Projects/Winter.md').count()==1
        card.get_by_text('Open project').click()
        assert page.locator('article h1').inner_text()=='Project note'
        click('fileType:note')
        saved()
        assert page.locator('#right').get_by_text('Winter').is_visible()
        click('tab:projects')
        assert page.locator('.project').count()==1
        assert '0 of 1 tasks' in page.locator('.project').inner_text()
        click('tab:tasks')
        assert page.locator('#projectFilter option').count()==3
        page.reload()
        page.wait_for_selector('#rendered')
        assert page.locator('[data-act="fileType:note"]').get_attribute('aria-pressed')=='true'
        assert page.evaluate("docs[current].md")==original
        click('fileType:project')
        saved()
        assert page.evaluate('projects.length')==2
        click('fileType:note')
        saved()
        page.add_init_script("""const orig=FileSystemDirectoryHandle.prototype.queryPermission;
          let allowed=false;
          FileSystemDirectoryHandle.prototype.queryPermission=async function(...args){return allowed?orig.apply(this,args):'prompt'};
          FileSystemDirectoryHandle.prototype.requestPermission=async function(){allowed=true;return 'granted'}""")
        page.reload()
        page.wait_for_selector('[data-act="reconnect"]')
        click('reconnect')
        page.wait_for_selector('article')
        page.evaluate("()=>{window.showDirectoryPicker=async()=>{throw new DOMException('cancelled','AbortError')}}")
        click('workspace')
        click('pick')
        assert page.locator('article h1').inner_text()=='Project note'
        page.evaluate("()=>{window.showDirectoryPicker=async()=>(await navigator.storage.getDirectory()).getDirectoryHandle('Second',{create:true})}")
        click('workspace')
        click('pick')
        page.wait_for_selector('.empty-note')
        assert page.evaluate('docs.length===0 && !projects.length && root.name==="Second"')
        click('tab:tasks')
        click('addTask')
        fill('task','First task in empty workspace')
        submit()
        page.wait_for_selector('.taskrow')
        saved()
        assert 'First task' in disk('Task list.md')
        external('Plain.md','No heading here. #ordinary')
        click('workspace')
        click('refresh')
        page.wait_for_function("docs.some(d=>d.title==='Plain')&&!loading")
        click('search')
        page.fill('#query','Plain.md')
        page.locator('#results button').first.click()
        click('tags')
        fill('tags','Planning, work')
        page.keyboard.press('Control+s')
        saved()
        assert disk('Plain.md')=='---\ntags: ["Planning","work"]\n---\nNo heading here. #ordinary'
        click('tag:Planning')
        assert page.locator('#results button').count()==1
        click('close')
        click('cover')
        click('landscape:-1')
        saved()
        assert not page.locator('.document .cover').count()
        click('cover')
        click('landscape:1')
        saved()
        assert page.locator('.document .cover').count()==1
        # Slash commands use the current source selection, including the empty
        # line below the title. The transient search should never hit disk.
        saved()
        page.evaluate("""async()=>{
          const file=await root.getFileHandle('Little dot.gif',{create:true})
          const writer=await file.createWritable()
          await writer.write(Uint8Array.from(atob('R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw=='),c=>c.charCodeAt(0)))
          await writer.close()
        }""")
        click('workspace')
        click('refresh')
        page.wait_for_function("images.has('Little dot.gif') && !loading")
        click('new')
        fill('title','Field journal')
        submit()
        page.wait_for_function('editor() && document.activeElement===editor()')
        def slash(value,accept='Enter'):
            page.keyboard.type('/'+value)
            page.wait_for_selector('#slashQuery')
            if accept:page.keyboard.press(accept)
        def note_text():
            return page.evaluate("docs[current].md")
        initial=note_text()
        slash('',None)
        assert page.locator('#slashOptions button').count()==34
        page.screenshot(path='previews/commands.png')
        page.keyboard.press('ArrowDown')
        assert page.locator('#slashOptions [aria-selected=true]').get_attribute('id')=='cmd-h1'
        page.keyboard.press('Escape')
        assert disk('Field journal.md')==initial
        assert note_text()==initial
        slash('task')
        page.keyboard.type('Review notes')
        saved()
        assert disk('Field journal.md')==initial+'- [ ] Review notes'
        assert page.locator('article li.task input').count()==1
        page.keyboard.press('Enter')
        page.keyboard.press('Enter')
        slash('callout',None)
        page.locator('#cmd-warning').click()
        page.keyboard.type('Bring layers')
        assert page.locator('article .callout.warning p').inner_text()=='Bring layers'
        saved()
        assert '> [!WARNING]\n> Bring layers' in disk('Field journal.md')
        templates={
            'text':'p','bullet':'ul li','number':'ol li','task':'li.task','done':'li.task input:checked',
            'code':'pre code','table':'table td','quote':'blockquote','divider':'hr',
            'bold':'strong','italic':'em','bolditalic':'em strong','strike':'s','highlight':'mark','inlinecode':'code',
            **{f'h{i}':f'h{i}' for i in range(1,7)},
            **{k:'.callout.'+k for k in ('note','tip','warning','caution','important')}
        }
        for cmd,selector in templates.items():
            replace_note('Beginning\n\n')
            slash(cmd,'Tab')
            assert page.locator('#rendered '+selector).count()>0,(cmd,note_text())
            assert '/'+cmd not in note_text()
            page.keyboard.press('Control+z')
            assert note_text()=='Beginning\n\n',(cmd,note_text())
        replace_note('Before ')
        slash('bold')
        page.keyboard.type('strong')
        assert note_text()=='Before **strong**'
        replace_note('First ')
        slash('break')
        page.keyboard.type('Second')
        assert page.locator('article br').count()==1
        replace_note('Text ')
        slash('link')
        fill('url','https://example.com')
        fill('label','Example')
        submit()
        page.wait_for_selector('article a[href="https://example.com"]')
        assert note_text()=='Text [Example](https://example.com)'
        replace_note('See ')
        slash('notelink')
        page.select_option('dialog [name=path]',label='Plain.md')
        submit()
        page.wait_for_selector('article a[data-act^="note:"]')
        assert note_text()=='See [Plain](Plain.md)'
        replace_note('Photo\n\n')
        slash('image')
        fill('label','Pixel')
        submit()
        page.wait_for_function("document.querySelector('article img')?.naturalWidth===1")
        assert '![Pixel](Little%20dot.gif)' in note_text()
        replace_note('Try ')
        click('commands')
        page.fill('#slashQuery','highlight')
        page.keyboard.press('Enter')
        page.keyboard.type('this')
        assert note_text()=='Try ==this=='
        replace_note('Tags ')
        slash('tags')
        fill('tags','commands')
        page.keyboard.press('Enter')
        saved()
        assert disk('Field journal.md')=='---\ntags: ["commands"]\n---\nTags '
        replace_note('Path ')
        page.keyboard.type('//usr/bin')
        assert note_text()=='Path /usr/bin'
        replace_note('Link ')
        page.keyboard.type('https://example.com/dir')
        assert note_text()=='Link https://example.com/dir'
        replace_note('Test ')
        slash('code')
        page.keyboard.type('x / y')
        assert page.locator('#slashMenu').is_hidden()
        assert page.locator('pre code').inner_text()=='x / y'
        # Mermaid rendering and editing must work even without model weights or network access.
        replace_note('Review the changes.\n\n')
        slash('mermaid')
        page.wait_for_function("document.querySelector('#chartPreview img')?.naturalWidth>0",timeout=15000)
        page.fill('#chartText','not a diagram')
        page.wait_for_selector('#chartPreview.chartError')
        assert page.locator('#insertChart').is_disabled()
        page.fill('#chartText','flowchart LR\n  A[Review] --> B[Publish]')
        page.click('#insertChart')
        page.wait_for_function("document.querySelector('article .chartView img')?.naturalWidth>0")
        assert note_text()=='Review the changes.\n\n```mermaid\nflowchart LR\n  A[Review] --> B[Publish]\n```\n\n'
        assert page.locator('article pre').is_hidden()
        click('chartCode')
        assert page.locator('article pre').is_visible()
        page.evaluate("restore(docs[current].md.indexOf('Publish')+7)")
        page.keyboard.type(' now')
        assert 'Publish now' in note_text()
        page.wait_for_function("document.querySelector('article .chartView img')?.naturalWidth>0")
        assert page.locator('article pre').is_visible()
        click('chartCode')
        click('theme')
        page.wait_for_function("document.querySelector('article .chartView img')?.naturalWidth>0")
        click('theme')
        select_phrase('Review the changes.')
        style('diagram')
        assert page.input_value('#diagramPrompt')=='Review the changes.'
        page.wait_for_function("document.querySelector('#generateChart').textContent==='Download & generate'")
        page.click('#modelLabel')
        page.set_input_files('#modelFile',{'name':'invalid.gguf','mimeType':'application/octet-stream','buffer':b'bad'})
        page.wait_for_selector('#generationInfo.warn')
        click('close')
        assert note_text().startswith('Review the changes.')
        replace_note('Outline\n\n')
        slash('diagram')
        assert page.input_value('#diagramPrompt')=='Outline'
        page.set_viewport_size({'width':360,'height':780})
        assert page.evaluate("modal.scrollWidth<=modal.clientWidth")
        page.set_viewport_size({'width':1366,'height':900})
        click('close')
        # Choose a note by title or path and keep the saved Markdown portable.
        replace_note('See ')
        page.keyboard.type('[[')
        page.wait_for_selector('#slashQuery')
        assert page.locator('#slashQuery').get_attribute('aria-label')=='Search notes to link'
        assert note_text()=='See '
        saved()
        page.screenshot(path='previews/link-picker.png')
        page.keyboard.type('plain')
        page.keyboard.press('Enter')
        assert note_text()=='See [Plain](Plain.md)',note_text()
        page.keyboard.type(' after')
        assert note_text()=='See [Plain](Plain.md) after',note_text()
        assert page.locator('article a[data-act^="note:"]').inner_text()=='Plain'
        page.keyboard.type(' [[pla')
        page.keyboard.press('Escape')
        assert note_text()=='See [Plain](Plain.md) after '
        page.keyboard.type('[[task]]')
        assert note_text().endswith('[Task list](Task%20list.md)')
        page.keyboard.press('Control+z')
        assert note_text()=='See [Plain](Plain.md) after '
        click('tab:scratch')
        page.focus('#draft')
        page.keyboard.type('[[plain')
        page.keyboard.press('Tab')
        assert page.input_value('#draft')=='[Plain](../Plain.md)'
        page.fill('#draft','')
        click('tab:notes')
        replace_note('Examples\n\n')
        slash('code')
        page.select_option('.codeTools select','python')
        assert note_text().endswith('```python\n\n```'),note_text()
        page.keyboard.type('def hello():')
        page.keyboard.press('Enter')
        page.keyboard.press('Tab')
        page.keyboard.type('return "Hello"')
        page.keyboard.press('Enter')
        page.keyboard.type('# [[ and / stay literal')
        assert page.locator('#slashMenu').is_hidden()
        assert page.locator('.codePanel .kw').first.inner_text()=='def'
        assert note_text().endswith('  return "Hello"\n  # [[ and / stay literal\n```'),note_text()
        page.keyboard.press('Enter')
        page.keyboard.press('Shift+Tab')
        page.keyboard.insert_text('```')
        assert note_text().endswith('\n```\n````'),note_text()
        page.keyboard.press('Control+Enter')
        page.keyboard.type('Outside')
        assert note_text().endswith('````\n\nOutside'),note_text()
        assert page.locator('article p').filter(has_text='Outside').count()==1
        replace_note('A sample\n\nconvert this snippet')
        select_phrase('convert this snippet')
        click('commands')
        page.fill('#slashQuery','code')
        page.keyboard.press('Enter')
        assert note_text()=='A sample\n\n```\nconvert this snippet\n```',note_text()
        page.keyboard.press('Control+z')
        assert note_text()=='A sample\n\nconvert this snippet'
        replace_note('# Code examples\n\n')
        page.keyboard.type('```js')
        page.keyboard.press('Enter')
        page.keyboard.insert_text('const route = "/notes";\n// Keep citations local\nreturn [route, 42];')
        assert note_text().endswith('return [route, 42];\n```'),note_text()
        assert page.locator('.language').input_value()=='js'
        page.evaluate("() => Object.defineProperty(navigator,'clipboard',{value:{writeText:async value=>window.copied=value}})")
        click('copyCode')
        assert page.evaluate('window.copied')=='const route = "/notes";\n// Keep citations local\nreturn [route, 42];'
        click('exitCode')
        page.keyboard.type('See [[plain')
        page.keyboard.press('Enter')
        saved()
        assert disk('Field journal.md').endswith('```\n\nSee [Plain](Plain.md)')
        page.evaluate("document.querySelector('#notice').hidden=true")
        page.screenshot(path='previews/code-block.png')
        replace_note('# Research journal\n\n'+('A journal entry.\n\n'*45)+'Unique findings in the field.\n\nMore unique sightings.\n\n```js\nconst field = 42;\n```\n')
        saved()
        click('search')
        page.fill('#query','field')
        assert page.locator('#results .lineHit').count()==2
        page.screenshot(path='previews/file-search.png')
        page.fill('#query','journal entry')
        assert page.locator('#results .lineHit').count()==4
        page.locator('#results [data-more]').click()
        assert page.locator('#results .lineHit').count()==44
        page.fill('#query','field')
        assert page.locator('#results .lineHit small').all_text_contents()==['96','101']
        page.fill('#query','[.*+')
        assert page.locator('#results .lineHit').count()==0
        page.fill('#query','UNIQUE')
        assert page.locator('#results .lineHit mark').count()==2
        page.locator('#results .lineHit').first.click()
        assert page.evaluate('scrollY>200')
        assert page.evaluate("Array.from(CSS.highlights.get('found'))[0].toString()")=='Unique'
        click('search')
        page.fill('#query','const field')
        page.keyboard.press('Enter')
        assert page.evaluate("Array.from(CSS.highlights.get('found'))[0].toString()")=='const field'
        replace_note('Test ')
        saved()
        click('tab:scratch')
        page.focus('#draft')
        slash('table')
        page.keyboard.type('Label')
        assert page.locator('#draft').input_value().startswith('| Label |')
        page.fill('#draft','')
        page.set_viewport_size({'width':360,'height':780})
        slash('tip',None)
        rect=page.locator('#slashMenu').bounding_box()
        assert 0<=rect['x'] and rect['x']+rect['width']<=360 and 0<=rect['y'] and rect['y']+rect['height']<=780
        page.keyboard.press('Enter')
        page.keyboard.type('Remember')
        assert page.locator('#draft').input_value()=='> [!TIP]\n> Remember'
        page.fill('#draft','')
        for width in (360,768,1024,1440):
            page.set_viewport_size({'width':width,'height':900})
            page.wait_for_function("document.querySelector('#layout').classList.contains('noLeft')===(innerWidth<=860)")
            click('new')
            page.wait_for_selector('#composer input[name=title]')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,'new note')
            click('cancelNew')
            for tab in ('notes','projects','scratch','tasks'):
                click('tab:'+tab)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(tab,width)
        click('tab:notes')
        click('theme')
        assert page.get_by_role('button',name='Switch to light mode').is_visible()
        assert page.evaluate("getComputedStyle(document.body).backgroundColor")=='rgb(16, 24, 40)'
        page.fill('#fileFilter','#planning')
        assert page.locator('#fileList .fileLine').count()==1
        page.keyboard.press('Enter')
        assert page.evaluate("docs[current].title==='Plain'")
        page.focus('#fileFilter')
        page.keyboard.press('Escape')
        for parent,name in [('', 'Research'),('Research','Birds')]:
            click('mkdir')
            fill('name',name)
            page.select_option('#modal [name=folder]',parent)
            submit()
            saved()
        assert page.locator('.children .folder[title="Research/Birds"]').is_visible()
        click('sort')
        assert page.locator('[data-act=sort]').get_attribute('aria-pressed')=='true'
        click('sort')
        click('fileType:project')
        saved()
        external('Index.md','[Plain](Plain.md#details)\n\n[Other](Task%20list.md)\n\n`[Plain](Plain.md)`\n\n```\n[Plain](Plain.md)\n```')
        click('workspace')
        click('refresh')
        page.wait_for_function("paths.has('Index.md')&&!loading")
        replace_note('# Field notes\n\n> [!TIP] Habitat\n> Check the tree line at sunrise.\n\n- [ ] Bring binoculars\n\n[Checklist](Task%20list.md) ![Dot](Little%20dot.gif)')
        saved()
        original=disk('Plain.md')
        def menu(path):
            page.locator('#left button[title="Manage '+path+'"]').first.click()
        def option(action):
            page.locator('#modal [data-act^="'+action+':"]').click()
        menu('Plain.md')
        option('pin')
        saved()
        menu('Plain.md')
        option('rename')
        fill('title','Index')
        submit()
        page.wait_for_selector('dialog .warn')
        assert disk('Plain.md')==original
        fill('title','Bird log')
        submit()
        saved()
        assert disk('Bird log.md')==original
        assert disk('Index.md').startswith('[Plain](Bird%20log.md#details)')
        assert disk('Index.md').count('](Plain.md)')==2
        page.locator('#left .item[title="Bird log.md"]').first.drag_to(page.locator('.folder[title="Research/Birds"]'))
        page.wait_for_selector('#modal select[name=folder]')
        assert page.locator('#modal select[name=folder]').input_value()=='Research/Birds'
        submit()
        saved()
        assert page.evaluate("pathOf(docs[current])==='Research/Birds/Bird log.md' && ownProject(docs[current])===0")
        assert page.evaluate("existing(root,'Bird log.md').then(f=>!f)")
        assert disk('Index.md').startswith('[Plain](Research/Birds/Bird%20log.md#details)')
        assert '../../Task%20list.md' in note_text() and '../../Little%20dot.gif' in note_text()
        assert page.locator('#right [title="Index.md"]').is_visible()
        page.reload()
        page.wait_for_selector('[data-act=reconnect]')
        assert page.locator('html').get_attribute('data-theme')=='dark'
        click('reconnect')
        page.wait_for_selector('article .callout.tip')
        assert page.evaluate("docs[current].pinned && docs[current].cover===1 && docs[current].tags.includes('Planning') && ownProject(docs[current])===0")
        assert page.locator('.children .children .item.selected').is_visible()
        page.screenshot(path='previews/dark.png')
        page.locator('#left [title="Research/Birds/Bird log.md"]').first.click(button='right')
        option('duplicate')
        submit()
        saved()
        assert page.evaluate("docs[current].title==='Bird log copy' && ownProject(docs[current])===-1")
        assert page.evaluate("docs[current].raw===docs[paths.get('Research/Birds/Bird log.md')].raw")
        replace_note('Cross-reference ')
        page.keyboard.insert_text('[[')
        page.fill('#slashQuery','index')
        page.locator('#slashOptions button').first.click()
        assert note_text()=='Cross-reference [Index](../../Index.md)',note_text()
        click('search')
        page.fill('#query','Index')
        assert page.locator('#results section').count()>=2
        click('close')
        click('commands')
        page.wait_for_selector('#slashMenu')
        page.keyboard.press('Escape')
        # A sidebar operation on another file must keep an unfinished composer intact.
        click('new')
        fill('title','Unfinished')
        page.fill('#fileFilter','Index.md')
        menu('Index.md')
        option('move')
        page.select_option('#modal [name=folder]','Research')
        page.locator('#modal input[name=links]').uncheck()
        unchanged=disk('Index.md')
        page.locator('#modal [type=submit]').click()
        saved()
        assert page.locator('#composer [name=title]').input_value()=='Unfinished'
        assert page.evaluate("docs[paths.get('Research/Index.md')].raw")==unchanged
        click('cancelNew')
        for width in (320,360,441,861,1081,1440):
            page.set_viewport_size({'width':width,'height':850})
            page.wait_for_function("document.querySelector('#layout').classList.contains('noLeft')===(innerWidth<=860)")
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),('dark mode',width)
        click('theme')
        assert page.locator('html').get_attribute('data-theme')=='light'
        # File picker, Web images and native file drops all produce portable Markdown.
        import base64
        pixel=base64.b64decode('R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==')
        picture={'name':'Sky (blue).gif','mimeType':'image/gif','buffer':pixel}
        report={'name':'Field report.pdf','mimeType':'application/pdf','buffer':b'%PDF-test\x00\xff'}
        replace_note('# Observations\n\nField research')
        saved()
        page.evaluate("document.querySelector('#notice').hidden=true")
        click('attach')
        page.wait_for_selector('#pickFiles')
        page.screenshot(path='previews/attach.png')
        with page.expect_file_chooser() as chooser:
            page.click('#pickFiles')
        chooser.value.set_files([picture,report])
        assert page.locator('#mediaSummary .picked').count()==2
        submit()
        page.wait_for_selector('article .attachment')
        page.wait_for_function("document.querySelector('article img')?.naturalWidth===1")
        saved()
        assert note_text().startswith('# Observations\n\nField research\n\n')
        assert '![Sky (blue)](../../Attachments/Sky%20%28blue%29.gif)' in note_text(),note_text()
        assert '[Field report.pdf](../../Attachments/Field%20report.pdf)' in note_text()
        assert page.evaluate("async()=>Array.from(new Uint8Array(await (await attachments.get('Attachments/Field report.pdf').handle.getFile()).arrayBuffer()))")==list(report['buffer'])
        with page.expect_download() as download:
            page.locator('article .attachment').click()
        assert download.value.suggested_filename=='Field report.pdf'
        assert download.value.path().read_bytes()==report['buffer']
        def drop_file(selector,name,content,action='drop'):
            page.locator(selector).evaluate("""(el,[name,content,action])=>{
                const dt=new DataTransfer();
                dt.items.add(new File([Uint8Array.from(atob(content),c=>c.charCodeAt(0))],name));
                if(action==='paste')el.dispatchEvent(new ClipboardEvent('paste',{bubbles:true,cancelable:true,clipboardData:dt}));
                else for(const type of ['dragover','drop'])el.dispatchEvent(new DragEvent(type,{bubbles:true,cancelable:true,dataTransfer:dt}));
            }""",[name,base64.b64encode(content).decode(),action])
        drop_file('#rendered',report['name'],b'new file')
        page.wait_for_function("docs[current].md.includes('Field%20report%202.pdf')")
        assert page.locator('article .attachment').count()==2
        drop_file('#rendered','Clipped.gif',pixel,'paste')
        page.wait_for_function("docs[current].md.includes('Clipped.gif')")
        assert page.locator('article .noteImage').count()==2
        page.locator('article .mediaRow').last.hover()
        page.locator('article .mediaRow').last.locator('button').click()
        assert 'Clipped.gif' not in note_text()
        assert page.evaluate("attachments.has('Attachments/Clipped.gif')")
        page.keyboard.press('Control+z')
        assert 'Clipped.gif' in note_text()
        saved()
        page.route('https://cdn.test/**',lambda route:route.fulfill(body=pixel,content_type='image/gif'))
        click('attach')
        page.click('[data-source=url]')
        fill('url','javascript:alert(1)')
        submit()
        page.wait_for_selector('#modal .warn')
        fill('url','https://cdn.test/sky (2).gif?v=1&size=full')
        fill('label','Evening sky')
        page.click('#previewURL')
        page.wait_for_function("document.querySelector('.mediaPreview')?.naturalWidth===1")
        submit()
        page.wait_for_function("""document.querySelector('article img[alt="Evening sky"]')?.naturalWidth===1""")
        assert '![Evening sky](https://cdn.test/sky%20%282%29.gif?v=1&size=full)' in note_text()
        saved()
        click('cover')
        click('attachCover')
        page.click('[data-source=url]')
        fill('url','https://cdn.test/banner.gif')
        submit()
        page.wait_for_selector('.banner img[src="https://cdn.test/banner.gif"]')
        saved()
        click('options')
        option('move')
        page.select_option('#modal [name=folder]','')
        submit()
        saved()
        assert '](Attachments/Field%20report.pdf)' in note_text(),note_text()
        assert '](Attachments/Sky%20%28blue%29.gif)' in note_text()
        assert '](https://cdn.test/sky%20%282%29.gif?v=1&size=full)' in note_text()
        click('workspace')
        click('refresh')
        saved()
        page.wait_for_selector('article .attachment')
        assert page.locator('article .attachment').count()==2
        assert page.locator('article img.noteImage').count()==3
        page.locator('#rendered').evaluate("""el=>{
            const dt=new DataTransfer();dt.setData('text/uri-list','https://cdn.test/drop.gif');
            el.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt}));
        }""")
        assert page.input_value('#imageURL')=='https://cdn.test/drop.gif'
        click('close')
        click('theme')
        page.set_viewport_size({'width':360,'height':780})
        click('attach')
        drop_file('#pickFiles','From dialog.gif',pixel)
        page.wait_for_selector('#mediaSummary .picked')
        assert page.evaluate("modal.scrollWidth<=modal.clientWidth && document.documentElement.scrollWidth<=innerWidth")
        click('close')
        assert page.evaluate("!attachments.has('Attachments/From dialog.gif')")
        page.set_viewport_size({'width':1366,'height':900})
        click('theme')
        click('tab:scratch')
        drop_file('#draft','Example.txt',b'scratch')
        page.wait_for_function("draft.includes('../Attachments/Example.txt')")
        click('capture')
        page.wait_for_selector('.scrap a.attachment')
        saved()
        assert not errors,errors
        print('PASS')
    finally:
        if sys.exc_info()[0]:
            print(ascii(page.locator('body').inner_text()[-1000:]))
            print(ascii(page.evaluate("docs[current]?.md?.slice(-350)")))
        browser.close()
