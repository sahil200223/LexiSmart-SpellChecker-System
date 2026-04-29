console.log("LexiSmart frontend loaded successfully.");

// ---------------------------------------------------------
// Small animation effect
// ---------------------------------------------------------
document.addEventListener("DOMContentLoaded", function () {
    const cards = document.querySelectorAll(".feature-card, .page-card, .hero-card");

    cards.forEach((card, index) => {
        card.style.opacity = "0";
        card.style.transform = "translateY(20px)";

        setTimeout(() => {
            card.style.transition = "0.6s ease";
            card.style.opacity = "1";
            card.style.transform = "translateY(0)";
        }, index * 120);
    });
});


// ---------------------------------------------------------
// Helper: Show Result
// ---------------------------------------------------------
function showResult(elementId, html, type = "info") {
    const resultBox = document.getElementById(elementId);

    if (!resultBox) {
        return;
    }

    resultBox.className = `result-box ${type}`;
    resultBox.innerHTML = html;
}


// ---------------------------------------------------------
// Word Checker
// ---------------------------------------------------------
async function checkWord() {
    const input = document.getElementById("wordInput");
    const word = input.value.trim();

    if (!word) {
        showResult("wordResult", "Please enter a word first.", "warning");
        return;
    }

    showResult("wordResult", "Checking word using Trie engine...", "loading");

    try {
        const response = await fetch("/api/check", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ word: word })
        });

        const data = await response.json();

        if (!data.success) {
            showResult("wordResult", data.message, "error");
            return;
        }

        if (data.status === "correct") {
            showResult(
                "wordResult",
                `
                <h3>✅ Correct Word</h3>
                <p><strong>${data.word}</strong> exists in the dictionary.</p>
                `,
                "success"
            );
        } else {
            let suggestionHtml = "";

            if (data.suggestions.length > 0) {
                suggestionHtml = `
                    <div class="suggestion-list">
                        ${data.suggestions.map(item => `<span>${item}</span>`).join("")}
                    </div>
                `;
            } else {
                suggestionHtml = `<p>No close suggestions found.</p>`;
            }

            showResult(
                "wordResult",
                `
                <h3>❌ Incorrect Word</h3>
                <p><strong>${data.word}</strong> was not found in the dictionary.</p>
                <h4>Suggestions:</h4>
                ${suggestionHtml}
                `,
                "error"
            );
        }

    } catch (error) {
        showResult("wordResult", "Server error. Please make sure Flask is running.", "error");
    }
}


// ---------------------------------------------------------
// Autocomplete
// ---------------------------------------------------------
async function findAutocomplete() {
    const input = document.getElementById("prefixInput");
    const prefix = input.value.trim();

    if (!prefix) {
        showResult("autocompleteResult", "Please enter a prefix first.", "warning");
        return;
    }

    showResult("autocompleteResult", "Searching prefix in Trie...", "loading");

    try {
        const response = await fetch("/api/autocomplete", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ prefix: prefix })
        });

        const data = await response.json();

        if (!data.success) {
            showResult("autocompleteResult", data.message, "error");
            return;
        }

        if (data.words.length === 0) {
            showResult(
                "autocompleteResult",
                `
                <h3>No Matches Found</h3>
                <p>No dictionary words start with <strong>${data.prefix}</strong>.</p>
                `,
                "warning"
            );
            return;
        }

        showResult(
            "autocompleteResult",
            `
            <h3>⚡ Autocomplete Results</h3>
            <p>Words starting with <strong>${data.prefix}</strong>:</p>
            <div class="suggestion-list">
                ${data.words.map(item => `<span>${item}</span>`).join("")}
            </div>
            `,
            "success"
        );

    } catch (error) {
        showResult("autocompleteResult", "Server error. Please make sure Flask is running.", "error");
    }
}


// ---------------------------------------------------------
// Add Word
// ---------------------------------------------------------
async function addNewWord() {
    const input = document.getElementById("addWordInput");
    const word = input.value.trim();

    if (!word) {
        showResult("addWordResult", "Please enter a word first.", "warning");
        return;
    }

    showResult("addWordResult", "Adding word to dictionary...", "loading");

    try {
        const response = await fetch("/api/add-word", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ word: word })
        });

        const data = await response.json();

        if (!data.success) {
            showResult("addWordResult", data.message, "error");
            return;
        }

        if (data.status === "added") {
            showResult(
                "addWordResult",
                `
                <h3>✅ Word Added</h3>
                <p>${data.message}</p>
                `,
                "success"
            );

            input.value = "";
        } else if (data.status === "exists") {
            showResult(
                "addWordResult",
                `
                <h3>ℹ️ Word Already Exists</h3>
                <p>${data.message}</p>
                `,
                "warning"
            );
        }

    } catch (error) {
        showResult("addWordResult", "Server error. Please make sure Flask is running.", "error");
    }
}


// ---------------------------------------------------------
// Enter Key Support
// ---------------------------------------------------------
document.addEventListener("keydown", function (event) {
    if (event.key !== "Enter") {
        return;
    }

    if (document.activeElement.id === "wordInput") {
        checkWord();
    }

    if (document.activeElement.id === "prefixInput") {
        findAutocomplete();
    }

    if (document.activeElement.id === "addWordInput") {
        addNewWord();
    }

        if (document.activeElement.id === "sentenceInput" && event.ctrlKey) {
        checkSentence();
    }   
});

// ---------------------------------------------------------
// Sentence Checker
// ---------------------------------------------------------
async function checkSentence() {
    const input = document.getElementById("sentenceInput");
    const sentence = input.value.trim();

    if (!sentence) {
        showResult("sentenceResult", "Please enter a sentence first.", "warning");
        return;
    }

    showResult("sentenceResult", "Analyzing sentence using Trie engine...", "loading");

    try {
        const response = await fetch("/api/check-sentence", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ sentence: sentence })
        });

        const data = await response.json();

        if (!data.success) {
            showResult("sentenceResult", data.message, "error");
            return;
        }

        let wordRows = "";

        data.checked_words.forEach(item => {
            let suggestionText = "No suggestions";

            if (item.suggestions.length > 0) {
                suggestionText = item.suggestions
                    .map(suggestion => `<span>${suggestion}</span>`)
                    .join("");
            }

            if (item.status === "correct") {
                wordRows += `
                    <div class="sentence-word-card correct-word">
                        <div>
                            <h4>${item.word}</h4>
                            <p>Correct word</p>
                        </div>
                        <span class="status-pill success-pill">Correct</span>
                    </div>
                `;
            } else {
                wordRows += `
                    <div class="sentence-word-card incorrect-word">
                        <div>
                            <h4>${item.word}</h4>
                            <p>Suggestions:</p>
                            <div class="suggestion-list small-suggestions">
                                ${suggestionText}
                            </div>
                        </div>
                        <span class="status-pill error-pill">Incorrect</span>
                    </div>
                `;
            }
        });

        let resultType = data.incorrect_count === 0 ? "success" : "warning";

        showResult(
            "sentenceResult",
            `
            <h3>📝 Sentence Analysis Complete</h3>

            <div class="sentence-summary">
                <div>
                    <h2>${data.total_words}</h2>
                    <p>Total Words</p>
                </div>

                <div>
                    <h2>${data.correct_count}</h2>
                    <p>Correct</p>
                </div>

                <div>
                    <h2>${data.incorrect_count}</h2>
                    <p>Incorrect</p>
                </div>
            </div>

            <div class="sentence-result-list">
                ${wordRows}
            </div>
            `,
            resultType
        );

    } catch (error) {
        showResult("sentenceResult", "Server error. Please make sure Flask is running.", "error");
    }
}

// ---------------------------------------------------------
// Step 7: Final UI Polish
// ---------------------------------------------------------

// Hide premium loader after page load
window.addEventListener("load", function () {
    const loader = document.getElementById("appLoader");

    if (loader) {
        setTimeout(() => {
            loader.classList.add("hide-loader");
        }, 450);
    }
});


// Mobile navbar toggle
function toggleMenu() {
    const navLinks = document.getElementById("navLinks");

    if (navLinks) {
        navLinks.classList.toggle("show-menu");
    }
}


// Dark / Light theme toggle
function toggleTheme() {
    document.body.classList.toggle("light-mode");

    if (document.body.classList.contains("light-mode")) {
        localStorage.setItem("lexismart-theme", "light");
    } else {
        localStorage.setItem("lexismart-theme", "dark");
    }
}


// Load saved theme
document.addEventListener("DOMContentLoaded", function () {
    const savedTheme = localStorage.getItem("lexismart-theme");

    if (savedTheme === "light") {
        document.body.classList.add("light-mode");
    }
});


// Close mobile menu when a link is clicked
document.addEventListener("DOMContentLoaded", function () {
    const navLinks = document.querySelectorAll("#navLinks a");
    const navBox = document.getElementById("navLinks");

    navLinks.forEach(link => {
        link.addEventListener("click", function () {
            if (navBox) {
                navBox.classList.remove("show-menu");
            }
        });
    });
});