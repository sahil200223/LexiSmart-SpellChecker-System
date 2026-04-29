<<<<<<< HEAD
# LexiSmart: Smart Spell Checker and Word Suggestion System Using Trie Data Structure

LexiSmart is a web-based intelligent spell checker and word assistant system. It checks words, suggests correct spellings, performs autocomplete, analyzes full sentences, manages custom dictionary words, saves user activity, displays analytics, and exports reports.

The core DSA logic is implemented in C language using the Trie data structure. Python Flask is used as the backend to connect the frontend with the compiled C engine.

---

## Project Overview

LexiSmart is designed to demonstrate the real-world use of Trie data structure in dictionary-based applications such as spell checkers, autocomplete systems, word validation tools, and writing assistants.

The user can enter a word or sentence through the web interface. Flask sends the input to the C-based Trie engine. The C program loads dictionary words into a Trie and performs operations like word search, spelling suggestion, autocomplete, and dictionary update.

---

## Main Features

- Word spell checking
- Smart spelling suggestions
- Full sentence spell checking
- Trie-based autocomplete
- Custom dictionary word addition
- SQLite search history
- Analytics dashboard
- CSV report export
- Premium responsive user interface
- Dark/light theme toggle
- Project documentation page

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python Flask |
| DSA Engine | C Language |
| Data Structure | Trie |
| Database | SQLite |
| Charts | Chart.js |
| Report Export | CSV |

---

## Data Structure Used

### Trie Data Structure

Trie is a tree-based data structure used for storing strings efficiently. Each node represents a character. Words sharing the same prefix share the same path in the Trie.

Trie is useful for:

- Dictionary search
- Spell checking
- Autocomplete
- Prefix matching
- Word suggestion systems

---

## Core Algorithms

### 1. Insert Word

Each word from the dictionary is inserted into the Trie character by character. The last character node is marked as the end of the word.

Time Complexity: `O(L)`

Where `L` is the length of the word.

### 2. Search Word

The system checks whether each character of the input word exists in the Trie. If all characters exist and the last node is marked as an end node, the word is correct.

Time Complexity: `O(L)`

### 3. Autocomplete

The system first reaches the node where the prefix ends. Then it traverses all child nodes below that prefix to collect matching words.

Time Complexity: `O(P + N)`

Where `P` is the prefix length and `N` is the number of characters in matching words.

### 4. Spelling Suggestion

If a word is incorrect, the system compares it with dictionary words using edit distance logic and returns the closest suggestions.

Time Complexity: `O(W × L × M)`

Where:

- `W` = number of dictionary words
- `L` = length of input word
- `M` = length of dictionary word

---

## Project Structure

```text
LexiSmart-Trie-SpellChecker/
│
├── app.py
├── lexismart.db
├── requirements.txt
├── README.md
│
├── dsa_engine/
│   ├── spellchecker.c
│   ├── spellchecker.exe
│   └── dictionary.txt
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── checker.html
│   ├── sentence.html
│   ├── autocomplete.html
│   ├── add_word.html
│   ├── history.html
│   ├── dashboard.html
│   └── about.html
│
└── static/
    ├── css/
    │   └── style.css
    │
    └── js/
        └── main.js

Installation and Setup

Step 1: Open Project Folder
C:\wamp64\www\LexiSmart-Trie-SpellChecker

Step 2: Create Virtual Environment
python -m venv .venv

Step 3: Activate Virtual Environment
.venv\Scripts\activate

Step 4: Install Requirements
pip install -r requirements.txt

Step 5: Compile C Trie Engine
Go to the DSA engine folder:

cd dsa_engine
gcc spellchecker.c -o spellchecker.exe

Return to main folder:
cd..

Step 6: Run Flask App
python app.py

Open in browser:
http://127.0.0.1:5000
=======
# LexiSmart-Trie-SpellChecker
>>>>>>> 838b469f194fd4dd0b8bb4d2ac7e8245673b5b75
