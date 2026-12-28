from llm.agent import retrieve_context, answer_question

def test_retrieval_finds_churn_note():
    assert "Customer churn" in retrieve_context("What is customer churn?")

def test_retrieval_supports_arabic_question():
    assert retrieve_context("ما معنى churn وترك العملاء؟")

def test_answer_has_expected_shape_without_tool():
    result = answer_question("Explain churn")
    assert {"answer", "retrieved_context", "tool_result", "tool_calls"} <= result.keys()
    assert result["tool_result"] is None
