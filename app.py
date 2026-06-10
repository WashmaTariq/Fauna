"""
Fauna — Deductive Animal Engine
Rule-based 20-questions game with tiered information-gain question selection.
"""

import os
import re
from flask import Flask, render_template, request, jsonify, session

from knowledge import CANDIDATES, QUESTIONS
from scraper import fetch_online_animal_insights
from ml import ranker  # <-- now integrated

app = Flask(__name__)
app.secret_key = "fauna-local-v2"

# ── Tier map: lower number = asked first ────────────────────────────────────
ATTR_TIER = {}
for _a in ["mammal", "bird", "reptile", "fish", "insect", "amphibian"]:
    ATTR_TIER[_a] = 1
for _a in ["big", "tiny"]:
    ATTR_TIER[_a] = 2
for _a in ["pet", "farm", "wild", "domestic"]:
    ATTR_TIER[_a] = 3
for _a in ["water", "land", "air"]:
    ATTR_TIER[_a] = 4
for _a in ["carnivore", "herbivore", "omnivore"]:
    ATTR_TIER[_a] = 5
for _a in ["fur", "feathers", "scales", "shell", "wings", "fins", "four_legs", "tail"]:
    ATTR_TIER[_a] = 6
for _a in ["predator", "venomous", "flies", "swims", "climbs", "nocturnal", "warm_blooded"]:
    ATTR_TIER[_a] = 7


class FaunaEngine:
    def __init__(self):
        self.turn = 0
        self.remaining = list(CANDIDATES.keys())
        self._safe_pool = list(CANDIDATES.keys())
        self.asked_attrs = set()
        self.history = []          # [question_text, attr, answer]
        self.confidence = "EXPLORING"
        self.guessing = False
        self.current_guess = None

    # ── Serialisation ────────────────────────────────────────────────────────

    def to_dict(self):
        return {
            "turn": self.turn,
            "remaining": self.remaining,
            "safe_pool": self._safe_pool,
            "asked_attrs": list(self.asked_attrs),
            "history": self.history,
            "confidence": self.confidence,
            "guessing": self.guessing,
            "current_guess": self.current_guess,
        }

    @classmethod
    def from_dict(cls, d):
        e = cls()
        e.turn = d.get("turn", 0)
        e.remaining = d.get("remaining", list(CANDIDATES.keys()))
        e._safe_pool = d.get("safe_pool", list(CANDIDATES.keys()))
        e.asked_attrs = set(d.get("asked_attrs", []))
        e.history = d.get("history", [])
        e.confidence = d.get("confidence", "EXPLORING")
        e.guessing = d.get("guessing", False)
        e.current_guess = d.get("current_guess", None)
        return e

    # ── Public API ───────────────────────────────────────────────────────────

    def start(self):
        self.turn = 1
        self.remaining = list(CANDIDATES.keys())
        self._safe_pool = list(CANDIDATES.keys())
        self.asked_attrs.clear()
        self.history.clear()
        self.confidence = "EXPLORING"
        self.guessing = False
        self.current_guess = None
        q, attr = self._pick_question()
        return self._format_turn(q, attr, "Starting broad — animal type narrows the field most.")

    def answer(self, user_answer):
        # ── Confirm/deny a guess ─────────────────────────────────────────────
        if self.guessing:
            return (
                self._format_success(self.current_guess)
                if user_answer == "YES"
                else self._format_failed(self.current_guess)
            )

        # ── Record answer for the last question ──────────────────────────────
        if self.history and self.history[-1][2] is None:
            _, last_attr, _ = self.history[-1]
            self.history[-1][2] = user_answer
            self.asked_attrs.add(last_attr)

            if user_answer == "YES":
                new_pool = [c for c in self.remaining if CANDIDATES[c].get(last_attr, False)]
            elif user_answer == "NO":
                new_pool = [c for c in self.remaining if not CANDIDATES[c].get(last_attr, False)]
            else:
                new_pool = self.remaining[:]   # SOMETIMES / UNKNOWN → no filter

            # Never empty the pool — a contradiction means we keep the last safe state
            if new_pool:
                self.remaining = new_pool
                self._safe_pool = new_pool[:]

        self.turn += 1
        n = len(self.remaining)
        self._update_confidence(n)

        # ── Forced guess at turn 20 ──────────────────────────────────────────
        if self.turn >= 20:
            return self._format_guess(self._best_candidate())

        # ── Single candidate: confirm before guessing ────────────────────────
        if n == 1:
            confirm_q, confirm_attr = self._pick_confirming_question()
            if confirm_q and self.turn < 15:
                return self._format_turn(
                    confirm_q,
                    confirm_attr,
                    "One candidate remains — confirming with a specific detail.",
                )
            return self._format_guess(self.remaining[0])

        # ── Normal question ──────────────────────────────────────────────────
        next_q, next_attr = self._pick_question()
        if not next_q:
            return self._format_guess(self._best_candidate())

        return self._format_turn(next_q, next_attr, self._reasoning(n))

    def submit_correction(self, correct):
        tree = self._category_tree()
        return (
            f"STATUS: SUCCESS\nFINAL_ANSWER: {correct}\n\n"
            f"DEDUCTION_PATH:\n"
            f"  1. {tree.split(' → ')[0] if ' → ' in tree else 'Initial classification'}\n"
            f"  2. Attribute elimination over {len(self.history)} questions\n"
            f"  3. User revealed correct answer: {correct}"
        )

    # ── Question selection ───────────────────────────────────────────────────

    def _pick_question(self):
        """
        Choose the question that best splits the remaining pool.
        Tier-1 (type) questions receive a large priority bonus so animal type
        is always established before features/behaviour are asked.
        """
        best_q, best_attr = None, None
        best_adj_score, best_tier = -1, 999
        n = len(self.remaining)

        for q, attr in QUESTIONS.items():
            if attr in self.asked_attrs:
                continue
            yes_n = sum(1 for c in self.remaining if CANDIDATES[c].get(attr, False))
            no_n = n - yes_n
            if yes_n == 0 or no_n == 0:
                continue  # can't split → useless question

            raw_score = min(yes_n, no_n)
            tier = ATTR_TIER.get(attr, 8)

            # Tier-1 questions always beat all other tiers (boost by pool size)
            adj_score = raw_score + (n * 10 if tier == 1 else 0)

            if adj_score > best_adj_score or (
                adj_score == best_adj_score and tier < best_tier
            ):
                best_adj_score, best_tier = adj_score, tier
                best_q, best_attr = q, attr

        if best_q:
            return best_q, best_attr

        # Fallback 1: distinguish the final 2 by finding any differing attribute
        if len(self.remaining) == 2:
            c1, c2 = self.remaining[0], self.remaining[1]
            for q, attr in sorted(
                QUESTIONS.items(), key=lambda kv: ATTR_TIER.get(kv[1], 8)
            ):
                if attr in self.asked_attrs:
                    continue
                if CANDIDATES[c1].get(attr, False) != CANDIDATES[c2].get(attr, False):
                    return q, attr

        # Fallback 2: any unasked question that ACTUALLY splits the pool
        for q, attr in sorted(
            QUESTIONS.items(), key=lambda kv: ATTR_TIER.get(kv[1], 8)
        ):
            if attr in self.asked_attrs:
                continue
            yes_n = sum(1 for c in self.remaining if CANDIDATES[c].get(attr, False))
            no_n = len(self.remaining) - yes_n
            if yes_n > 0 and no_n > 0:
                return q, attr

        return None, None

    def _pick_confirming_question(self):
        """
        When exactly one candidate remains, ask a question whose answer
        for that candidate is TRUE (so the user should say YES if we're right).
        """
        animal = self.remaining[0]
        attrs = CANDIDATES[animal]

        for q, attr in sorted(
            QUESTIONS.items(), key=lambda kv: ATTR_TIER.get(kv[1], 8)
        ):
            if attr in self.asked_attrs:
                continue
            if attrs.get(attr, False):  # only ask if the answer SHOULD be YES
                return q, attr

        return None, None

    # ── ML-integrated helpers ────────────────────────────────────────────────

    def _best_candidate(self):
        """Return the most likely candidate from the remaining pool."""
        if len(self.remaining) == 1:
            return self.remaining[0]
        yes_attrs = [attr for _, attr, ans in self.history if ans == "YES"]
        if not yes_attrs:
            return self.remaining[0]
        ranked = ranker.rank_by_attributes(self.remaining, yes_attrs)
        return ranked[0][0] if ranked else self.remaining[0]

    def _update_confidence(self, n):
        if n == 1:
            self.confidence = "RESOLVED"
        elif n <= 3:
            self.confidence = "CERTAIN"
        elif n <= 8:
            self.confidence = "CONVERGING"
        elif n <= 20:
            self.confidence = "NARROWING"
        else:
            self.confidence = "EXPLORING"

    def _category_tree(self):
        parts = []
        for _, attr, ans in self.history:
            if ans == "YES":
                parts.append(attr.replace("_", " ").title())
            elif ans == "NO":
                parts.append(f"Not {attr.replace('_', ' ').title()}")
        return " → ".join(parts) if parts else "Analysing…"

    def _hypotheses(self):
        """Use ML ranker when we have useful history, otherwise fall back."""
        if not self.history or len(self.remaining) <= 3:
            hyps = [c.title() for c in self.remaining[:3]]
        else:
            yes_attrs = [attr for _, attr, ans in self.history if ans == "YES"]
            if yes_attrs:
                ranked = ranker.rank_by_attributes(self.remaining, yes_attrs)
                hyps = [c.title() for c, _ in ranked[:3]]
            else:
                hyps = [c.title() for c in self.remaining[:3]]
        while len(hyps) < 3:
            hyps.append("")
        return hyps

    def _reasoning(self, n):
        if n == 2:
            return "Two candidates remain — one question will decide it."
        elif n == 3:
            return "Three possibilities left."
        elif n <= 5:
            return f"{n} candidates remain. Specific questions now."
        elif n <= 12:
            return f"{n} candidates. Closing in."
        elif n <= 20:
            return "Narrowing the category."
        else:
            return "Wide field — splitting by animal type."

    # ── Formatters ───────────────────────────────────────────────────────────

    def _format_turn(self, question, attr, reasoning):
        self.history.append([question, attr, None])
        hyps = self._hypotheses()
        tree = self._category_tree()
        return (
            f"STATUS: ACTIVE\nTURN: {self.turn}/20\nCONFIDENCE: {self.confidence}\n\n"
            f"CATEGORY_TREE:\n{tree}\n\n"
            f"TOP_HYPOTHESES:\n  1. {hyps[0]}\n  2. {hyps[1]}\n  3. {hyps[2]}\n\n"
            f"QUESTION: {question}\nREASONING: {reasoning}"
        )

    def _format_guess(self, guess):
        self.guessing = True
        self.current_guess = guess
        confirmed = [a.replace("_", " ") for _, a, ans in self.history if ans == "YES"]
        desc = ", ".join(confirmed[:4]) if confirmed else "deduced from your answers"
        return (
            f"STATUS: GUESSING\nTURN: {self.turn}/20\nCONFIDENCE: RESOLVED\n\n"
            f"CATEGORY_TREE:\n{self._category_tree()}\n\n"
            f"TOP_HYPOTHESES:\n  1. {guess.title()} — {desc}\n  2. \n  3. \n\n"
            f"GUESS: {guess}\n"
            f"QUESTION: Is it a {guess}?\n"
            f"REASONING: All evidence points here."
        )

    def _format_success(self, guess):
        self.guessing = False
        tree = self._category_tree()
        first = tree.split(" → ")[0] if " → " in tree else "Initial classification"
        return (
            f"STATUS: SUCCESS\nFINAL_ANSWER: {guess}\n\n"
            f"DEDUCTION_PATH:\n"
            f"  1. {first}\n"
            f"  2. Eliminated candidates over {len(self.history)} questions\n"
            f"  3. Narrowed to single candidate\n"
            f"  4. Confirmed by you"
        )

    def _format_failed(self, guess):
        self.guessing = False
        return f"STATUS: FAILED\nMY_GUESS: {guess}\n\nQUESTION: What was the correct answer?"


# ── Utilities ─────────────────────────────────────────────────────────────────

def normalize_answer(answer_text):
    c = (answer_text or "").strip().lower()
    if c in {"yes", "y", "true", "sure", "yep", "yeah", "of course", "correct"}:
        return "YES"
    if c in {"no", "n", "false", "nope", "nah", "wrong", "incorrect"}:
        return "NO"
    if c in {"sometimes", "maybe", "kind of", "sort of", "often", "partially"}:
        return "SOMETIMES"
    return "UNKNOWN"


def append_online_insights(parsed):
    if parsed.get("success"):
        final = parsed.get("final_answer") or parsed.get("guess")
        if final:
            summary = fetch_online_animal_insights(final)
            if summary:
                parsed["summary"] = summary
    return parsed


def parse_response(text):
    r = {
        "raw": text,
        "status": "ACTIVE",
        "turn": 0,
        "confidence": "EXPLORING",
        "category_tree": "",
        "hypotheses": [],
        "question": "",
        "question_full": "",
        "guess": "",
        "reasoning": "",
        "final_answer": "",
        "my_guess": "",
        "game_over": False,
        "success": False,
        "failed": False,
    }
    m = re.search(r"STATUS:\s*(\w+)", text)
    if m:
        r["status"] = m.group(1)
        r["game_over"] = r["status"] in ("SUCCESS", "FAILED")
        r["success"] = r["status"] == "SUCCESS"
        r["failed"] = r["status"] == "FAILED"
    m = re.search(r"TURN:\s*(\d+)/20", text)
    r["turn"] = int(m.group(1)) if m else 0
    m = re.search(r"CONFIDENCE:\s*(\w+)", text)
    r["confidence"] = m.group(1) if m else "EXPLORING"
    m = re.search(
        r"CATEGORY_TREE:\s*(.*?)(?=TOP_HYPOTHESES:|$)", text, re.DOTALL
    )
    if m:
        r["category_tree"] = m.group(1).strip()
    hyp = re.search(
        r"TOP_HYPOTHESES:(.*?)(?=QUESTION:|GUESS:|$)", text, re.DOTALL
    )
    if hyp:
        lines = re.findall(
            r"\d+\.\s*(.*?)(?=\n\s*\d+\.|\Z)", hyp.group(1), re.DOTALL
        )
        r["hypotheses"] = [h.strip() for h in lines if h.strip()]
    m = re.search(r"QUESTION:\s*(.*?)(?=REASONING:|$)", text, re.DOTALL)
    if m:
        q = m.group(1).strip()
        r["question_full"] = q
        r["question"] = q
    m = re.search(r"GUESS:\s*(.*?)(?=QUESTION:|$)", text, re.DOTALL)
    if m:
        r["guess"] = m.group(1).strip()
    m = re.search(r"REASONING:\s*(.*?)(?=\n\n|\Z)", text, re.DOTALL)
    if m:
        r["reasoning"] = m.group(1).strip()
    m = re.search(r"FINAL_ANSWER:\s*(.*?)(?=\n|$)", text)
    if m:
        r["final_answer"] = m.group(1).strip()
    m = re.search(r"MY_GUESS:\s*(.*?)(?=\n|$)", text)
    if m:
        r["my_guess"] = m.group(1).strip()
    return r


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/start", methods=["POST"])
def start_game():
    engine = FaunaEngine()
    text = engine.start()
    session["engine"] = engine.to_dict()
    return jsonify(parse_response(text))


@app.route("/api/answer", methods=["POST"])
def answer():
    data = request.get_json()
    user_answer = normalize_answer(data.get("answer", ""))
    engine = FaunaEngine.from_dict(session["engine"])
    text = engine.answer(user_answer)
    session["engine"] = engine.to_dict()
    return jsonify(append_online_insights(parse_response(text)))


@app.route("/api/correct", methods=["POST"])
def correct_answer():
    data = request.get_json()
    correct = data.get("correct", "unknown")
    engine = FaunaEngine.from_dict(session["engine"])
    text = engine.submit_correction(correct)
    session["engine"] = engine.to_dict()
    # FAST REVEAL: skip slow web-scraping here; frontend loads summary async
    return jsonify(parse_response(text))


@app.route("/api/summary", methods=["POST"])
def fetch_summary():
    """Async endpoint for loading animal summaries after the reveal."""
    data = request.get_json()
    animal = data.get("animal", "")
    summary = fetch_online_animal_insights(animal)
    return jsonify({"summary": summary or "No additional information available."})


@app.route("/api/reset", methods=["POST"])
def reset_game():
    session.clear()
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(debug=True, port=5000, use_reloader=False)