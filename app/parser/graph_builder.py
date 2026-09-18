import networkx as nx
from typing import Dict, List, Any, Set
from pathlib import Path
from .obsidian_loader import ObsidianNote, ObsidianVaultLoader

class KnowledgeGraphBuilder:
    def __init__(self):
        self.graph = nx.DiGraph()

    def build_graph(self, vault_loader: ObsidianVaultLoader) -> nx.DiGraph:
        """Constructs a NetworkX directed graph from parsed notes and their links."""
        self.graph.clear()
        notes = vault_loader.notes
        name_to_rel = vault_loader.name_to_relpath

        # 1. Add all nodes
        for rel_path, note in notes.items():
            parts = Path(rel_path).parts
            category = note.frontmatter.get("category") or (parts[0] if len(parts) > 1 else "General")

            self.graph.add_node(
                rel_path,
                id=rel_path,
                title=note.title,
                category=category,
                tags=note.tags,
                frontmatter=note.frontmatter,
                outgoing_count=len(note.outgoing_links),
                backlinks_count=len(note.backlinks)
            )

        # 2. Add edges from wikilinks
        for rel_path, note in notes.items():
            for target_raw in note.outgoing_links:
                target_clean = target_raw.split("#")[0].strip().lower()
                target_rel = name_to_rel.get(target_clean)
                if target_rel and target_rel in notes:
                    self.graph.add_edge(
                        rel_path,
                        target_rel,
                        type="wikilink",
                        label="links_to"
                    )

        return self.graph

    def get_connected_notes(self, start_nodes: List[str], depth: int = 1) -> Set[str]:
        """Returns set of note paths connected to the start nodes within the given hop depth."""
        connected: Set[str] = set(start_nodes)
        
        for _ in range(depth):
            new_nodes: Set[str] = set()
            for node in connected:
                if self.graph.has_node(node):
                    # Outgoing neighbors
                    for succ in self.graph.successors(node):
                        new_nodes.add(succ)
                    # Incoming neighbors (backlinks)
                    for pred in self.graph.predecessors(node):
                        new_nodes.add(pred)
            connected.update(new_nodes)

        return connected

    def export_d3_graph(self) -> Dict[str, Any]:
        """Exports graph data formatted for D3.js or HTML5 Canvas Force Graph visualization."""
        nodes_list = []
        links_list = []

        # Color palette by folder category
        categories = sorted(list(set(d.get("category", "General") for _, d in self.graph.nodes(data=True))))
        category_colors = {
            "Jubilee": "#F59E0B",               # Amber / Gold
            "Dignitaries": "#EC4899",           # Pink / Rose
            "Flagship_Projects": "#10B981",     # Emerald Green
            "Institution": "#06B6D4",           # Cyan
            "Administration": "#8B5CF6",        # Purple
            "History": "#3B82F6",               # Blue
            "Departments": "#14B8A6",           # Teal
            "Campus_and_Venues": "#6366F1",     # Indigo
            "IEDC_Summit_2026": "#8B5CF6",      # Purple / Violet
            "Competitions_and_Registration": "#F97316", # Orange
            "FAQs_and_Rules": "#64748B",        # Slate
            "General": "#6B7280"                # Gray
        }

        # Calculate degree for node sizing
        for node_id, data in self.graph.nodes(data=True):
            in_deg = self.graph.in_degree(node_id)
            out_deg = self.graph.out_degree(node_id)
            total_deg = in_deg + out_deg
            cat = data.get("category", "General")
            color = category_colors.get(cat, "#3B82F6")

            nodes_list.append({
                "id": node_id,
                "label": data.get("title", node_id),
                "category": cat,
                "color": color,
                "val": max(6, min(24, 6 + total_deg * 2.5)), # size scaled by connections
                "inDegree": in_deg,
                "outDegree": out_deg,
                "tags": data.get("tags", [])
            })

        for u, v, data in self.graph.edges(data=True):
            links_list.append({
                "source": u,
                "target": v,
                "type": data.get("type", "wikilink")
            })

        return {
            "nodes": nodes_list,
            "links": links_list,
            "stats": {
                "total_nodes": self.graph.number_of_nodes(),
                "total_links": self.graph.number_of_edges(),
                "categories": categories
            }
        }
