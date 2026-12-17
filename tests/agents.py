"""Exercise the single-file launcher and chat with a temporary notebook and fake CLIs."""
import json
from pathlib import Path
import re
import sys
import tempfile
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from playwright.sync_api import sync_playwright

PAGE = Path("index.html").resolve()
app = {"__name__": "fieldnotes", "__file__": str(PAGE)}
exec(compile(PAGE.read_text("utf-8").split("\n", 1)[1], str(PAGE), "exec"), app)

# Retain the real command builder, pipe handling, response parser and server.
FAKE = r'''
import json, sys, time
from pathlib import Path
args=sys.argv[1:]
if args[0]=="debug":
    print(json.dumps({"models":[{"visibility":"list","slug":"test-model","display_name":"Test model",
        "supported_reasoning_levels":[{"effort":"low"},{"effort":"high"}]}]}))
    sys.exit()
if args[0]=="models":
    variants=[{"model_uid":"swe-2-low"},{"model_uid":"swe-2-high"}]
    variants.extend({"model_uid":"example-"+str(i)} for i in range(25))
    print(json.dumps({"families":[{"family_label":"SWE","variants":variants}]}))
    sys.exit()
if "--prompt-file" in args:
    prompt=Path(args[args.index("--prompt-file")+1]).read_text("utf-8")
    assert "exec" in json.loads(Path(args[args.index("--config")+1]).read_text())["permissions"]["deny"]
else:
    prompt=sys.stdin.buffer.read().decode()
context=json.loads(prompt.split("\n")[-1])
Path("received.json").write_text(json.dumps([args,context]),"utf-8")
request=context["request"]
if request=="Wait":
    time.sleep(15)
reply="The team reviews each change before release."
edits=[]
if "diagram" in request.lower() or "Mermaid" in request:
    reply="I added a flowchart below the release steps."
    edits=[{"find":"","replace":"\n\n```mermaid\nflowchart LR\n    A[Review] --> B[Test] --> C[Release]\n```"}]
if request=="Add task":
    reply="Here is the new task."
    edits=[{"find":"","replace":"\n\n- [ ] Check release"}]
if request=="Change tag":
    edits=[{"find":"planning","replace":"launch"}]
print(json.dumps({"reply":reply,"edits":edits}))
'''

def run(folder):
    app["WORK"] = folder
    script = folder/"fake.py"
    script.write_text(FAKE, "utf-8")
    # Only Python executes. Intercept both catalog queries and chat.
    app["executable"] = lambda agent: sys.executable if agent in app["AGENTS"] else None
    import subprocess
    from types import SimpleNamespace
    def fake_run(args, **options):
        return subprocess.run([sys.executable, str(script), *args[1:]], **options)
    def fake_open(args, **options):
        return subprocess.Popen([sys.executable, str(script), *args[1:]], **options)
    app["subprocess"] = SimpleNamespace(**{**vars(subprocess), "run":fake_run, "Popen":fake_open})
    def received():
        return json.loads((folder/"received.json").read_text("utf-8"))
    def invalid(edits):
        assert "updated" not in app["proposal"]("abcabc", json.dumps({"reply":"ok","edits":edits}))
    invalid([dict(find="abc",replace="xyz")])
    invalid([dict(find="abca",replace="xyz"),dict(find="bcab",replace="x")])
    invalid([dict(find="missing",replace="text")])
    with app["ThreadingHTTPServer"](("127.0.0.1",0),app["Handler"]) as server:
        server.address=f"127.0.0.1:{server.server_port}"
        threading.Thread(target=server.serve_forever,daemon=True).start()
        origin="http://"+server.address
        token=re.search(r'<meta name="fieldnotes-agent" content="([a-f0-9]+)">', urlopen(origin).read().decode())[1]
        for site,key in [(origin,""),("https://example.com",token)]:
            try:
                urlopen(Request(origin+"/agent/models", b'{"agent":"codex"}',
                     {"Content-Type":"application/json","Origin":site,"X-Fieldnotes":key}))
                raise AssertionError("allowed untrusted request")
            except HTTPError as err:
                assert err.code==403
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            p=browser.new_page(viewport={"width":1366,"height":900})
            p.set_default_timeout(5000)
            errors=[]
            p.on("pageerror",lambda err:(print(err.stack),errors.append(err)))
            p.add_init_script("""window.showDirectoryPicker=async()=>
             (await navigator.storage.getDirectory()).getDirectoryHandle('Field research',{create:true})""")
            p.goto(origin)
            def click(action):
                p.locator('[data-act="'+action+'"]:visible').first.click()
            def disk():
                return p.evaluate("async()=> (await docs[current].handle.getFile()).text()")
            def send(text):
                p.fill("#chatInput",text)
                p.press("#chatInput","Enter")
                p.wait_for_selector("#sendChat:enabled")
                assert not p.is_visible("#chatIssue"),p.inner_text("#chatIssue")
                return received()
            def choose(agent,model,level):
                p.select_option("#chatAgent",agent)
                p.select_option("#chatModel",model)
                p.select_option("#chatEffort",level)
            click("pick")
            p.wait_for_selector(".empty-note")
            click("new")
            p.fill("#composer input[name=title]","Release plan")
            p.fill("#composer input[name=tags]","planning")
            p.press("#composer input[name=tags]","Enter")
            p.wait_for_selector("#rendered")
            p.keyboard.insert_text("Review the changes, test the build, then release it.")
            p.wait_for_function("!loading && !changed.size")
            base=disk()
            assert 'planning' in base and 'Review the changes' in base
            p.keyboard.press("Shift+Home")
            click("chat")
            choose("codex","test-model","high")
            args,context=send("Summarize")
            assert context["markdown"]==base and context["filename"]=="Release plan.md"
            assert context["selection"].startswith("Review")
            assert 'model_reasoning_effort="high"' in args and 'read-only' in args and "test-model" in args
            assert not p.is_visible("#acceptEdit")
            args,context=send("Please add a diagram.")
            assert "Summarize" in context["history"] and "before release" in context["history"]
            p.wait_for_function("document.querySelector('#proposalCharts img')?.naturalWidth>0")
            assert disk()==base
            p.wait_for_function("document.querySelector('#acceptEdit').getBoundingClientRect().bottom<=document.querySelector('#messages').getBoundingClientRect().bottom")
            p.screenshot(path="previews/diagram.png")
            p.click(".editReview summary")
            assert "flowchart" in p.inner_text(".editReview pre")
            p.click("#acceptEdit")
            p.wait_for_selector("#undoEdit")
            assert "```mermaid" in disk()
            p.click("#undoEdit")
            p.wait_for_selector("#undoEdit",state="hidden")
            assert disk()==base
            choose("devin","swe-2","high")
            p.fill("#modelQuery","swe-2")
            assert p.locator("#chatModel option").count()==1
            assert p.input_value("#chatEffort")=="high"
            p.fill("#modelQuery","missing")
            assert p.is_disabled("#sendChat")
            p.fill("#modelQuery","swe-2")
            p.select_option("#chatEffort","high")
            p.set_viewport_size({"width":360,"height":760})
            assert p.evaluate("modal.scrollWidth<=modal.clientWidth")
            p.set_viewport_size({"width":1366,"height":900})
            args,context=send("Add task")
            assert "swe-2-high" in args and not context["history"]
            assert not Path(args[args.index("--prompt-file")+1]).exists()
            p.click("#discardEdit")
            assert disk()==base
            choose("claude","sonnet","medium")
            args,context=send("Change tag")
            assert "sonnet" in args and "medium" in args and "--tools" in args
            p.click("#acceptEdit")
            p.wait_for_selector("#undoEdit")
            assert disk()==base.replace("planning","launch")
            assert p.evaluate("docs[current].tags[0]")=="launch"
            p.click("#clearChat")
            p.set_viewport_size({"width":360,"height":760})
            assert p.evaluate("modal.scrollWidth<=modal.clientWidth")
            p.set_viewport_size({"width":1366,"height":900})
            p.fill("#chatInput","Wait")
            p.click("#sendChat")
            p.wait_for_selector("#stopChat")
            for _ in range(100):
                if app["RUNNING"]:
                    break
                p.wait_for_timeout(30)
            assert app["RUNNING"]
            p.click("#stopChat")
            p.wait_for_selector("#chatIssue")
            assert "Stopped" in p.inner_text("#chatIssue")
            click("close")
            click("theme")
            click("chat")
            assert p.input_value("#chatAgent")=="claude"
            p.wait_for_selector("#sendChat:enabled")
            send("Add task")
            p.evaluate("""async()=>{const w=await docs[current].handle.createWritable();
                          await w.write('External revision');await w.close()}""")
            p.click("#acceptEdit")
            p.wait_for_selector("#chatIssue")
            assert "changed on disk" in p.inner_text("#chatIssue") and disk()=="External revision"
            click("close")
            click("tab:scratch")
            p.focus("#draft")
            p.keyboard.type("/diagram")
            p.press("#slashQuery","Enter")
            assert "Mermaid" in p.input_value("#chatInput")
            click("close")
            p.fill("#draft","Scratch idea")
            click("chat")
            p.wait_for_selector("#sendChat:enabled")
            args,context=send("Add task")
            assert context["markdown"]=="Scratch idea" and not context["history"]
            p.click("#acceptEdit")
            p.wait_for_selector("#undoEdit")
            assert "Check release" in p.input_value("#draft")
            assert disk()=="External revision"
            assert not errors
            browser.close()
        server.shutdown()

with tempfile.TemporaryDirectory() as temp:
    run(Path(temp))
print("Agent tests passed")
