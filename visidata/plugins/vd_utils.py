"""General VisiData helper commands."""

import html

from visidata import BaseSheet, vd


@BaseSheet.command(
    "z&",
    "unescape-html",
    "In-place replace HTML entities (&quot;, &amp;) on selected rows for current column",
)
def unescape_html_inplace(sheet):
    """Unescape HTML entities in the current column, on selected rows or the cursor row."""
    col = sheet.cursorCol

    rows_to_clean = sheet.selectedRows if sheet.selectedRows else [sheet.cursorRow]

    cleaned_count = 0
    for r in rows_to_clean:
        val = col.getValue(r)
        if val is not None:
            new_val = html.unescape(str(val))
            if new_val != val:
                col.setValue(r, new_val)
                cleaned_count += 1

    vd.status(f'Unescaped HTML in {cleaned_count} row(s) for column "{col.name}"')
