#!/usr/bin/env python3
"""Refresh tools/publications.json from the ORCID record, Crossref and OpenAlex.

ORCID supplies the list of works (their DOIs); Crossref supplies the title,
venue, date and authors for each DOI; OpenAlex supplies the citation count.
Run inside the website repo:

    python3 tools/fetch_pubs.py

Then rebuild the pages with `python3 tools/build.py tools`. Nothing is written
unless every lookup succeeds, so a network failure leaves the old list intact.
"""
import datetime, json, pathlib, re, sys, urllib.error, urllib.parse, urllib.request

ORCID_ID = '0000-0002-2780-7125'
OWNER = ('rupendra', 'hada')                      # both words must appear in one author name
OWNER_NAME = 'Hada, Rupendra Pratap Singh'        # how that author is written on the site
OUT = pathlib.Path(__file__).with_name('publications.json')
AGENT = 'site-build/1.0'

BIB = {'journal-article': ('article', 'journal')}  # everything else is cited as @inproceedings
STOP = {'a', 'an', 'the', 'of', 'in', 'on', 'for', 'and', 'to', 'with', 'new', 'novel', 'study', 'analysis'}


def get(url):
    req = urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': AGENT})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def clean_doi(value):
    return re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', value.strip(), flags=re.I)


def orcid_dois():
    """DOIs of every public work on the ORCID record, newest first."""
    dois = []
    for group in get(f'https://pub.orcid.org/v3.0/{ORCID_ID}/works').get('group', []):
        ids = (group.get('external-ids') or {}).get('external-id', [])
        doi = next((clean_doi(i['external-id-value']) for i in ids if i.get('external-id-type') == 'doi'), None)
        title = group['work-summary'][0]['title']['title']['value']
        if doi is None:
            print(f'  skipped (no DOI on ORCID): {title}')
        elif doi.lower() not in (d.lower() for d in dois):
            dois.append(doi)
    return dois


def text(value):
    """Crossref strings can carry JATS/HTML tags and stray whitespace."""
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', value or '')).strip()


def author_name(author):
    full = ' '.join(x for x in (author.get('given'), author.get('family')) if x)
    if all(word in full.lower() for word in OWNER):
        return OWNER_NAME
    if author.get('given') and author.get('family'):
        return f"{author['family']}, {author['given']}"
    return full or author.get('name', '')


def crossref(doi):
    m = get('https://api.crossref.org/works/' + urllib.parse.quote(doi))['message']
    authors = [author_name(a) for a in m.get('author', [])]
    if OWNER_NAME not in authors:
        raise SystemExit(f'{doi}: Crossref lists no author matching {" ".join(OWNER)!r} ({authors}). '
                         'The DOI on ORCID is probably wrong; fix it there and run again.')
    containers = [text(c) for c in m.get('container-title', [])]
    # A book chapter lists the series first and the book last; journals list one title.
    venue = containers[-1] if m.get('type') == 'book-chapter' else containers[0]
    date = (m.get('issued') or {}).get('date-parts', [[None]])[0]
    bib_type, bib_key = BIB.get(m.get('type'), ('inproceedings', 'booktitle'))
    return {
        'doi': m['DOI'],
        'title': text(m['title'][0]),
        'venue': venue,
        'year': date[0],
        'date': '-'.join(f'{part:02d}' for part in date),
        'authors': authors,
        'type': bib_type,
        'key': bib_key,
        'abstract': text(m.get('abstract')),
    }


def citations(doi):
    """Citation count from OpenAlex, or None if OpenAlex does not know the DOI."""
    try:
        return get(f'https://api.openalex.org/works/https://doi.org/{doi}?select=cited_by_count')['cited_by_count']
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return None
        raise


def cite_key(pub, taken):
    word = next((w for w in re.findall(r'[a-z]+', pub['title'].lower()) if w not in STOP), 'paper')
    key = f"{OWNER[1]}{pub['year']}{word}"
    while key in taken:
        key += 'b'
    taken.add(key)
    return key


def main():
    try:
        dois = orcid_dois()
        pubs = [crossref(doi) for doi in dois]
        today = datetime.date.today().isoformat()
        for pub in pubs:
            pub.update(citations=citations(pub['doi']), citations_date=today)
    except (urllib.error.URLError, TimeoutError) as err:
        sys.exit(f'lookup failed, {OUT.name} left unchanged: {err}')
    pubs.sort(key=lambda p: p['date'], reverse=True)
    taken = set()
    for pub in reversed(pubs):                      # oldest first, so existing keys stay stable
        pub['id'] = cite_key(pub, taken)
    OUT.write_text(json.dumps(pubs, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'wrote {len(pubs)} publications to {OUT}')
    for pub in pubs:
        print(f"  {pub['year']}  {pub['id']:<22} cited {pub['citations'] or 0:>3}  {pub['title'][:60]}")


if __name__ == '__main__':
    main()
