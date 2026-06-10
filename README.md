🐾 Fauna — Animal Deduction Engine
A web-based 20 Questions style deductive reasoning game. Think of any animal, and Fauna will deduce it in 20 questions or less using rule-based logic, machine learning ranking, and live Wikipedia data.
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.0%2B-black)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4%2B-orange)
---
📋 Table of Contents
Features
Tech Stack
Project Structure
Installation
Running the Project
How to Play
API Endpoints
Architecture
Contributing
License
---
✨ Features
🎯 Intelligent Deduction — Rule-based engine with information-gain heuristics narrows 85 animals in ≤ 20 questions
🤖 ML Enhancement — TF-IDF + KMeans clustering for smart candidate ranking
🌐 Live Data — Fetches Wikipedia summaries and Google snippets for revealed animals
🎨 Beautiful UI — Pastel game-inspired design with animations and responsive layout
⚡ Async Loading — Instant answer reveal with background summary fetching
🛡️ Robust Handling — Graceful degradation for contradictions and edge cases
---
🛠️ Tech Stack
Layer	Technology	Purpose
Backend	Python + Flask	HTTP server, session management, game logic
Logic Engine	Custom rule-based class	Question selection, pool filtering, confidence tracking
ML	scikit-learn (TF-IDF + KMeans)	Candidate ranking and clustering
Scraper	requests + BeautifulSoup	Wikipedia extracts + Google snippets
Frontend	Vanilla HTML / CSS / JS	UI, animations, API calls
Data	In-memory Python dicts	85 animals × 30 binary attributes
IDE	VS Code	Development environment
---
📁 Project Structure
```
fauna/
├── .vscode/                    # VS Code settings & launch configs
│   ├── settings.json
│   └── launch.json
│
├── templates/                  # Flask HTML templates
│   └── index.html              # Single-page frontend UI
│
├── app.py                      # Flask server + FaunaEngine core logic
├── knowledge.py                # 85 animals, 30 attributes, 31 questions
├── ml.py                       # TF-IDF ranker + KMeans clusterer
├── scraper.py                  # Wikipedia API + Google snippet fetcher
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```
---
🚀 Installation
Prerequisites
Python 3.10+
`pip` (Python package manager)
Git
VS Code (recommended)
Step 1 — Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/fauna.git
cd fauna
```
Step 2 — Create a Virtual Environment
Windows:
```bash
python -m venv venv
venv\Scripts	ctivate
```
macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```
Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```
Dependencies installed:
Package	Version	Purpose
flask	≥ 3.0.0	Web framework
requests	≥ 2.31.0	HTTP library for scraping
beautifulsoup4	≥ 4.12.0	HTML parsing
scikit-learn	≥ 1.4.0	Machine learning
numpy	≥ 1.26.0	Numerical computing
---
▶️ Running the Project
Method 1 — VS Code (Recommended)
Open the project folder in VS Code
Press `F5` or go to Run → Start Debugging
The `.vscode/launch.json` configuration will automatically start the Flask server
Open your browser and navigate to `http://127.0.0.1:5000/`
Method 2 — Command Line
```bash
python app.py
```
Then open `http://127.0.0.1:5000/` in your browser.
Method 3 — Flask CLI
```bash
# macOS / Linux
export FLASK_APP=app.py

# Windows CMD
set FLASK_APP=app.py

# Windows PowerShell
$env:FLASK_APP="app.py"

flask run --debug
```
---
🎮 How to Play
Start — Click "Begin Deduction" on the home screen
Think — Choose any animal from the database (or beyond!)
Answer — Respond to each question:
Yes — The attribute is true for your animal
No — The attribute is false
Sometimes — Occasionally true
Unknown — You're unsure; Fauna will work around it
Guess — Fauna will make its best guess within 20 turns
Reveal — If wrong, type the correct animal to see the deduction path
---
🔌 API Endpoints
Endpoint	Method	Description
`/`	`GET`	Serves the main game UI
`/api/start`	`POST`	Initializes a new game session
`/api/answer`	`POST`	Submits user answer (`YES` / `NO` / `SOMETIMES` / `UNKNOWN`)
`/api/correct`	`POST`	Reveals correct animal after wrong guess
`/api/summary`	`POST`	Fetches Wikipedia / Google summary asynchronously
`/api/reset`	`POST`	Clears the current session
Example API Call
```bash
curl -X POST http://127.0.0.1:5000/api/start   -H "Content-Type: application/json"   -d '{}'
```
---
🏗️ Architecture
```
+-------------+      +-------------+      +-------------+
|   Browser   |----->| Flask Server|----->| FaunaEngine |
| (index.html)|      |   (app.py)  |      |  (Logic)    |
+-------------+      +-------------+      +-------------+
                            |                     |
                            v                     v
                     +-------------+      +-------------+
                     |  scraper.py |      |   ml.py     |
                     | (Wikipedia) |      | (TF-IDF /   |
                     |  (Google)   |      |   KMeans)   |
                     +-------------+      +-------------+
                            |
                            v
                     +-------------+
                     | knowledge.py|
                     | (85 animals)|
                     +-------------+
```
Core Algorithm
Information Gain — For each question, calculate `min(yes_count, no_count)` to find the best split
Tier Priority — Type questions (Tier 1) get a massive bonus so they're always asked first
Pool Safety — If a contradiction empties the pool, fall back to the last safe state
ML Ranking — TF-IDF similarity re-orders top hypotheses based on confirmed attributes
---
📝 VS Code Configuration
The `.vscode/` folder contains pre-configured settings:
`settings.json` — Python interpreter paths, linting, formatting
`launch.json` — Debug configuration to run Flask with `F5`
No additional setup needed — just open the folder and press `F5`.
---
🤝 Contributing
Contributions are welcome! Here's how to contribute:
Fork the repository
Create a feature branch: `git checkout -b feature/amazing-feature`
Commit your changes: `git commit -m 'Add amazing feature'`
Push to the branch: `git push origin feature/amazing-feature`
Open a Pull Request
Ideas for Contribution
Add more animals to `knowledge.py`
Improve the ML ranking algorithm
Add sound effects or animations
Implement a leaderboard or multiplayer mode
---
📄 License
This project is licensed under the MIT License.
```
MIT License

Copyright (c) 2026 Fauna Project

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included
in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```
---
🙏 Acknowledgments
Wikipedia API for animal knowledge
scikit-learn for ML utilities
Flask team for the lightweight web framework
The classic 20 Questions game for the original concept
---
<div align="center">
Made with ❤️ for viva prep and beyond
</div>