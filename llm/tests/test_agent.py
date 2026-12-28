from agent import retrieve_context, answer_question

def test_retrieval_finds_churn_note():
    context = retrieve_context("What is customer churn?")
    assert "Customer churn" in context

def test_retrieval_supports_arabic_question():
    context = retrieve_context("ما معنى churn وترك العملاء؟")
    assert context

def test_answer_has_expected_shape_without_tool():
    result = answer_question("Explain churn")
    assert {"answer","retrieved_context","tool_result"} <= result.keys()
    assert result["tool_result"] is None
