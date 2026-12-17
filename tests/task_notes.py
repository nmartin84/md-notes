"""Task detail round trips using isolated Chromium storage, never the user's files."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page(viewport={'width':1440,'height':1000})
    p.set_default_timeout(4500)
    errors=[]
    p.on('pageerror',lambda e:(print(e.stack),errors.append(e)))
    p.add_init_script(r"""window.showDirectoryPicker=async()=>{
      const dir=await (await navigator.storage.getDirectory()).getDirectoryHandle('Workspace',{create:true});
      const file=await dir.getFileHandle('Release.md',{create:true});
      const w=await file.createWritable();
      await w.write('---\r\ntags: [release]\r\n---\r\n# Release\r\n\r\n- [ ] Review access logs\r\n- [ ] Review access logs\r\n');
      await w.close();return dir;
    }""")
    p.route('https://fieldnotes.test/**',lambda route:route.fulfill(path='index.html',content_type='text/html'))
    p.goto('https://fieldnotes.test/')
    def click(action):p.locator('[data-act="'+action+'"]:visible').first.click()
    def idle():
        p.wait_for_function("!loading && (!changed.size||[...changed].some(d=>d.error))")
        assert not p.inner_text('#alerts'),p.inner_text('#alerts')
    def save():
        p.keyboard.press('Control+s')
        idle()
    def submit():
        p.click('#modal [type=submit]')
        idle()
        assert not p.evaluate('modal.open'),p.inner_text('#modal')
    def source():
        return p.evaluate("async()=> (await docs[current].handle.getFile()).text()")
    def disk():
        return p.evaluate("async()=> (await editorDoc().handle.getFile()).text()")
    def choose(text):
        p.locator('.pickTask button').filter(has_text=text).first.click()
    def row(text):
        return p.locator('.workRow .taskName').filter(has_text=text).first
    def write(text):
        p.focus('#rendered')
        p.keyboard.press('Control+a')
        p.keyboard.insert_text(text)
    def detail():
        p.wait_for_selector('.sheet #rendered')
        return p.inner_text('#taskHeading h1')

    click('pick')
    p.wait_for_selector('#rendered')
    before=source()
    click('fileType:project')
    idle()
    click('tab:today')
    click('dayFilter:all')
    p.click('#task-0-0 .taskName')
    assert detail()=='Review access logs'
    assert source()==before and p.evaluate('docs.length')==1
    assert p.locator('#rendered .tail.blank').count()==1
    assert 'Release' in p.inner_text('#right .detailsList')
    p.focus('#rendered')
    p.keyboard.type('/tip')
    p.press('#slashQuery','Enter')
    p.wait_for_selector('article .callout.tip')
    save()
    first=p.evaluate('editorDoc().taskId')
    assert source()==before.replace('- [ ] ','- [ ] <!--fn:'+first+'--> ',1)
    assert disk().startswith('---\nfieldnotes_task: "'+first+'"\n---\n')
    write('See ')
    p.keyboard.type('[[release')
    p.keyboard.press('Enter')
    save()
    assert 'See [Release](../Release.md)' in disk()
    click('attach')
    p.set_input_files('#attachFiles',{'name':'plan.txt','mimeType':'text/plain','buffer':b'Runbook'})
    submit()
    p.wait_for_selector('#rendered .attachment')
    save()
    assert '../Attachments/plan.txt' in disk()
    assert 'plan.txt' not in source()
    write('**First** task')
    p.locator('.pickTask button').filter(has_text='Review access').last.click()
    assert p.evaluate('editorDoc().md')==''
    write('Second task')
    save()
    assert first!=p.evaluate('editorDoc().taskId') and 'Second task' in disk()
    assert p.evaluate("docs.filter(d=>d.taskId).length")==2
    choose('Review access')
    assert p.inner_text('article strong')=='First'
    p.locator('#right [data-act^="plan:"]').click()
    p.fill('#modal [name=task]','Approve the schema change')
    submit()
    assert detail()=='Approve the schema change'
    click('taskBack')
    click('quickTask')
    p.fill('#modal [name=task]','Deploy the new orders pipeline')
    p.fill('#modal [name=owner]','Platform team')
    p.click('#modal [data-when="0"]')
    p.fill('#modal [name=time]','23:59')
    p.check('#modal [name=high]')
    p.fill('#taskLookup','Approve the schema')
    p.locator('#taskMatches button').first.click()
    submit()
    row('Deploy the new').click()
    assert detail()=='Deploy the new orders pipeline'
    assert 'Blocked' in p.inner_text('#taskHeading') and 'High' in p.inner_text('#right')
    body=('Switch the orders feed to `orders_v2` during the ==16:00 cutover==. Keep the old pipeline available for rollback.\n\n'
          '> [!WARNING] Hold for schema approval\n> Wait for Data Engineering to approve the new `order_id` field.\n\n'
          '## Cutover checklist\n\n- [x] Backfill staging\n- [ ] Compare row counts\n- [ ] Monitor lag\n\n'
          '## Validate the new feed\n\n```sql\nSELECT order_id, COUNT(*) AS copies\nFROM analytics.orders_v2\nGROUP BY order_id\nHAVING COUNT(*) > 1;\n```\n\n'
          '| Feed | Count |\n| --- | --- |\n| Orders | 42 |\n\n[Release](../Release.md)')
    write(body)
    save()
    uid=p.evaluate('editorDoc().taskId')
    assert uid in source() and 'Backfill' not in source()
    assert disk().endswith(body)
    for selector in ['mark','.callout.warning','table','.codePanel','a[data-act^="note:"]']:
        assert p.locator('#rendered '+selector).count()==1,selector
    assert p.inner_text('#taskProgress')=='1 of 3'
    assert p.locator('.pickTask button',has_text='Monitor lag').count()==1
    # Move checklist line offsets. The sidebar must target the new line.
    write('Plan\n\n'+body)
    p.locator('.pickTask',has_text='Monitor lag').locator('input').click()
    save()
    assert '- [x] Monitor lag' in disk()
    write(body)
    p.locator('#rendered li.task input').nth(1).click()
    save()
    assert p.inner_text('#taskProgress')=='2 of 3'
    assert '- [x] Compare row counts' in disk()
    assert 'priority=high' in source()
    p.locator('#right .detailLink').first.click()
    assert detail()=='Approve the schema change'
    p.click('.taskTitle input')
    idle()
    p.locator('#right .detailLink').first.click()
    assert detail()=='Deploy the new orders pipeline'
    assert 'Blocked' not in p.inner_text('#taskHeading')
    assert 'Ready after' in p.inner_text('#right')
    p.click('.taskTitle input')
    save()
    assert 'Completed' in p.inner_text('#taskHeading')
    assert '- [x] <!--fn:'+uid in source()
    p.reload()
    p.wait_for_selector('#rendered')
    click('tab:today')
    click('dayFilter:done')
    row('Deploy the new').click()
    assert detail()=='Deploy the new orders pipeline'
    assert p.evaluate('editorDoc().taskId')==uid
    assert '2 of 3' in p.inner_text('#taskProgress')
    assert p.locator('#rendered .callout').count()==1
    for width in [1100,1024,770,390,320]:
        p.set_viewport_size({'width':width,'height':870})
        p.wait_for_timeout(80)
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        if width==390:
            click('theme')
            click('taskInfo')
            assert 'Platform team' in p.inner_text('.smallInfo')
            click('taskInfo')
    p.set_viewport_size({'width':1440,'height':1000})
    p.wait_for_timeout(100)
    p.click('#right .sourceFile')
    assert p.locator('#rendered li.task.flash').count()==1
    click('options')
    p.locator('#modal [data-act^="move:"]').click()
    p.fill('#modal [name=sub]','Shipped')
    submit()
    assert p.evaluate("docs[current].folder")=='Shipped'
    click('tab:tasks')
    click('taskFilter:Done')
    row('Deploy the new').click()
    assert 'Tasks' in p.inner_text('#taskNav')
    assert p.evaluate("editorDoc().taskId")==uid and disk().endswith(body.replace('[ ] Compare','[x] Compare'))
    assert 'Shipped/' in p.inner_text('#right .sourceFile')
    click('taskBack')
    assert row('Deploy the new').is_visible()
    assert not errors,errors
    browser.close()
    print('Task notes passed')
