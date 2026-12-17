"""Optional offline test. Pass the official Qwen2.5-Coder 0.5B Instruct Q4_K_M GGUF."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

weights = Path(sys.argv[1]).resolve(strict=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.set_default_timeout(15000)
    page.context.set_offline(True)
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(Path("index.html").resolve().as_uri())
    page.wait_for_selector("#start .panel")

    # Exercise the dialog without granting access to any user's notes.
    def open_dialog(text):
        page.evaluate("raw => diagramDialog({raw, a:0, b:0})", text)

    def finish():
        page.wait_for_selector("#stopChart", state="hidden", timeout=180000)
        assert not page.locator("#generationInfo.warn").count(), page.inner_text("#generationInfo")

    open_dialog("Upload an image. Resize it. Display the thumbnail.")
    page.click("#modelLabel")
    page.set_input_files("#modelFile", weights)
    finish()
    page.wait_for_function("document.getElementById('generateChart').textContent==='Generate diagram'")
    page.click("#generateChart")
    finish()
    page.wait_for_function("document.querySelector('#chartPreview img')?.naturalWidth>0")
    chart = page.input_value("#chartText")
    assert chart.startswith("flowchart") and "resize" in chart.lower(), chart
    print(chart, flush=True)

    page.reload()
    page.wait_for_selector("#start .panel")
    open_dialog("The client asks the server for the current status. The server replies OK.")
    page.select_option("#diagramKind", "sequence")
    page.wait_for_function("document.getElementById('generateChart').textContent==='Generate diagram'")
    page.click("#generateChart")
    finish()
    page.wait_for_function("document.querySelector('#chartPreview img')?.naturalWidth>0")
    chart = page.input_value("#chartText")
    assert chart.startswith("sequenceDiagram") and "server" in chart.lower(), chart
    print(chart, flush=True)
    page.click("#modelLabel")
    page.click("#forgetModel")
    page.wait_for_function("document.getElementById('generateChart').textContent==='Download & generate'")
    assert not page.evaluate("modelStore('getKey')")
    browser.close()
    print("PASS")
