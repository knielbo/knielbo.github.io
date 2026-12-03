import os
from itertools import combinations

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from sklearn.linear_model import LinearRegression
from sklearn.utils import resample
import networkx as nx
import community as community_louvain

from publication_bigraphs import author_venue_graph, iter_publication_credits



class PublicationTrendVisualizer:
    def __init__(self, html_file):
        self.html_file = html_file
        self.publications = []

    def parse_html(self):
        with open(self.html_file, 'r', encoding='utf-8') as file:
            soup = BeautifulSoup(file, 'html.parser')
        self.publications = list(iter_publication_credits(soup))

    def prepare_data(self):
        records = pd.DataFrame(self.publications, columns=['Year', 'Authors', 'Venue'])
        self.df = records.groupby('Year').size().reset_index(name='Count')

    def estimate_trend(self, n_bootstrap=1000):
        x = self.df['Year'].values.reshape(-1, 1)
        y = self.df['Count'].values

        self.model = LinearRegression().fit(x, y)
        self.df['Trend'] = self.model.predict(x)

        rng = np.random.RandomState(42)
        bootstrapped_preds = []
        for _ in range(n_bootstrap):
            x_sample, y_sample = resample(x, y, random_state=rng)
            boot_model = LinearRegression().fit(x_sample, y_sample)
            bootstrapped_preds.append(boot_model.predict(x).flatten())

        bootstrapped_preds = np.array(bootstrapped_preds)
        self.pred_mean = np.mean(bootstrapped_preds, axis=0)
        self.pred_std = np.std(bootstrapped_preds, axis=0)

    def plot_trend(self, output_folder='../figs'):
        fig, ax = plt.subplots(figsize=(12, 6))
        years = self.df['Year']
        ax.bar(years, self.df['Count'], color='skyblue', edgecolor='black')
        ax.plot(years, self.df['Trend'], color='red', linewidth=2, label='Trend Line')
        ax.fill_between(
            years, self.pred_mean - 1.96 * self.pred_std, self.pred_mean + 1.96 * self.pred_std,
            color='red', alpha=0.3, label='95% Confidence Interval',
        )
        ax.set_title('Publication Trend with Uncertainty Estimation', fontsize=16)
        ax.set_xlabel('Year', fontsize=14)
        ax.set_ylabel('Number of Publications', fontsize=14)
        ax.grid(linestyle='--', alpha=0.6)
        ax.legend(loc='upper left')
        sns.despine(ax=ax, trim=True)
        fig.tight_layout()
        os.makedirs(output_folder, exist_ok=True)
        fig.savefig(os.path.join(output_folder, 'publication_trend.png'), dpi=300)
        plt.close(fig)

    def plot_trend_and_authors(self, output_folder='../figs'):
        sns.set(style='whitegrid', font_scale=1.2)
        fig, axes = plt.subplots(1, 5, figsize=(50, 10))

        # Trend Plot
        axes[0].bar(self.df['Year'], self.df['Count'], color='#6baed6', edgecolor='black', linewidth=1.2)
        axes[0].plot(self.df['Year'], self.df['Trend'], color='#e34a33', linewidth=2.5)
        axes[0].fill_between(
            self.df['Year'],
            self.pred_mean - 1.96 * self.pred_std,
            self.pred_mean + 1.96 * self.pred_std,
            color='#fdd0a2', alpha=0.4
        )
        axes[0].set_xlabel('Year')
        axes[0].set_ylabel('Number of Publications')

        # Author Collaboration Network
        G = nx.Graph()
        for _, authors, _ in self.publications:
            contributors = dict.fromkeys(authors)
            G.add_nodes_from(contributors)
            G.add_edges_from(combinations(contributors, 2))

        partition = community_louvain.best_partition(G, random_state=42)
        pos = nx.spring_layout(G, k=0.15, seed=42)
        cmap = sns.color_palette('tab10', max(partition.values()) + 1)
        nx.draw(G, pos, ax=axes[1], node_size=150, node_color=[cmap[partition[n]] for n in G.nodes], edge_color='grey', with_labels=True, font_size=8)

        # Radial Plot
        theta = np.linspace(0.0, 2 * np.pi, len(self.df), endpoint=False)
        radii = self.df['Count']
        polar_slot = axes[2].get_subplotspec()
        axes[2].remove()
        ax_polar = fig.add_subplot(polar_slot, projection='polar')
        ax_polar.bar(theta, radii, width=(2*np.pi)/len(radii), color=sns.color_palette('coolwarm', len(radii)), edgecolor='black')
        ax_polar.set_theta_offset(np.pi / 2)
        ax_polar.set_theta_direction(-1)
        ax_polar.set_xticks(theta)
        ax_polar.set_xticklabels(self.df['Year'])

        # Bipartite Graph
        B = author_venue_graph((authors, venue) for _, authors, venue in self.publications)
        colors = ['salmon' if group else 'skyblue' for _, group in B.nodes(data='bipartite')]
        labels = nx.get_node_attributes(B, 'label')
        pos_bipartite = nx.spring_layout(B, k=0.2, seed=42)
        nx.draw(B, pos_bipartite, ax=axes[3], node_size=100, labels=labels, with_labels=True, font_size=8, edge_color='gray', node_color=colors)

        # Co-authorship Density Heatmap
        coauthor_matrix = nx.to_pandas_adjacency(G, nodelist=sorted(G.nodes()))
        sns.heatmap(coauthor_matrix, cmap='YlGnBu', ax=axes[4], cbar=True)
        axes[4].plot([0, len(coauthor_matrix)], [0, len(coauthor_matrix)], 'r--')

        plt.tight_layout()
        os.makedirs(output_folder, exist_ok=True)
        plt.savefig(os.path.join(output_folder, 'publication_trends.png'), dpi=300)
        plt.close()

if __name__ == "__main__":
    visualizer = PublicationTrendVisualizer('../files/pure_research_outputs.html')
    visualizer.parse_html()
    visualizer.prepare_data()
    visualizer.estimate_trend()
    visualizer.plot_trend()
    visualizer.plot_trend_and_authors()
