import streamlit as st
from pathlib import Path
from policy_helpdesk.pipeline import PolicyHelpdesk
from policy_helpdesk.ingest import load_documents

st.set_page_config(page_title="Campus Policy Helpdesk", page_icon="🎓", layout="wide")
st.title("🎓 Campus Policy Helpdesk")
st.caption("A multi-agent RAG assistant for campus policies — evidence first, human review when needed.")

BASE = Path(__file__).parent
DOCS_DIR = BASE / "data" / "documents"

@st.cache_resource
def build_system():
    docs = load_documents(DOCS_DIR)
    return PolicyHelpdesk(docs)

system = build_system()

with st.sidebar:
    st.header("About this demo")
    st.write("Three collaborating agents: Query Agent → Policy Agent → Review Agent.")
    st.write("Answers are grounded in the included sample handbook and circulars.")
    st.divider()
    st.subheader("Try these test questions")
    examples = [
        "What is the minimum attendance required to be eligible for exams?",
        "Can I borrow reference books from the library?",
        "What is the scholarship application deadline?",
        "The latest circular says attendance is 70%, but the handbook says 75%. Which applies?",
        "Can I get a scholarship if my family income is ₹9 lakh?",
    ]
    for q in examples:
        if st.button(q, use_container_width=True):
            st.session_state["question"] = q

question = st.text_area("Ask a campus policy question", key="question", height=90,
                        placeholder="e.g. What is the attendance requirement?")
col1, col2 = st.columns([1, 5])
with col1:
    ask = st.button("Ask helpdesk", type="primary", use_container_width=True)
with col2:
    st.caption("Use the sample questions to demonstrate citations, conflicting sources, and escalation.")

if ask and question.strip():
    result = system.run(question.strip())
    st.session_state["last_result"] = result

if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    st.subheader("Answer")
    if result["status"] == "needs_review":
        st.warning(result["answer"])
    else:
        st.success(result["answer"])
    if result["citations"]:
        st.markdown("**Evidence**")
        for c in result["citations"]:
            st.markdown(f"- **{c['document']}**, {c['locator']}: {c['quote']}")
    else:
        st.info("No supporting passages were retrieved.")

    st.subheader("Agent activity")
    for step in result["trace"]:
        with st.expander(f"{step['agent']} — {step['status']}", expanded=True):
            st.write(step["message"])

    st.subheader("Human review")
    st.write("The reviewer can approve the answer, correct it, or escalate it.")
    default = result["answer"]
    edited = st.text_area("Reviewer note / corrected response", value=default, key="review_edit")
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("Approve response"):
            st.session_state["review_outcome"] = ("Approved", edited)
    with c2:
        if st.button("Save correction"):
            st.session_state["review_outcome"] = ("Corrected by reviewer", edited)
    with c3:
        if st.button("Escalate to policy office"):
            st.session_state["review_outcome"] = ("Escalated", "Sent to the policy office for authoritative clarification. " + edited)
    if "review_outcome" in st.session_state:
        label, text = st.session_state["review_outcome"]
        st.success(f"Review outcome: {label}")
        st.write(text)

st.divider()
st.caption("Demo data is fictional and intended for academic demonstration only. Always verify real policies with the institution.")
