# Atlas of formulations of quantum mechanics

A static website that lists formulations of quantum mechanics, their postulates as print states them, and the relations between them, quoted from publicly available papers with places.

## View

Serve the folder over HTTP and open the page; there is no build step:

    python3 -m http.server

The page loads only its own files (`index.html` and `data/*.json`) and makes no external requests. It can be served by GitHub Pages as it is.

## How to read

- **Formulations** (boxes) carry a summary, quotes of the postulates and, for rivals of the textbook formulation, what they vary.
- **Relations** (lines) have one of four kinds: EQ (same predictions in the stated class), EQ-dom (same predictions on a stated domain), MAP (a structural relation or translation), DIV (predictions differ; experimental status as printed). Each relation holds only in its stated class.
- A place such as "p4" is the PDF page of the arXiv version listed under Sources. Journal articles and books are cited by section, equation or journal page.

## Cite

Cite the original papers (arXiv id or DOI under Sources), not this site, for any statement quoted here. The year of an arXiv entry is the year of its first posting; journal publication can be earlier or later. Quotes are short excerpts for identification; check them against the original.

## Extend

Add entries to `data/nodes.json`, `data/edges.json` and `data/sources.json`. New categories (`data/categories.json`) and edge kinds (`data/kinds.json`) need data only: the page renders them from the files. A formulation without `x` and `y` is placed below the others. Check with:

    python3 -I scripts/check.py

## License

- Data and text (`data/`, `README.md`, `NOTES.md` and the prose of the page): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see `LICENSE-CC-BY-4.0`.
- Code (`scripts/` and the script and markup in `index.html`): MIT, see `LICENSE`.

Quoted passages remain the work of their authors. They are reproduced for citation and are outside both licenses.
