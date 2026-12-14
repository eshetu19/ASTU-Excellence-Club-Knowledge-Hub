from llama_index.core.schema import TextNode, NodeWithScore

from ai_engine.retrieval.filters import filter_approved_nodes


def make_node(metadata):
    return NodeWithScore(
        node=TextNode(
            text="ASTU Excellence Club information",
            metadata=metadata,
        ),
        score=0.8,
    )


nodes = [
    make_node({"review_status": "approved"}),
    make_node({"review_status": "pending"}),
    make_node({"review_status": "rejected"}),
    make_node({}),
    make_node({"review_status": "approved", "document_id": 12}),
    make_node({"review_status": "approved", "visibility": "private"}),
]

approved_nodes = filter_approved_nodes(nodes)

print("Input nodes:", len(nodes))
print("Approved nodes:", len(approved_nodes))

for node in approved_nodes:
    print(node.metadata)