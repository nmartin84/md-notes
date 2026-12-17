# Fieldnotes

[Open Fieldnotes](index.html) in desktop Chrome or Edge. Only **index.html** is needed. It includes the interface, Markdown parser, license, icons and illustrations. You can open the file directly or serve it as a static page on HTTPS or localhost. Folder access requires a browser with [directory picker support](https://developer.mozilla.org/en-US/docs/Web/API/Window/showDirectoryPicker).

## First run

1. Select **Choose workspace folder** and pick an empty folder or an existing collection of Markdown notes. Choose a dedicated notes folder because the app scans its subfolders too.
2. Allow read and write access. The browser remembers the selected folder when it supports storing directory handles. If prompted on a later visit, choose **Reconnect folder**.
3. Select **New note** or the **+** beside a folder. Enter a title and press **Enter** to create the file and start writing. You can also set tags, choose a banner, or change the destination before creating the note. **Create Markdown guide** adds one optional example file.

[First-run screen](previews/setup.png) · [Create a note](previews/create.png) · [New note](previews/fresh-note.png) · [Tagged note](previews/tagged.png) · [Selection toolbar](previews/formatting.png)

Open the workspace name in the left sidebar to change folders, create the guide, or **Refresh files from disk** after changing files in another editor. On a small screen, the top-right panel buttons open the sidebars.

Use the **moon or sun** on the welcome screen or in the header to switch between light and [dark mode](previews/dark.png). Fieldnotes starts with your system preference and remembers your choice in this browser.

## Organizing notes

- **Filter notes** matches file names, folder paths and header tags. Enter opens the first result. Escape clears the filter. For full-text search, use **Ctrl + K** or **Cmd + K**.
- The controls beside **Folders** create a folder, switch between alphabetical and recently modified order, or collapse and expand the tree. Choose a parent when creating a nested folder. Use **+** beside a folder to create a note there.
- Select **…** beside a file or right-click it to pin, rename, move, duplicate, link to a project or download a copy. You can also drag a note onto a folder, review the destination and confirm the move.
- Renaming changes the filename and keeps the Markdown headings as written. Moving and renaming preserve tags, banners, pins and project associations. Fieldnotes verifies the new copy before removing the old file. A duplicate starts as a separate note, even when the original is a project.
- **Update inline links and images** is checked by default. It adjusts inline Markdown paths to known workspace notes and attachments, including links from other loaded notes to the moved file. Clear it to keep the Markdown unchanged. Check reference-style links, paths in front matter and links from outside the workspace manually.

## Working with notes

- **Notes** opens in a single Read view. Click in the rendered note and type, or paste Markdown. The app renders your changes inline and saves after a short pause. Press **Ctrl + S** or **Cmd + S** to save immediately. Wait for **Saved** before closing. The note menu can pin a file, change its project or download a Markdown copy.
- **Projects** lists Markdown files marked as projects. Open a file and choose **File type → Project** at the top of the right panel. **Open project** goes to that file. **Details** shows the status, target date, and linked notes. **New project** creates a Markdown file in the `Projects/` folder. Projects created in older versions remain available.
- **Tasks** shows Markdown checkboxes across loaded files. Check a box to update its source file or follow its arrow to jump to the corresponding line.
- **Scratch Space** saves each capture in `Scratch/` when you select **Capture** or press **Ctrl + Enter** or **Cmd + Enter**. A draft is temporary until captured. **Move to notes** offers the same inline link updates as a sidebar move.

## Tags and banners

Choose **Add tags** or **Edit tags** under the title. Separate names with commas and press **Enter** or **Save tags**. Clear the field and save to remove all tags. Click a tag to find files with that tag. Body hashtags stay ordinary text, so add any you want to keep as tags through the header.

Fieldnotes stores tags in YAML front matter at the top of the Markdown file. It reads simple inline and multiline lists and keeps the rest of the header separate from the editable text.

```markdown
---
tags: ["research", "fieldwork"]
---
# Field notes
```

Choose **Change banner** on the banner or in the note menu to select a landscape, upload an image, enter an image URL, reuse a workspace image or remove the banner. Banner preferences live in `.fieldnotes.json` and do not add an image to the Markdown body.

## Images and attachments

Use the [Attach button](previews/attach.png) in Notes or Scratch Space, or type `/attach` for files and `/image` for images. You can also drop files directly on a note or scratch draft, or paste a screenshot. Scratch shows the Markdown until you capture it.

- **Upload** opens the system file picker or accepts dropped files. Select several files at once, or select one to customize its description. Fieldnotes copies them into `Attachments/` in your workspace and adds a number to duplicate names. A Markdown file becomes a regular workspace note.
- **Workspace** links to an existing file without copying it. Refresh the workspace first if you added the file outside Fieldnotes.
- **Image URL** takes a direct HTTP or HTTPS image link. Use **Preview** to check it before inserting. Dropping a web image URL opens this dialog. Online images stay on the original host, which receives a request when you preview or view them. Use a local copy for offline access.

Images display inline. Click another file's link to download it. The **×** beside a standalone attachment removes the reference from the note. The file remains on disk, including when an insertion is undone or a scratch draft is discarded. Back up the attachment folder with your notes.

## Project files and linked notes

In a note or Scratch Space, type `[[` to open the [note picker](previews/link-picker.png). Filter by name or folder path, then click a result or use the arrow keys and **Enter** or **Tab**. Typing `]]` also accepts the first matching result. **Escape** cancels. The picker inserts an ordinary relative Markdown link such as `[Project plan](../Projects/Project%20plan.md)`. The target note lists the source in **Backlinks**. The brackets are a typing shortcut. Existing wiki-style links are left as written.

Choose **File type → Note** to remove a card from Projects. The file stays in place. Switching it back to Project restores its settings and linked notes. The choice is saved by path in `.fieldnotes.json` and leaves the Markdown text unchanged.

To include a regular note in a project, use **Note options → Change linked project**. The project counts tasks from its own file and its linked notes. If you turn a linked note into a project, its tasks count toward its own card. Changing it back restores its previous assignment.

## Searching inside files

Choose **Search workspace** or press **Ctrl + K** or **Cmd + K** with no text selected. [Search results](previews/file-search.png) include filenames, folder paths, header tags and matching lines grouped by file. Search is literal and case-insensitive. Line numbers count the YAML header. Use **Show more matching lines** for longer lists.

Click a matching line to jump to it, or use the arrow keys and **Enter**. Visible matches are highlighted briefly in the note. For hidden Markdown such as a link destination, the editor jumps to nearby rendered text.

## Mermaid diagrams and local generation

Type `/diagram` or select a passage and choose **Generate diagram** on the formatting toolbar. You can also open **Note options → Generate diagram**. Edit the description, choose **Flowchart** or **Sequence diagram**, then choose **Download & generate** on first use. Short descriptions with explicit steps, decisions and participants work best.

The [diagram editor](previews/diagram.png) shows editable Mermaid code and a live preview. Check the labels, order and branches. The model can miss steps or reverse arrows even when the syntax is valid. **Insert diagram** adds a standard `mermaid` fenced block below the text. The original passage stays in the note. Use **Show code** to edit an [inline diagram](previews/mermaid.png).

For manual diagrams, use `/mermaid` or set the language of an existing code block to **Mermaid**. Viewing and editing diagrams works offline without installing a model. The embedded [Mermaid renderer](https://mermaid.js.org/config/usage.html) runs in a sandbox. Configuration directives and YAML diagram front matter are disabled. Previews are limited to 30,000 characters and 250 edges.

### Model storage

Generation runs on the CPU through [wllama](https://github.com/ngxson/wllama). The first download fetches the [Qwen2.5-Coder 0.5B Instruct Q4_K_M model](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/blob/ebb2015119c907b064c512bf053e945850b5875f/qwen2.5-coder-0.5b-instruct-q4_k_m.gguf) from Hugging Face, about 491 MB. Fieldnotes checks the file's SHA-256 hash before loading. Prompts and notes stay on the device. Generation speed depends on your CPU and can take a minute or more.

Expand the **Qwen2.5-Coder** row to import the same GGUF file from disk or remove the cached copy. The cache belongs to this browser and site. Clearing site data, using a new browser profile or moving to a different origin may require another download. Model weights are separate from the workspace and HTML. Removing the model leaves saved diagrams intact.

## Fenced code blocks

- Type `/code` in Notes or start a line with three backticks, optionally add a language such as `python`, and press **Enter**. The editor inserts the closing fence. To convert existing text, select it, click the **/** button above the note, and choose **Code block**.
- The [code block toolbar](previews/code-block.png) lets you choose a language, copy the code without the Markdown fences, or **Exit** to continue below the block. Use **Ctrl + Enter** or **Cmd + Enter** to exit from the keyboard.
- **Enter** keeps the current indentation. **Tab** adds two spaces and **Shift + Tab** removes one level. These also work on selected lines. Backspace in an empty block removes it. If you paste a snippet containing its own fences, the editor lengthens the outer fence as needed.
- The offline highlighter colors common tokens such as strings, comments and keywords. It uses simple rules, so some language-specific syntax may have no color. The editing controls apply to top-level fences starting in the first column. Scratch Space uses plain Markdown while drafting.

## Formatting text

Select text in a note to open the floating toolbar. Choose bold, italic, strikethrough, highlight, inline code or a link. Heading, quote and task apply to the selected lines. These block choices are disabled inside tables and callouts. Fenced code stays literal. Press **Escape** to dismiss the toolbar.

Use **Ctrl + B** for bold, **Ctrl + I** for italic, **Ctrl + E** for inline code, and **Ctrl + K** for a link when text is selected. With no selection, **Ctrl + K** searches the workspace. Use **Ctrl + Z** to undo and **Ctrl + Shift + Z** to redo while editing. On macOS, use **Cmd** in place of **Ctrl**.

## Slash commands

In Notes or Scratch Space, type `/` at the start of a line or after a space. You can also click the **/** button. Type a command or part of its name, use **↑** and **↓** to choose, then press **Enter** or **Tab**. Click any suggestion to insert it. Type over selected placeholder text to replace it. **Escape** cancels. Use `//` to enter a literal slash where the menu would open.

[Preview the command menu](previews/commands.png)

| Insert | Commands |
| --- | --- |
| Paragraph or heading | `/text`, `/h1` through `/h6` |
| Lists and tasks | `/bullet`, `/number`, `/task`, `/done` |
| Structure | `/quote`, `/table`, `/code`, `/divider`, `/break` |
| Diagrams | `/diagram` for local generation, `/mermaid` for manual editing |
| Callouts | `/note`, `/tip`, `/important`, `/warning`, `/caution` |
| Inline formatting | `/bold`, `/italic`, `/bolditalic`, `/strike`, `/highlight`, `/inlinecode` |
| Links, images and files | `/link`, `/notelink`, `/image`, `/attach` |
| Header tags in Notes | `/tags` opens the tag editor |

Type `/callout` to compare all five callouts. Use `/notelink` or `/image` to choose a workspace file. Fieldnotes inserts a relative path. In a table cell, the menu hides block commands to protect the table layout.

## Storage and compatibility

Notes are plain UTF-8 `.md` files. The app preserves a UTF-8 byte order mark and uses the file’s first line ending when saving. A workspace file called `.fieldnotes.json` stores projects, assignments and pins by relative path. Keep this file when backing up or moving your workspace. Renaming a file outside the app can break its assignments and links.

The app reads Markdown files recursively except inside `.git`. It reports unreadable files. It checks for changes on disk before writing. On a conflict, choose **Resolve** and download your version before reloading the disk copy. There is no background sync or version history.

The embedded markdown-it renderer supports tables, fenced code, lists, quotes, emphasis, strikethrough and links. Fieldnotes adds task checkboxes, callouts such as `> [!TIP]`, `==highlights==` and backlinks. The embedded js-yaml parser reads front matter. Local image formats include PNG, JPEG, GIF, WebP, AVIF, BMP, SVG and ICO. Raw HTML is disabled.

## Optional verification

Run `python tests/workspace.py` from the project root with Playwright and Chromium installed. The checks use an isolated browser filesystem and simulate the native folder picker and permission prompts. Neither Python nor Playwright is needed to use Fieldnotes.

To also test real generation, run `python tests/diagram_model.py path/to/model.gguf` with the Q4_K_M file above. This test runs offline in a temporary browser profile, imports the model, renders both diagram types across a reload and checks model removal.
