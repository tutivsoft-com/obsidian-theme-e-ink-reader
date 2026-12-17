"""Offline theme checks. Supply an Obsidian installation archive and optional output folder."""
import json
import struct
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def host_css(archive):
    # Read the installed stylesheet in memory. Never extract or redistribute it.
    with archive.open("rb") as stream:
        _, header_size, _, length = struct.unpack("<IIII", stream.read(16))
        files = json.loads(stream.read(length))["files"]
        entry = files["app.css"]
        stream.seek(8 + header_size + int(entry["offset"]))
        return stream.read(int(entry["size"])).decode()


def exercise(page, theme, width, output):
    page.set_default_timeout(2500)
    page.set_viewport_size({"width": width, "height": 320})
    page.add_style_tag(path=theme / "theme.css")
    main = page.locator("main")
    key = page.keyboard.press

    def show(title, content):
        main.evaluate("(node, html) => node.innerHTML = html", f"<h2>{title}</h2>{content}")

    def style(selector, prop, pseudo=None):
        return page.locator(selector).evaluate(
            "(el, [prop, pseudo]) => getComputedStyle(el, pseudo)[prop] ?? getComputedStyle(el, pseudo).getPropertyValue(prop)", [prop, pseudo]
        )

    def capture(name):
        assert main.evaluate("el => el.scrollWidth <= el.clientWidth"), name
        if output:
            page.screenshot(path=output / f"{width}-{name}.png")

    assert style("body", "--text-normal").strip() == "#101010"
    show("Field notes", """
        <article class="markdown-rendered">
        <aside class="callout">Low tide at 08:20</aside>
        <p><span class="list-bullet"></span> See <a href="#walk">walking route</a></p>
        <p id="walk">Follow the ridge to the old stone bridge and return along the river.</p>
        </article>""")
    assert style("a", "textDecorationLine") == "underline"
    assert style(".list-bullet", "backgroundColor", "::after") == "rgb(48, 48, 48)"
    page.click("a")
    assert page.evaluate("location.hash") == "#walk"
    capture("reading")
    show("Checklist", '<label><input type="checkbox"> Pack a map</label>')
    key("Tab")
    assert style("input", "outlineOffset") == "-2px"
    key("Space")
    assert page.is_checked("input")
    offset = "-2px" if theme == Path(".") else "2px"
    assert style("input", "outlineOffset") == offset
    capture("checked")
    key("Space")
    assert not page.is_checked("input")
    show("Edit note", """
        <section class="markdown-source-view mod-cm6"><div class="cm-contentContainer">
        <div class="cm-content" contenteditable="true">River crossing</div></div></section>""")
    key("Tab")
    assert page.locator(".cm-content:focus").count()
    key("End")
    page.keyboard.type("!")
    assert page.inner_text(".cm-content") == "River crossing!"
    key("Backspace")
    key("Shift+Home")
    assert page.evaluate("getSelection().toString()") == "River crossing", page.evaluate("[document.activeElement.tagName,getSelection().toString()]")
    assert style(".cm-content", "paddingLeft") == "8px"
    capture("selection")
    show("Notebook", """
        <div class="nav-file-title is-active">Field notes</div>
        <div class="nav-file-title">Packing list</div>""")
    assert style(".is-active", "outlineWidth") == "1px"
    assert style(".nav-file-title:last-child", "outlineStyle") == "none"
    capture("navigation")
    show("Note actions", '<div class="menu"><button>Move</button> <button>Copy</button></div>')
    key("Tab")
    key("Tab")
    assert style(".menu", "outlineWidth") == "1px"
    assert style("button:last-child", "outlineWidth") == "2px"
    capture("menu")
    show("Find notes", """<input type="search" placeholder="Search">
         <p>River crossing</p><p>Hill walk</p>""")
    page.locator("input").evaluate("""el => el.oninput = () =>
        document.querySelectorAll('p').forEach(p => p.hidden = !p.textContent.includes(el.value))""")
    key("Tab")
    page.keyboard.type("Hill")
    assert page.locator("p:visible").count() == 1
    capture("search")
    key("Escape")
    assert page.locator("p:visible").count() == 2
    show("New notebook", """<form><input required placeholder="Name">
        <button class="mod-cta">Create</button><p role="alert"></p></form>""")
    page.locator("form").evaluate("""form => {
        form.querySelector('input').oninvalid = e => {
            e.preventDefault();
            form.lastChild.textContent = 'Name required';
        };
        form.oninput = () => form.lastChild.textContent = '';
        form.onsubmit = e => {e.preventDefault(); form.lastChild.textContent = 'Created'}
    }""")
    page.click("button")
    assert page.inner_text("[role=alert]") == "Name required"
    capture("validation")
    page.fill("input", "Trails")
    key("Tab")
    assert style("button", "outlineOffset") == offset
    assert style("button", "animationName") == "none"
    assert style("button", "transitionDuration") == "0s"
    capture("primary")
    key("Enter")
    assert page.inner_text("[role=alert]") == "Created"
    show("Reading size", """<input type="range" min="16" max="22" value="16">
        <p>Look for a narrow path between the trees beyond the old bridge.</p>""")
    page.locator("input").evaluate("el => el.oninput = () => el.nextElementSibling.style.fontSize = el.value+'px'")
    key("Tab")
    key("End")
    assert style("p", "fontSize") == "22px"
    capture("large")
    show("Note details", """<div class="modal"><h3>Field notes</h3>
        <button onclick="this.parentNode.remove()">Close</button></div>""")
    key("Tab")
    assert style(".modal", "outlineWidth") == "1px"
    capture("modal")
    key("Enter")
    assert not page.locator(".modal").count()
    page.evaluate("document.body.className = 'theme-dark'")
    assert style("body", "--text-normal").strip() != "#101010"


if __name__ == "__main__":
    css = host_css(Path(sys.argv[1]))
    with sync_playwright() as driver:
        browser = driver.chromium.launch()
        for source in (Path("."), Path("next-release")):
            for size in (680, 360):
                tab = browser.new_page(offline=True)
                tab.set_content('<body class="theme-light"><main class="workspace-leaf-content"></main>')
                tab.add_style_tag(content=css)
                tab.add_style_tag(content="""
                    main.workspace-leaf-content {width:100%; padding:24px; display:block}
                    main :is(.menu,.modal,.markdown-source-view) {position:static; width:auto; padding:14px}
                    main .markdown-source-view.mod-cm6 .cm-contentContainer > .cm-content {width:100%;max-width:none;display:block;user-select:text;white-space:pre-wrap}
                    main form button {margin-left:12px}
                    main .callout {padding:12px}
                """)
                dest = Path(sys.argv[2]) if len(sys.argv) > 2 and source != Path(".") else None
                exercise(tab, source, size, dest)
                print(browser.version, source, size, "passed")
                tab.close()
        browser.close()
