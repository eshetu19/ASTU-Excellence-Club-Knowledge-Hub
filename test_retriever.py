
from unittest.mock import MagicMock, patch

from llama_index.core.schema import TextNode, NodeWithScore

from ai_engine.retrieval.retriever import retrieve_approved_nodes


def nodes(approved, pending=0):
    return [
        NodeWithScore(
            node=TextNode(
                text="ASTU Club information",
                metadata={"review_status": status},
            ),
            score=0.9,
        )
        for status in ["approved"] * approved + ["pending"] * pending
    ]


# TEST 1: Enough approved nodes immediately
with patch("ai_engine.retrieval.retriever.create_retriever") as mock:
    mock.return_value.retrieve.return_value = nodes(5, 2)

    result = retrieve_approved_nodes(MagicMock(), "ASTU", approved_top_k=5)

    assert len(result) == 5
    assert mock.call_count == 1


# TEST 2: Retry and find enough approved nodes
first = MagicMock()
second = MagicMock()

first.retrieve.return_value = nodes(2, 3)
second.retrieve.return_value = nodes(5, 5)

with patch("ai_engine.retrieval.retriever.create_retriever") as mock:
    mock.side_effect = [first, second]

    result = retrieve_approved_nodes(MagicMock(), "ASTU", approved_top_k=5)

    assert len(result) == 5
    assert mock.call_count == 2


# TEST 3: Index has fewer approved nodes than requested
first = MagicMock()
second = MagicMock()

first.retrieve.return_value = nodes(3, 2)
second.retrieve.return_value = nodes(3, 2)

with patch("ai_engine.retrieval.retriever.create_retriever") as mock:
    mock.side_effect = [first, second]

    result = retrieve_approved_nodes(MagicMock(), "ASTU", approved_top_k=5)

    assert len(result) == 3
    assert mock.call_count == 2


# TEST 4: Stop at maximum retrieval limit
retrievers = [MagicMock() for _ in range(3)]

retrievers[0].retrieve.return_value = nodes(2, 3)    # 5 candidates
retrievers[1].retrieve.return_value = nodes(2, 8)    # 10 candidates
retrievers[2].retrieve.return_value = nodes(2, 18)   # 20 candidates

with patch("ai_engine.retrieval.retriever.create_retriever") as mock:
    mock.side_effect = retrievers

    result = retrieve_approved_nodes(
        MagicMock(),
        "ASTU",
        approved_top_k=5,
        max_similarity_top_k=20,
    )

    assert len(result) == 2
    assert mock.call_count == 3
    assert mock.call_args_list[-1].kwargs["similarity_top_k"] == 20


# TEST 5: Zero approved_top_k
try:
    retrieve_approved_nodes(MagicMock(), "ASTU", approved_top_k=0)
    raise AssertionError("Expected ValueError")
except ValueError:
    pass


# TEST 6: Boolean approved_top_k
try:
    retrieve_approved_nodes(MagicMock(), "ASTU", approved_top_k=True)
    raise AssertionError("Expected TypeError")
except TypeError:
    pass


# TEST 7: Maximum limit smaller than requested count
try:
    retrieve_approved_nodes(
        MagicMock(), "ASTU",
        approved_top_k=10,
        max_similarity_top_k=5,
    )
    raise AssertionError("Expected ValueError")
except ValueError:
    pass


# TEST 8: Empty query
try:
    retrieve_approved_nodes(MagicMock(), "   ", approved_top_k=5)
    raise AssertionError("Expected ValueError")
except ValueError:
    pass


print("All 8 tests passed.")
