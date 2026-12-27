"""Adapter for the Portuguese IDD3 rules and NLTK dependency graphs."""


def _relations(graph):
    import idd3

    # NLTK indexes nodes by address, not insertion order. IDD3 indexes a list
    # and mutates it while removing punctuation. Build fresh nodes and children.
    if set(graph.nodes) != set(range(len(graph.nodes))) or not graph.nodes:
        raise ValueError("Invalid IDD3 dependency root or address")
    relations = []
    for i in range(len(graph.nodes)):
        node = dict(graph.nodes[i], deps=[])
        if node["address"] != i:
            raise ValueError("Invalid IDD3 dependency address")
        if i == 0:
            node["rel"] = "TOP"
        elif node["head"] not in graph.nodes or node["head"] == i:
            raise ValueError("Invalid IDD3 head address")
        elif node["head"] == 0:
            node["rel"] = "ROOT"
        relations.append(idd3.Relation(**node))
    for rel in relations[1:]:
        relations[rel.head].deps.append(rel.address)
    if relations[0].head is not None or len(relations[0].deps) != 1:
        raise ValueError("Expected one dependency root")
    pending = [0]
    reached = 0
    while pending:
        current = pending.pop()
        pending.extend(relations[current].deps)
        reached += 1
    if reached != len(relations):
        raise ValueError("Disconnected IDD3 dependency tree")
    return relations


def proposition_counts(text, pool):
    """Pair propositions with words per revised sentence. Propagate failures."""
    engine = pool.idd3_engine()
    graphs = pool.dep_trees(text)
    sentences = pool.tagged_words_in_sents(text)
    if len(graphs) != len(sentences):
        raise ValueError("Mismatched sentence and dependency counts")
    counts = []
    for graph, sentence in zip(graphs, sentences):
        engine.analyze(_relations(graph))
        counts.append((len(engine.props), len(sentence)))
    return counts
