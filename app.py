import json
import random
import streamlit as st
from pl900_cards import CARDS
from pl900_mcq_bank_2026 import QUESTIONS
from pl900_notes_2026 import NOTES

st.set_page_config(page_title="PL-900 Revision Hub", page_icon="📘", layout="wide")
st.title("PL-900 Complete Revision Hub")
st.caption("Independent PL-900 study aid | Original practice content | Objectives dated 18 December 2026")

if "learnt" not in st.session_state:
    st.session_state.learnt = {}
if "tests" not in st.session_state:
    st.session_state.tests = []
if "card_pos" not in st.session_state:
    st.session_state.card_pos = 0
if "revealed" not in st.session_state:
    st.session_state.revealed = False
if "card_topic_previous" not in st.session_state:
    st.session_state.card_topic_previous = None
if "quiz" not in st.session_state:
    st.session_state.quiz = None

notes_tab, cards_tab, quiz_tab, progress_tab = st.tabs(["Study notes", "Flashcards", "Multiple choice", "Progress"])

with notes_tab:
    topic = st.selectbox("Choose a subject", list(CARDS), key="notes_topic")
    st.text(NOTES[topic])
    with st.expander("Concept checklist"):
        for name, _, _ in CARDS[topic]:
            st.write("• " + name)

with cards_tab:
    topic = st.selectbox("Flashcard topic", list(CARDS), key="cards_topic")
    if topic != st.session_state.card_topic_previous:
        st.session_state.card_topic_previous = topic
        st.session_state.card_pos = 0
        st.session_state.revealed = False
    cards = CARDS[topic]
    idx = st.session_state.card_pos % len(cards)
    name, question, answer = cards[idx]
    st.subheader(f"Card {idx + 1} of {len(cards)}")
    st.info(question)
    if st.session_state.revealed:
        st.success(answer)
    else:
        st.caption("Answer hidden")
    def move_card(step):
        st.session_state.card_pos = (st.session_state.card_pos + step) % len(cards)
        st.session_state.revealed = False
    c1, c2, c3, c4 = st.columns(4)
    if c1.button("Previous", key="prev", use_container_width=True):
        move_card(-1); st.rerun()
    if c2.button("Reveal / hide", key="reveal", use_container_width=True):
        st.session_state.revealed = not st.session_state.revealed; st.rerun()
    if c3.button("Next", key="next_card", use_container_width=True):
        move_card(1); st.rerun()
    if c4.button("Random", key="random_card", use_container_width=True):
        st.session_state.card_pos = random.randrange(len(cards)); st.session_state.revealed = False; st.rerun()
    c5, c6 = st.columns(2)
    if c5.button("Learnt", use_container_width=True):
        st.session_state.learnt[topic + "::" + name] = True
        move_card(1); st.rerun()
    if c6.button("Review again", use_container_width=True):
        st.session_state.learnt[topic + "::" + name] = False
        move_card(1); st.rerun()

with quiz_tab:
    with st.form("quiz_settings"):
        mode = st.selectbox("Mode", ["Practice (instant feedback)", "Mock exam (results at end)"])
        topic = st.selectbox("Topic", ["All topics"] + list(CARDS))
        count = st.selectbox("Number of questions", [5, 10, 15, 25, 34, 50, 100, 166], index=2)
        start = st.form_submit_button("Start test", type="primary")
    if start:
        pool = [q for q in QUESTIONS if topic == "All topics" or q[0] == topic]
        random.shuffle(pool)
        session = pool[:min(count, len(pool))]
        st.session_state.quiz = {"questions": session, "mode": mode, "pos": 0, "results": [], "answer": None,
                                 "orders": [random.sample(range(4), 4) for _ in session], "finished": False}
    quiz = st.session_state.quiz
    if quiz:
        if quiz["finished"]:
            score = sum(result["success"] for result in quiz["results"])
            total = len(quiz["results"])
            st.subheader(f"Result: {score}/{total} ({round(100 * score / total) if total else 0}%)")
            st.caption("This practice percentage is not an official exam score.")
            for i, result in enumerate(quiz["results"], 1):
                with st.expander(f"{i}. {'Correct' if result['success'] else 'Incorrect'}: {result['question']}"):
                    st.write("Your answer: " + ", ".join(result["choices"][j] for j in sorted(result["selected"])))
                    st.write("Correct answer: " + ", ".join(result["choices"][j] for j in sorted(result["correct"])))
                    st.write(result["explanation"])
            if st.button("Start another test"):
                st.session_state.quiz = None; st.rerun()
        else:
            pos = quiz["pos"]
            topic, question, choices, correct, explanation = quiz["questions"][pos]
            order = quiz["orders"][pos]
            st.subheader(f"Question {pos + 1}/{len(quiz['questions'])} | {topic}")
            st.write(question)
            st.caption("Select ONE" if len(correct) == 1 else f"Select {len(correct)}")
            if quiz["answer"] is None:
                with st.form(f"question_{pos}"):
                    if len(correct) == 1:
                        selected_display = st.radio("Choose your answer", list(range(4)), format_func=lambda j: "ABCD"[j] + ". " + choices[order[j]], index=None)
                        selected = set() if selected_display is None else {order[selected_display]}
                    else:
                        selected = set()
                        for j in range(4):
                            if st.checkbox("ABCD"[j] + ". " + choices[order[j]], key=f"q{pos}_{j}"):
                                selected.add(order[j])
                    submit = st.form_submit_button("Check answer" if quiz["mode"].startswith("Practice") else "Save answer")
                if submit:
                    if not selected:
                        st.warning("Choose at least one answer.")
                    else:
                        quiz["answer"] = sorted(selected)
                        quiz["results"].append({"question": question, "choices": choices, "selected": sorted(selected),
                                                "correct": correct, "explanation": explanation, "success": set(selected) == set(correct)})
                        st.rerun()
            else:
                if quiz["mode"].startswith("Practice"):
                    result = quiz["results"][-1]
                    if result["success"]:
                        st.success("CORRECT. " + explanation)
                    else:
                        st.error("INCORRECT. " + explanation)
                        st.write("Correct answer: " + ", ".join(choices[j] for j in correct))
                else:
                    st.info("Answer saved. Feedback will appear after the final question.")
                if st.button("Next question" if pos + 1 < len(quiz["questions"]) else "View results", type="primary"):
                    quiz["pos"] += 1
                    quiz["answer"] = None
                    if quiz["pos"] >= len(quiz["questions"]):
                        quiz["finished"] = True
                        score = sum(r["success"] for r in quiz["results"])
                        total = len(quiz["results"])
                        st.session_state.tests.append({"score": score, "total": total, "percent": round(score * 100 / total) if total else 0})
                        st.session_state.tests = st.session_state.tests[-100:]
                    st.rerun()
    else:
        st.info("Choose your settings and select Start test.")

with progress_tab:
    st.caption("Progress is kept in this browser session, not permanently saved. Download a copy before closing the session.")
    st.subheader("Flashcards")
    for topic, cards in CARDS.items():
        learnt = sum(st.session_state.learnt.get(topic + "::" + name) is True for name, _, _ in cards)
        st.write(f"{topic}: {learnt}/{len(cards)} learnt")
    st.subheader("Recent tests")
    if st.session_state.tests:
        for test in st.session_state.tests[-10:][::-1]:
            st.write(f"{test['score']}/{test['total']} ({test['percent']}%)")
    else:
        st.write("No completed tests yet.")
    snapshot = json.dumps({"cards": st.session_state.learnt, "tests": st.session_state.tests}, indent=2)
    st.download_button("Download progress (JSON)", snapshot, file_name="pl900_progress.json", mime="application/json")
    uploaded = st.file_uploader("Restore previously downloaded progress (JSON)", type="json")
    if uploaded and st.button("Restore progress"):
        try:
            data = json.load(uploaded)
            if not isinstance(data, dict) or not isinstance(data.get("cards"), dict) or not isinstance(data.get("tests"), list):
                raise ValueError("Invalid progress format")
            st.session_state.learnt = {str(k): v for k, v in data["cards"].items() if isinstance(v, bool)}
            st.session_state.tests = [x for x in data["tests"] if isinstance(x, dict) and all(k in x for k in ("score", "total", "percent"))][-100:]
            st.success("Progress restored.")
            st.rerun()
        except (ValueError, UnicodeError, json.JSONDecodeError):
            st.error("Could not read this progress file.")

st.divider()
st.caption("Independent learning aid, not official Microsoft exam questions. Use Microsoft Learn and the official practice assessment alongside this guide.")
