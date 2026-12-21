# v0.4.0 RC Draw workspace

The Draw toolbar groups file operations, drawing tools, editing and navigation commands, and display options. Groups wrap to a secondary row when space is limited. Tooltips describe every command. The file menu retains text labels.

The drawing file control includes a document icon and retains its labelled menu.
Display options can wrap individually at narrower widths. Layer ordering buttons
are disabled when the selected object cannot move in that direction.

The canvas, Objects and Properties panels share a horizontal splitter. Drag its handles to adjust the workspace. Panel sizes are stored in the platform's Qt settings. Properties scroll vertically and numeric fields use keyboard editing without spinner buttons.

The drawing document, rendering, project format and existing commands remain in use. Object visibility is controlled by the list checkboxes. Locking can be toggled from the Objects panel or its context menu.

Run `python -m unittest discover -s tests -v` for the source regression suite. The Windows portable workflow also runs the packaged smoke test at Qt scale factors 1, 1.25 and 1.5. Native Windows display scaling and manual visual checks remain separate from these automated tests.
