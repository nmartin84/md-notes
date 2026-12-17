"""Exercise Today and Trash in Chromium's private origin filesystem."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page(viewport={'width':1366,'height':940})
    p.set_default_timeout(4000)
    errors=[]
    p.on('pageerror',lambda e:(print(e.stack),errors.append(e)))
    p.add_init_script("""window.showDirectoryPicker=async()=>{
      const dir=await (await navigator.storage.getDirectory()).getDirectoryHandle('Operations',{create:true});
      async function seed(dir,name,text){
        const handle=await dir.getFileHandle(name,{create:true});
        if((await handle.getFile()).size)return;
        const w=await handle.createWritable();await w.write(text);await w.close();
      }
      await seed(dir,'Release.md','---\\r\\ntags: [launch]\\r\\n---\\r\\n# Release\\r\\n\\r\\n- [ ] Approve the schema change\\r\\n');
      await seed(dir,'Handoff.md','# Handoff\\n\\n[Release](Release.md)\\n\\n- [ ] Publish the runbook');
      await seed(await dir.getDirectoryHandle('Attachments',{create:true}),'logs.bin',new Uint8Array([0,255,3]));
      return dir;
    }""")
    def click(action):p.locator('[data-act="'+action+'"]:visible').first.click()
    def idle():p.wait_for_function("!loading&&!changed.size")
    def submit():
        p.locator('#modal [type=submit]').click()
        p.wait_for_function('!loading')
        assert not p.evaluate('modal.open'),p.inner_text('#modal')
        idle()
    def disk(name):
        return p.evaluate("""async path=>{let dir=root;const names=path.split('/');
          try{while(names.length>1)dir=await dir.getDirectoryHandle(names.shift());
          return await (await (await dir.getFileHandle(names[0])).getFile()).text()}catch(e){if(e.name==='NotFoundError')return null;throw e}}""",name)
    def goto(name):
        p.fill('#fileFilter',name)
        p.press('#fileFilter','Enter')
        p.fill('#fileFilter','')
    def quick(text,flag):
        p.locator('#dayCapture .planTypes label').filter(has_text=flag).first.click()
        p.fill('#dayCapture [name=task]',text)
        p.press('#dayCapture [name=task]','Enter')
        idle()
        assert not p.input_value('#dayCapture [name=task]'),p.inner_text('#dayCapture .warn')
    def row(s):
        return p.locator('.workRow').filter(has=p.locator('.check',has_text=s)).first
    def edit(s):row(s).get_by_role('button',name='Edit task details').click()
    def link(s):
        p.fill('#taskLookup',s)
        p.locator('#taskMatches button').first.click()
    def remove():
        click('options')
        p.locator('[data-act^="delete:"]').click()
        submit()
    def restore():
        click('trash')
        p.locator('[data-act^="restoreFile:"]').first.click()
        submit()
    p.route("https://fieldnotes.test/**",lambda route:route.fulfill(path='index.html',content_type='text/html'))
    p.goto("https://fieldnotes.test/index.html")
    click('pick')
    p.wait_for_selector('#rendered')
    goto('Release.md')
    click('fileType:project')
    idle()
    click('tab:today')
    p.fill('#dayCapture [name=task]','Draft')
    p.click('#planMore')
    p.click('#schedule [data-when="1"]')
    p.fill('#dayCapture [name=time]','10:30')
    click('tab:notes')
    click('tab:today')
    assert p.input_value('#dayCapture [name=task]')=='Draft'
    assert p.input_value('#dayCapture [name=due]')==p.evaluate('dayKey(1)')
    assert p.input_value('#dayCapture [name=time]')=='10:30'
    p.click('#schedule [data-when=""]')
    quick('Freeze warehouse writes during the 14:00 cutover','Remember')
    quick('Check the overnight ingestion run','Task')
    edit('overnight')
    p.fill('#modal [name=owner]','Data Engineering')
    p.fill('#modal [name=due]',p.evaluate('dayKey(-1)'))
    p.fill('#modal [name=time]','16:00')
    submit()
    click('quickTask')
    p.fill('#modal [name=task]','Deploy the new orders pipeline')
    p.fill('#modal [name=owner]','Platform team')
    p.click('#modal [data-when="0"]')
    p.fill('#modal [name=time]','23:59')
    link('schema change')
    p.select_option('#relationType','related')
    link('runbook')
    submit()
    assert 'Waiting on' in row('orders pipeline').inner_text()
    assert 'Related' in row('orders pipeline').inner_text()
    assert 'Overdue' in row('overnight').inner_text()
    day=p.evaluate('dayFile()')
    assert 'after=' in disk(day) and 'for=Platform%20team' in disk(day)
    assert 'tags: [launch]\r\n' in disk('Release.md')
    assert p.locator('#tabs [data-urgent]').count()==1
    p.wait_for_selector('#notice',state='hidden')
    p.screenshot(path='previews/today.png')
    p.fill('#daySearch','platform')
    assert p.locator('.workRow').count()==1
    p.fill('#daySearch','')
    click('search')
    p.fill('#query','orders pipeline')
    p.wait_for_selector('.lineHit')
    assert 'fn:' not in p.inner_text('#results')
    click('close')
    for width in [320,360,450,768,865,1024,1090,1201,1366]:
        p.set_viewport_size({'width':width,'height':920})
        p.wait_for_timeout(75)
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,p.evaluate("[...document.querySelectorAll('body *')].filter(el=>el.getBoundingClientRect().right>innerWidth).slice(0,8).map(e=>e.tagName+'.'+e.className)"))
        if width==360:
            click('theme')
            edit('orders pipeline')
            assert p.evaluate('modal.scrollWidth<=modal.clientWidth')
            click('close')
            click('theme')
    p.reload()
    p.wait_for_selector('#rendered')
    click('tab:today')
    assert 'Platform team' in row('orders pipeline').inner_text()
    click('dayFilter:blocked')
    assert p.locator('.dayQueue .workRow').count()==1
    click('dayFilter:all')
    edit('Approve the schema')
    link('orders pipeline')
    p.click('#modal [type=submit]')
    p.wait_for_function("!loading")
    assert 'wait on each other' in p.inner_text('#modal .warn')
    click('close')
    row('Approve the schema').locator('input').click()
    idle()
    assert 'Ready after' in row('orders pipeline').inner_text()
    assert 'Blocked 0' in p.inner_text('.dayTabs').replace('\n',' ')
    goto('Release.md')
    assert 'fn:' not in p.inner_text('article')
    assert 'Approve the schema' in p.inner_text('article')
    p.locator('article .task span[data-offset]').first.click()
    p.keyboard.press('End')
    p.keyboard.type(' first')
    idle()
    assert 'schema change first' in disk('Release.md')
    p.keyboard.press('Alt+j')
    p.fill('#modal [name=task]','Review access logs')
    submit()
    assert 'Review access logs' in disk(day)
    assert p.locator('#tabs [data-urgent]').count()==1
    before=disk('Release.md')
    click('options')
    p.locator('[data-act^="delete:"]').click()
    assert 'broken link' in p.inner_text('#modal')
    click('close')
    assert disk('Release.md')==before
    remove()
    assert disk('Release.md') is None
    assert not p.evaluate('projects.some(listed)')
    p.reload()
    p.wait_for_selector('#rendered')
    click('tab:today')
    assert 'Unavailable' in row('orders pipeline').inner_text()
    assert p.evaluate("!docs.some(d=>d.folder.startsWith('.fieldnotes-trash'))")
    click('trash')
    p.screenshot(path='previews/trash.png')
    click('close')
    restore()
    assert disk('Release.md')==before and p.evaluate('projects.some(listed)')
    assert 'Ready after' in row('orders pipeline').inner_text()
    click('workspace')
    click('uploads')
    click('deleteUpload')
    submit()
    assert disk('Attachments/logs.bin') is None
    restore()
    assert p.evaluate("async()=>Array.from(new Uint8Array(await (await attachments.get('Attachments/logs.bin').handle.getFile()).arrayBuffer()))")==[0,255,3]
    goto('Handoff.md')
    remove()
    p.evaluate("""async()=>{const w=await (await root.getFileHandle('Handoff.md',{create:true})).createWritable();await w.write('Replacement');await w.close()}""")
    click('trash')
    click('restoreFile:0')
    p.click('#modal [type=submit]')
    p.wait_for_function('!loading')
    assert p.is_visible('#modal .warn') and disk('Handoff.md')=='Replacement'
    click('close')
    click('trash')
    click('purge:0')
    submit()
    assert p.evaluate('!bin.length') and disk('Handoff.md')=='Replacement'
    goto('Release.md')
    p.evaluate("""async()=>{const w=await docs[current].handle.createWritable();await w.write('External edit');await w.close()}""")
    click('options')
    p.locator('[data-act^="delete:"]').click()
    p.click('#modal [type=submit]')
    p.wait_for_function('!loading')
    assert 'changed on disk' in p.inner_text('#modal .warn') and disk('Release.md')=='External edit'
    assert not errors
    browser.close()
print('Today and Trash tests passed')
