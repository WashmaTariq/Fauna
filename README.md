# 🐾 Fauna — Animal Deduction Engine

*A rule-based 20 Questions game with machine learning enhancement*

Fauna is an intelligent web-based animal deduction game inspired by the classic **20 Questions** concept. The user thinks of an animal, and the system tries to identify it by asking a series of **Yes / No / Sometimes / Unknown** questions.

Unlike a traditional fixed decision tree, Fauna dynamically selects the most informative question at every turn using an information-gain heuristic. The project combines rule-based reasoning, machine learning, and live web data.

---

## ✨ Features

- 🧠 Dynamic question selection using information gain
- 🎯 Tier-based attribute prioritization
- 🤖 TF-IDF based machine learning candidate ranking
- 📚 Knowledge base of 85 animals
- ❓ Yes / No / Sometimes / Unknown response support
- 🛡️ Pool safety mechanism for contradictory answers
- 🌐 Wikipedia integration for animal summaries
- 📈 Confidence tracking throughout the deduction process
- 📱 Responsive single-page web interface
- ⚡ Fast Flask backend with session-based state management

---

## 🏗️ System Architecture

```text
                 User
                   |
                   v
      HTML / CSS / JavaScript Frontend
                   |
              Flask API Routes
                   |
             FaunaEngine (app.py)
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
 knowledge.py     ml.py    scraper.py
       |           |           |
  Animal Data    TF-IDF    Wikipedia API
```

---

## 💻 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3 |
| Framework | Flask |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Machine Learning | Scikit-learn |
| Data Processing | NumPy |
| Web Scraping | Requests, BeautifulSoup |
| State Management | Flask Sessions |

---

## 📁 Project Structure

```text
Fauna/
├── templates/
│   └── index.html
├── .gitignore
├── app.py
├── knowledge.py
├── ml.py
├── requirements.txt
├── scraper.py
└── README.md
```

> Note: `__pycache__/` and `.vscode/` are excluded here since they shouldn't be committed — add them to `.gitignore` if not already there.

---

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/your-username/fauna.git

# Navigate into the project
cd fauna

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

---

## 🎮 How to Play

1. Think of an animal.
2. Click **Begin Deduction**.
3. Answer each question: Yes, No, Sometimes, or Unknown.
4. The engine narrows the candidate pool after every answer.
5. Once confident, Fauna makes its guess.
6. If it's wrong, reveal the correct animal and view its info.

---

## 🧠 How It Works

### 1. Start
The engine begins with all 85 animals in its knowledge base as candidates.

### 2. Question Selection
Fauna evaluates every available question and asks the one with the greatest information gain — rather than following a fixed order.

Example questions:
- Is it a mammal?
- Does it have fur?
- Is it a pet?
- Does it live in water?
- Does it have wings?

### 3. Candidate Filtering
Each answer removes impossible animals from the pool:

```text
85 Animals
   -> 34 Mammals
       -> 18 Furry Animals
           -> 6 Pets: Dog, Cat, Rabbit, Hamster, Fox, Wolf
```

### 4. Machine Learning Ranking
Once rule-based filtering narrows the pool, TF-IDF ranks the remaining animals by how closely they match confirmed attributes:

```text
Top Hypotheses
1. Dog
2. Cat
3. Wolf
```

### 5. Final Guess
Once confidence is high enough — or after 20 turns — the engine commits to its best guess.

---

## ⚙️ Core Algorithms

### Information Gain
Every candidate question is scored by how evenly it splits the remaining pool:

```text
Score = min(YES count, NO count)
```

Balanced questions eliminate the most possibilities regardless of the answer.

### Tier-Based Priority

| Tier | Category |
|---|---|
| 1 | Animal Type |
| 2 | Size |
| 3 | Lifestyle |
| 4 | Habitat |
| 5 | Diet |
| 6 | Physical Features |
| 7 | Behaviour |

This ensures broad classification happens before detailed questions.

### Pool Safety Mechanism
If contradictory answers would eliminate every remaining animal, the engine restores the last valid candidate pool instead of crashing.

### Machine Learning Enhancement
TF-IDF vectorization (Scikit-learn) ranks candidate animals by confirmed attributes. ML improves the ordering of final hypotheses — it does not replace the rule-based deduction engine.

---

## 📚 Knowledge Base

- 85 animals
- 30+ binary attributes
- 31 question mappings
- Categories: mammals, birds, fish, reptiles, amphibians, invertebrates

Each animal is represented as a binary feature vector.

---

## 🌐 API Routes

| Route | Method | Description |
|---|---|---|
| `/` | GET | Loads the main page |
| `/api/start` | POST | Starts a new game |
| `/api/answer` | POST | Processes user answers |
| `/api/correct` | POST | Reveals the correct animal |
| `/api/summary` | POST | Retrieves Wikipedia summary |
| `/api/reset` | POST | Resets the current session |

---

## 📊 Example Gameplay

```text
Think of an animal

Is it a mammal?          -> Yes
Does it have fur?        -> Yes
Is it kept as a pet?     -> Yes
Does it bark?            -> Yes

🐶 Is it a Dog?
```

---

## 🔮 Future Improvements

- Larger animal database
- Automatic learning from corrections
- Multiplayer mode
- Difficulty levels
- User profiles
- Image-based hints
- More educational content

---

## 👥 Authors

**Washma Tariq** · **Eman Ishtiaq** · **Malaika Baqi**
Department of Computer Science — Session 2026

---

## 📄 License

Developed as an academic project for educational purposes.

---

⭐ If you found this project interesting, consider giving it a star!