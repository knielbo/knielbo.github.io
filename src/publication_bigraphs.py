import os
import re
from collections import defaultdict
from textwrap import shorten

import matplotlib.pyplot as plt
import networkx as nx
from bs4 import BeautifulSoup, NavigableString, Tag

from pure_to_web import YEAR_PATTERN


def publication_venue(div, title):
    # The first emphasized text in a standalone output is its title.
    types = set(div.get('class', []))
    periodical_or_chapter = types.intersection({
        'rendering_contributiontojournal', 'rendering_contributiontobookanthology',
    })
    after_title = []
    for sibling in title.next_siblings:
        if isinstance(sibling, Tag):
            if sibling.name == 'a':
                break
            if periodical_or_chapter:
                venue = sibling if sibling.name == 'em' else sibling.find('em')
                if venue:
                    return ' '.join(venue.stripped_strings)
            after_title.append(sibling.get_text(' ', strip=True))
        else:
            after_title.append(str(sibling))
    tail = ' '.join(' '.join(after_title).split()).strip(' .')
    if 'rendering_contributiontoconference' in types:
        event = re.search(r'(?:Abstract from|presented at)\s+(.+)', tail, flags=re.IGNORECASE)
        return event.group(1) if event else None
    if 'rendering_nontextual' in types and tail.startswith('Dataset, '):
        return tail[len('Dataset, '):]
    if {'rendering_workingpaper', 'rendering_othercontribution', 'rendering_bookanthology'}.intersection(types):
        return tail.split('. ', 1)[0] or None
    return None


def iter_publication_credits(soup):
    for div in soup.select('div.rendering_researchoutput'):
        byline = []
        for child in div.children:
            if isinstance(child, NavigableString):
                date = YEAR_PATTERN.search(child)
                if date:
                    byline.append(child[:date.start()])
                    break
            byline.append(child.get_text() if isinstance(child, Tag) else str(child))
        else:
            continue

        credits = re.sub(r'\s*\(Eds?\.\)', '', ''.join(byline)).strip(' ,')
        authors = []
        for credit in re.split(r'(?<=\.),\s*|\s+&\s+', credits):
            name = credit.lstrip('& ').strip()
            if name:
                surname, _, initials = name.partition(', ')
                initials = re.sub(r'[.\s]', '', initials)
                authors.append(f'{surname}-{initials}' if initials else surname)
        title = child.find_next_sibling()
        yield int(date[1]), authors, publication_venue(div, title) if title else None


def author_venue_graph(records):
    graph = nx.Graph()
    for authors, venue in records:
        for author in authors:
            graph.add_node(author, bipartite=0, label=author)
        if venue:
            venue_node = ('venue', venue)
            graph.add_node(venue_node, bipartite=1, label=shorten(venue, width=28, placeholder='…'))
            graph.add_edges_from((author, venue_node) for author in authors)
    return graph


class PublicationBipartiteGraph:
    def __init__(self, html_file):
        self.html_file = html_file
        self.publications = defaultdict(list)

    def parse_html(self):
        with open(self.html_file, encoding='utf-8') as file:
            soup = BeautifulSoup(file, 'html.parser')
        self.publications.clear()
        for year, authors, venue in iter_publication_credits(soup):
            self.publications[year].append((authors, venue))

    def plot_bigraphs(self, output_folder='../figs'):
        years = sorted(self.publications.keys())
        n_years = len(years)

        fig, axes = plt.subplots(1, n_years, figsize=(4*n_years, 4), squeeze=False)
        axes = axes.flatten()

        for idx, year in enumerate(years):
            B = author_venue_graph(self.publications[year])
            palette = ['#C2B280', '#2E5242']
            colors = [palette[group] for _, group in B.nodes(data='bipartite')]
            labels = nx.get_node_attributes(B, 'label')
            pos = nx.spring_layout(B, k=0.3, seed=42)
            nx.draw(B, pos, ax=axes[idx], node_size=100, labels=labels, with_labels=True,
                    font_size=7, edge_color='gray', node_color=colors, width=2.0, font_weight='bold')
            axes[idx].set_title(f'{year}', fontsize=14, fontweight='bold')

        plt.tight_layout()
        os.makedirs(output_folder, exist_ok=True)
        plt.savefig(os.path.join(output_folder, 'yearly_publication_bigraphs.png'), dpi=300)
        plt.close()

if __name__ == "__main__":
    html_path = '../files/pure_research_outputs.html'
    bigraph = PublicationBipartiteGraph(html_path)
    bigraph.parse_html()
    bigraph.plot_bigraphs()
