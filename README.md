# rupendra248.github.io

Academic website for **Dr. Rupendra Pratap Singh Hada**, FAPESP Postdoctoral Fellow at
COPPE, Federal University of Rio de Janeiro (UFRJ), Brazil. PhD in Computer Science,
IIT Indore (2021–2025).

Live at [rupendra248.github.io](https://rupendra248.github.io/).

## Pages

| Page | Contents |
|---|---|
| `index.html` | Research profile, latest publications and interactive sensor network |
| `about.html` | Biography, interests, details |
| `research.html` | Ongoing projects and illustrated studies linked to papers |
| `publications.html` | Peer-reviewed papers with summaries, BibTeX and DOIs |
| `resume.html` | Appointments, education, grants, publications, teaching and service |
| `skills.html` | Technical areas |
| `contact.html` | Contact details and enquiry form |

## Design

Each page types its opening command on the first visit in a session. Content appears
immediately. On phones, tap Terminal to open the prompt. On a keyboard, press `/`
to focus the prompt. Try `help`, `pub 1`, `bibtex 1` or `theme`.

The homepage simulation uses minimum-hop routing. Change the radio range or add
sensors to explore connectivity. Reduced motion keeps the diagram still. Without
JavaScript, the academic content and all navigation links remain available.

## Build

Run these commands from the repository root. The first command refreshes the
publication data over the network. Skip it to rebuild from the saved records.

```sh
python3 tools/fetch_pubs.py
python3 tools/build.py tools
node --check assets/js/site.js
```

- `tools/build.py` generates the seven pages and the terminal data. Edit the source
  functions for page content. Page heads retain metadata, fonts and analytics.
- `tools/publications.json` stores the ORCID list with Crossref metadata and
  dated OpenAlex citation counts. Add published works to ORCID first.
- `tools/pub_notes.json` stores DOI-specific summaries, venue labels and BibTeX
  fields. The research galleries in `WORKS` reference these records by DOI.
- `tools/site.js.tpl` and `assets/css/style.css` control interaction and layout.
  The site uses IBM Plex Mono and IBM Plex Sans. The contact form posts to Formspree.

## Refresh the downloadable CV

After changing appointments or publications, rebuild the pages and open
`resume.html` in Chrome. Print to PDF on A4 with default margins, scale 100%,
and browser headers and footers disabled. The print stylesheet removes the
terminal frame and adds the name and contact links. Check page breaks and DOI
links before saving to `assets/resume/Rupendra_CV.pdf`.
