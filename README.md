# Kristoffer Nielbo’s academic website

This repository holds the static HTML served by GitHub Pages for Kristoffer Nielbo’s [academic website](https://knielbo.github.io/).

- **Homepage.** Edit [index.html](index.html) directly to update the biography, current affiliations, projects, selected publications, advising, or contact information. The selected publications are handpicked. The contact email is written out in words.
- **Publications.** The [publications page](https://knielbo.github.io/publications.html) lists research outputs by year, newest first. A banner shows yearly author–venue networks. The expandable *Research areas over time* map shows one dot per output, grouped by year and primary research area. Select a group to see its titles.

The Aarhus University Pure HTML export dated **11 December 2026** contains 201 outputs with citation years spanning 2011–2027, classified into eight research areas. The accompanying BibTeX file updates the 3 December export with the three new and three revised citations.

## Research finder

Select **Find research** on the homepage or publications page, or press **Ctrl+K** on Windows/Linux or **Command+K (⌘K)** on macOS. The link shows both shortcuts and exposes them to assistive technology; clicking or tapping the link also opens the finder. Search by title, author, year, or research area. Use the arrow keys to move through results, **Enter** to open a result, and **Escape** to close the finder. **Copy citation** copies the full citation from the Pure export.

The finder reads [assets/research-index.json](assets/research-index.json), generated from the same Pure export and research-area assignments as the publications page. The normal publication update below regenerates this index; do not edit it by hand.

When changing `assets/research-finder.js`, update its `?v=` revision in both `index.html` and `publications_template.html`, then rebuild the publications page. This makes browsers request the updated script instead of a cached copy.

## Hidden emergence mode

With the homepage focused, type `emergence` on your keyboard to reveal a small, monochrome Game of Life beneath the name. The caption reads *“Simple rules. Complicated cultures.”*

- Click the pattern to seed a new one. You can also focus it with Tab and press Enter or Space.
- Select **Pause** or **Play** to control the animation.
- Press **Escape** or select **Hide** to close it. Type `emergence` again to reopen it.

The animation starts paused when the visitor prefers reduced motion, and stops running while the page or the pattern is hidden. The trigger ignores typing in editable fields and shortcuts using Ctrl, Command, or Alt.

The implementation uses JavaScript and a canvas, with styling scoped to the hidden figure. Edit [assets/emergence.js](assets/emergence.js) for the trigger and simulation, or [assets/emergence.css](assets/emergence.css) for its appearance.

## Update the publications

1. Export the same full research output list from Pure as APA HTML and BibTeX. Replace [the HTML file](files/pure_research_outputs.html) and [the BibTeX file](files/pure_research_outputs.bib) with those exports.
2. Run the update from the repository root using the commands below. The first three commands set up a Python environment for the standard publication scripts. On later runs, activate the same environment and run the last command again.

   ```sh
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -r requirements.txt
   (cd src && MPLBACKEND=Agg bash update_publications.sh)
   ```

3. Review any outputs reported as **Awaiting classification**. In [files/research_areas.json](files/research_areas.json), assign each new output a unique numeric `id` and a `domain` from the file’s list of areas. Copy its `year` and `title` from the export and include its `url` if available. Keep existing IDs when correcting records. If two records share all three matching fields, include each full citation in its `citation` field. Rerun the update after editing assignments.

The [update script](src/update_publications.sh) runs from `src/`. The figure scripts resolve paths relative to that directory.

| Step | What it produces |
| --- | --- |
| [pure_to_web.py](src/pure_to_web.py) | Builds [publications.html](publications.html) from the Pure export, area assignments, and [HTML template](publications_template.html). It embeds both the citations and the data for the dot map, and writes [the research finder index](assets/research-index.json). |
| [publication_bigraphs.py](src/publication_bigraphs.py) | Draws the yearly author–venue networks from the HTML export and saves the [banner image](figs/yearly_publication_bigraphs.png). |
| [publication_bigraphs_robust.py](src/publication_bigraphs_robust.py) | Draws the [yearly publication networks](figs/yearly_publication_bigraphs_robust.png) from BibTeX, connecting each output to its listed contributors and any named journal or book. |
| [publication_trend.py](src/publication_trend.py) | Plots [annual output counts and their fitted trend](figs/publication_trend.png) and the [five-panel trend and coauthorship figure](figs/publication_trends.png) from the HTML export. |
| [publication_insert_fig.py](src/publication_insert_fig.py) | Inserts the banner above the heading in the generated publications page. |

For layout changes, edit the template and rebuild. For the map’s appearance or interactions, edit its [CSS](assets/research-areas.css) or [JavaScript](assets/research-areas.js).

## Preview and publish

From the repository root, run `python3 -m http.server 8000 --bind 127.0.0.1` and open the [local homepage](http://127.0.0.1:8000/) or [local publications page](http://127.0.0.1:8000/publications.html). After a publication update, check the newest citations, open the dot map, and select a group to verify its titles. Open the research finder on both pages and check a search and copied citation.

GitHub Pages serves the repository root on `main`. Commit the changed source files together with the regenerated `publications.html`, research finder index, and figures when they change, then push to `main` to publish.
