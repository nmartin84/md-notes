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

## Delete and restore files

Right-click a note or use **… → Delete file → Move to Trash**. This works for project files and saved scratch captures too. To delete uploaded files, open the workspace menu and choose **Manage attachments**. Removing an image from a note still removes only its reference.

Open [Trash](previews/trash.png) from the sidebar or the workspace menu. **Restore** returns a file to its original folder. If another file now has the same name, rename that file first. **Delete permanently** removes the selected copy from disk after a second confirmation.

Trash is a folder named `.fieldnotes-trash` inside your workspace. Fieldnotes verifies the copy before removing the original. Trashed items stay out of search, projects and task lists. References in other notes remain in place and can be unavailable until the file is restored. Keep the Trash folder and `.fieldnotes.json` with your backups if you want to recover deleted items and their project associations.

## Working with notes

- The page title comes from the filename without `.md`. Use **… → Rename** to change it. The title stays outside text selections and edits. New notes start with an empty body. When an existing file starts with a Markdown heading that exactly matches the filename, Fieldnotes keeps that line on disk and displays the title once. Other headings remain editable.
- In a list, **Enter** continues the list and **Shift + Enter** adds a line within the item. Press **Enter** on an empty item to move up a level or leave the list. Use **Tab** and **Shift + Tab** to nest and unnest items. Cutting the full text of a list item moves its bullet or checkbox with it.
- **Notes** opens in a single Read view. Click in the rendered note and type, or paste Markdown. The app renders your changes inline and saves after a short pause. Press **Ctrl + S** or **Cmd + S** to save immediately. Wait for **Saved** before closing. The note menu can pin a file, change its project or download a Markdown copy.
- **Projects** lists Markdown files marked as projects. Open a file and choose **File type → Project** at the top of the right panel. **Open project** goes to that file. **Details** shows the status, target date, and linked notes. **New project** creates a Markdown file in the `Projects/` folder. Projects created in older versions remain available.
- **Tasks** shows Markdown checkboxes across loaded files. Check a box to update its source file or follow its arrow to jump to the corresponding line.
- **Today** collects critical reminders, due dates, dependencies and quick tasks. Press **Alt + J** from a workspace tab to capture something without leaving your current view.
- **Scratch Space** saves each capture in `Scratch/` when you select **Capture** or press **Ctrl + Enter** or **Cmd + Enter**. A draft is temporary until captured. **Move to notes** offers the same inline link updates as a sidebar move.

## Today and task planning

In [Today](previews/today.png), select **Remember**, **Task** or **Critical task**, type a line and press **Enter**. **Due date & owner** adds an optional date, local time and the person or team expecting the work. Use **Task with details** to add dependencies before saving. Captures go into `Daily/YYYY-MM-DD.md` using your local date.

- **Critical reminders** stay pinned across days until you check them off. The dot on Today indicates an open critical item or overdue task. Reminders are in-app only.
- **Due & daily** shows overdue tasks, tasks due today and undated tasks from the Daily folder. **Upcoming**, **Blocked**, **All open** and **Done** cover tasks across the workspace. Filter by task text, person, team or file. A date without a time is due at the end of that day.
- Use the pencil beside any task in **Today** or **Tasks**. Choose **Depends on** and search for one or more prerequisites. A task stays blocked until all prerequisites are complete. Use **Related to** to connect work without blocking it. Click a linked task to open its details. Edit the original task to remove a link.

For example, capture “Deploy the orders pipeline” for the Platform team by 15:00. Make it depend on “Approve the schema change” in a separate release note and relate it to “Publish the runbook.” Checking off the approval clears the blocker.

Fieldnotes stores details and stable IDs in HTML comments beside standard Markdown checkboxes. Adding a link gives the target checkbox an ID in its source file if needed. Preserve these comments when editing externally. Ordinary tasks need no metadata. The browser checks each file for external changes before writing.

### Task notes

Click a task title or reminder in **Today** or **Tasks** to open it. The checkbox completes the task independently. Choose another task on the left, use the previous and next arrows, or follow a linked task. **Back to Today** returns to your filtered list. On smaller screens, select **Details** under the title to see the owner, priority, project, links and source file.

Type directly in **Task notes**. This uses the Notes editor, including the selection toolbar, slash commands, `[[` links, attachments, callouts, code blocks, tables and Mermaid diagrams. The progress indicator counts checkboxes in these notes. Those checkboxes also appear as individual tasks across the workspace. Checking them all leaves the parent task open until you mark it complete.

Opening a task creates no files. The first edit creates a Markdown file in `Task notes/` and gives the source checkbox a stable ID if needed. The `fieldnotes_task` YAML field in the new file matches that ID. This keeps notes attached when a task is renamed or its source file moves. Preserve both IDs when editing outside Fieldnotes. Task notes remain searchable and available in Notes even if you delete the source checkbox.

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

## Agent chat

Use **Chat** on a note, project or scratch draft, or type `/chat`. The optional launcher lives in the same HTML file. Opening the file directly or serving it statically supports normal editing and shows setup instructions when you open Chat.

1. Install Python 3.9 or later and sign in to one or more of [Codex](https://developers.openai.com/codex/cli/reference), [Claude Code](https://code.claude.com/docs/en/cli-reference) or [Devin](https://docs.devin.ai/cli/reference/commands). The executable must be on your PATH. On Windows the launcher looks for native `.exe` installations.
2. Run `python -x index.html` in the app folder. Keep the terminal open. The launcher uses the Python standard library and listens only on your computer. Use `--port 8766` if the default port is taken. Press Ctrl+C to stop it.
3. Open [Fieldnotes with chat](http://127.0.0.1:8765/) in Chrome or Edge. Select your workspace again if you previously opened the HTML directly. Browsers store folder permissions separately for each address.
4. Choose the agent, model and reasoning level. For Codex the list comes from the installed CLI's bundled catalog. Claude offers Sonnet, Opus and Haiku aliases. Devin uses its model list and maps reasoning to the corresponding variant. You can also enter an exact model ID. Availability depends on your account. If prompted for workspace trust, run the CLI in `~/.fieldnotes/agent` and review the prompt there.
5. Ask a question or request changes. Press **Enter** to send or **Shift + Enter** for a new line. Review the proposed Markdown, request a revision, or choose **Discard** or **Apply & save**. **Undo changes** reverses the last applied edit if the file still matches. In Scratch Space, **Apply to draft** leaves the text unsaved until you capture it.

**Privacy and cost.** These CLIs run locally and may use online services, store prompts or incur charges. Sending shares the filename, full Markdown including YAML, any selected text, recent conversation for this file and agent, and any pending diff. The app does not include other notes or attachment contents in the prompt. Selecting text highlights the passage of interest and still sends the entire file. Fieldnotes keeps conversations in tab memory and saves model preferences in browser storage. **Clear chat** clears the current conversation and pending changes in the app. Provider and CLI retention policies may differ.

The launcher uses a dedicated working directory and restricted tool settings. It passes prompts over standard input for Codex and Claude, and uses a temporary prompt file for Devin. Fieldnotes applies the proposed edits through the browser's workspace permissions after checking for conflicts. Requests are limited to 2 MB including history, one at a time, with a five-minute timeout. Model context limits can be smaller.

## Mermaid diagrams

Use `/diagram`, **Note options → Generate diagram**, or select a passage and choose **Generate diagram**. Review the prefilled chat request before sending it. The [proposal preview](previews/diagram.png) renders the suggested diagram. Expand **Markdown changes** to inspect the source. Check labels, order and branches before applying. **Show code** edits an [inline diagram](previews/mermaid.png).

For manual diagrams, use `/mermaid` or set the language of an existing code block to **Mermaid**. Viewing and editing diagrams works offline without installing a model. The embedded [Mermaid renderer](https://mermaid.js.org/config/usage.html) runs in a sandbox. Configuration directives and YAML diagram front matter are disabled. Previews are limited to 30,000 characters and 250 edges.

## Fenced code blocks

- Type `/code` in Notes or start a line with three backticks, optionally add a language such as `python`, and press **Enter**. The editor inserts the closing fence. To convert existing text, select it, click the **/** button above the note, and choose **Code block**.
- The [code block toolbar](previews/code-block.png) lets you choose a language, copy the code without the Markdown fences, or **Exit** to continue below the block. Use **Ctrl + Enter** or **Cmd + Enter** to exit from the keyboard.
- **Enter** keeps the current indentation. **Tab** adds two spaces and **Shift + Tab** removes one level. These also work on selected lines. Backspace in an empty block removes it. If you paste a snippet containing its own fences, the editor lengthens the outer fence as needed.
- Cutting text inside a code block keeps its language and fences. Cutting from inside a block into a paragraph keeps the remaining code fenced. Backspace and Delete at the boundaries of neighboring paragraphs protect the delimiters.
- The offline highlighter colors common tokens such as strings, comments and keywords. It uses simple rules, so some language-specific syntax may have no color. The editing controls support backtick and tilde fences, including space-indented fences. Scratch Space uses plain Markdown while drafting.

## Copy and paste

Use **… → Copy note** from the sidebar or note menu, or select the whole note with **Ctrl + A** or **Cmd + A** and copy. Both copy the Markdown body without the toolbar, banner or YAML header. Use **Duplicate** to create a separate file that also keeps the header and banner.

Drag across a section and copy to keep its Markdown. Selecting a whole heading, task, table, callout or fenced block includes its formatting. Selecting part of a formatted phrase keeps the surrounding emphasis or link. To copy just the code without fences, use **Copy** on the code block toolbar.

Pasting in the same workspace tab updates relative inline links to known notes and attachments when you change folders. Copied tasks get new IDs if the originals still exist. The clipboard includes Markdown as plain text and an HTML version for apps that accept formatted content. Other apps decide which format to use.

Fieldnotes prefers plain text when a spreadsheet or other app also offers a bitmap. HTML-only selections paste as text. An image or file without text goes through the attachment importer. Empty or unsupported clipboard contents leave the selection intact. Inside a table cell, pasted line breaks become spaces and literal pipes are escaped to keep the table intact.

After pasting a complete table, fenced block, diagram or standalone Markdown image, type to continue in a paragraph below it. **Ctrl + Z** or **Cmd + Z** undoes the paste.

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
| Agent chat | `/chat` for questions and proposed edits |
| Diagrams | `/diagram` for a diagram request, `/mermaid` for manual editing |
| Callouts | `/note`, `/tip`, `/important`, `/warning`, `/caution` |
| Inline formatting | `/bold`, `/italic`, `/bolditalic`, `/strike`, `/highlight`, `/inlinecode` |
| Links, images and files | `/link`, `/notelink`, `/image`, `/attach` |
| Header tags in Notes | `/tags` opens the tag editor |

Type `/callout` to compare all five callouts. Use `/notelink` or `/image` to choose a workspace file. Fieldnotes inserts a relative path. In a table cell, the menu hides block commands to protect the table layout.

## Storage and compatibility

Notes are plain UTF-8 `.md` files. The app preserves a UTF-8 byte order mark and uses the file’s first line ending when saving. A workspace file called `.fieldnotes.json` stores projects, assignments and pins by relative path. Keep this file when backing up or moving your workspace. Renaming a file outside the app can break its assignments and links.

The app reads Markdown files recursively except inside `.git` and `.fieldnotes-trash`. It reports unreadable files. It checks for changes on disk before writing. On a conflict, choose **Resolve** and download your version before reloading the disk copy. There is no background sync or version history.

The embedded markdown-it renderer supports tables, fenced code, lists, quotes, emphasis, strikethrough and links. Fieldnotes adds task checkboxes, callouts such as `> [!TIP]`, `==highlights==` and backlinks. The embedded js-yaml parser reads front matter. Local image formats include PNG, JPEG, GIF, WebP, AVIF, BMP, SVG and ICO. Raw HTML is disabled.

## Optional verification

Run `python tests/workspace.py` from the project root with Playwright and Chromium installed. The checks use an isolated browser filesystem and simulate the native folder picker and permission prompts.

Run `python tests/agents.py` to exercise the loopback launcher, model selection, chat, diagram preview, edits, undo, cancellation and disk conflicts with temporary notes and simulated CLI responses. The test makes no model requests.

Run `python tests/today.py` to check daily capture, deadlines, linking tasks across files, blocked states, Trash, restore conflicts and permanent deletion using temporary files.

Run `python tests/task_notes.py` to check task details, Markdown editing, attachments, duplicate task names, dependencies, completion and moving a source file.

Run `python tests/clipboard.py` to test copying rendered selections, pasting across folders, continued typing, undo, redo and reopening saved Markdown. It dispatches clipboard events in Chromium without reading or changing your system clipboard.

Run `python tests/editing.py` to check the filename title, legacy headings, code block boundaries, list editing and cut/paste behavior in a private Chromium workspace.
