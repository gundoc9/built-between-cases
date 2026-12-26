# Built Between Cases

Tools for anaesthesia and intensive care, built by clinicians, many of them with AI. Each one opened and checked, with its maker named.

Live at https://ganeshsivasankara.com/built-between-cases/

Curated by Dr Ganesh Sivasankara. To suggest a tool or a correction, write to ganesh@ganeshsivasankara.com.

The page is `index.html`. Every upload to this repository republishes it, and the link-preview picture, the Home Screen icon and the phone picture for the My work page are redrawn automatically.

The syringes are drawn by the page's own script. Because that drawing is slow on a phone, the publish step also stores the finished drawings as pictures (`.github/drawings.py`) and adds them to the published page, so the live page carries a block (`id="drawn"`) and three `fonts/drawn-*.webp` files that are not in this repository. A drawing without a picture is drawn live.

The page also carries a plain copy of the list, grouped by type, for search tools that read a page without running its script; in a browser the usual index replaces it. The publish step refreshes the copy each time the page goes live (`.github/plain_list.py`).

The fonts (Besley, Sofia Sans, Sofia Sans Condensed and Caveat, SIL Open Font License) are stored in `fonts/`, so the page loads nothing from outside the site.

The list itself is released under CC0: copy it and reuse it freely. Each tool keeps its own licence.
