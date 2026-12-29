# rupendra248.github.io

Academic website for **Dr. Rupendra Pratap Singh Hada**, FAPESP Postdoctoral Fellow at
COPPE, Federal University of Rio de Janeiro (UFRJ), Brazil. PhD in Computer Science,
IIT Indore (2021–2025).

Live at [rupendra248.github.io](https://rupendra248.github.io/).

## Pages

| Page | Contents |
|---|---|
| `index.html` | Research profile, research themes, latest publications and an interactive sensor illustration |
| `about.html` | Biography, interests, details |
| `research.html` | Ongoing projects and illustrated studies linked to papers |
| `publications.html` | Peer-reviewed papers with summaries, BibTeX and DOIs |
| `resume.html` | Appointments, education, grants, publications, teaching and service |
| `skills.html` | Technical areas |
| `contact.html` | Contact details and enquiry form |

## Design

The site is seven hand-edited static pages that share `assets/canopy.css` and
`assets/canopy.js`. It uses system fonts and has no framework or build step.

- `canopy.js` draws the landscape behind each page on a canvas. The scene changes
  from sunset to night as the page scrolls. Mist, birds and fireflies move; the
  "Pause motion" button stops them, and the choice is remembered between pages.
- The home page illustration compares rotating the leader among seven sensors
  with keeping one fixed leader, and counts the rounds each network lasts.
- `canopy.css` adds the icons beside the CV, email and profile links by matching
  the link address, so a new link to the same service gets its icon automatically.
- Each paper on `publications.html` has its own address,
  `publications.html#<BibTeX key>`. Opening one highlights the paper and shows
  its summary. The home page paper titles link to these addresses.

## Editing

Edit the HTML files directly, then check the script with
`node --check assets/canopy.js` if you changed it.

When a paper is published, add it in four places: the entry on
`publications.html` (its `id` is the BibTeX key), the paper list on `index.html`,
the list on `resume.html`, and the structured data block in the head of
`publications.html`. Update the counts on the home page and the publications
heading, and the `lastmod` dates in `sitemap.xml`.

Every page head carries the Google Analytics tag, a canonical address and
link-preview tags. The home, About and Publications pages also carry structured
data for search engines. The contact form posts to Formspree.

## Earlier design tools

`tools/` generated the previous terminal-style design. Do not run
`tools/build.py` here: it overwrites the seven pages with that design.
`tools/fetch_pubs.py` still refreshes `tools/publications.json` with Crossref
metadata and OpenAlex citation counts, which helps when updating citation
counts by hand.

## Downloadable CV

`assets/resume/Rupendra_CV.pdf` is compiled from the LaTeX CV, which is kept
outside this repository. Replace the file to update it.
