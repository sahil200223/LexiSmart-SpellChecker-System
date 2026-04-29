#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define ALPHABET_SIZE 26
#define MAX_WORD_LEN 100
#define MAX_RESULTS 10
#define MAX_CANDIDATES 5000

/*
    LexiSmart DSA Engine
    --------------------
    Core Data Structure: Trie

    Features:
    1. Insert word into Trie
    2. Search word in Trie
    3. Autocomplete using prefix traversal
    4. Suggest spelling corrections using edit distance
    5. Add new word into dictionary
    6. Count dictionary words
*/

typedef struct TrieNode {
    struct TrieNode *children[ALPHABET_SIZE];
    int isEndOfWord;
} TrieNode;

typedef struct Candidate {
    char word[MAX_WORD_LEN];
    int distance;
} Candidate;


/* Create a new Trie node */
TrieNode* createNode() {
    TrieNode *node = (TrieNode*)malloc(sizeof(TrieNode));

    if (node == NULL) {
        printf("ERROR: Memory allocation failed\n");
        exit(1);
    }

    node->isEndOfWord = 0;

    for (int i = 0; i < ALPHABET_SIZE; i++) {
        node->children[i] = NULL;
    }

    return node;
}


/* Convert input into lowercase alphabet-only word */
int normalizeWord(const char *input, char *output) {
    int index = 0;

    for (int i = 0; input[i] != '\0' && index < MAX_WORD_LEN - 1; i++) {
        if (isalpha((unsigned char)input[i])) {
            output[index++] = (char)tolower((unsigned char)input[i]);
        }
    }

    output[index] = '\0';
    return index;
}


/* Insert word into Trie */
void insertWord(TrieNode *root, const char *word) {
    TrieNode *current = root;

    for (int i = 0; word[i] != '\0'; i++) {
        int position = word[i] - 'a';

        if (position < 0 || position >= ALPHABET_SIZE) {
            continue;
        }

        if (current->children[position] == NULL) {
            current->children[position] = createNode();
        }

        current = current->children[position];
    }

    current->isEndOfWord = 1;
}


/* Search exact word in Trie */
int searchWord(TrieNode *root, const char *word) {
    TrieNode *current = root;

    for (int i = 0; word[i] != '\0'; i++) {
        int position = word[i] - 'a';

        if (position < 0 || position >= ALPHABET_SIZE) {
            return 0;
        }

        if (current->children[position] == NULL) {
            return 0;
        }

        current = current->children[position];
    }

    return current != NULL && current->isEndOfWord;
}


/* Find Trie node where prefix ends */
TrieNode* findPrefixNode(TrieNode *root, const char *prefix) {
    TrieNode *current = root;

    for (int i = 0; prefix[i] != '\0'; i++) {
        int position = prefix[i] - 'a';

        if (position < 0 || position >= ALPHABET_SIZE) {
            return NULL;
        }

        if (current->children[position] == NULL) {
            return NULL;
        }

        current = current->children[position];
    }

    return current;
}


/* Collect words from Trie for autocomplete */
void collectWords(TrieNode *node, char *buffer, int depth, char results[][MAX_WORD_LEN], int *count, int limit) {
    if (node == NULL || *count >= limit || depth >= MAX_WORD_LEN - 1) {
        return;
    }

    if (node->isEndOfWord) {
        buffer[depth] = '\0';
        strcpy(results[*count], buffer);
        (*count)++;
    }

    for (int i = 0; i < ALPHABET_SIZE; i++) {
        if (node->children[i] != NULL) {
            buffer[depth] = (char)('a' + i);
            collectWords(node->children[i], buffer, depth + 1, results, count, limit);
        }
    }
}


/* Edit distance logic for spelling suggestions */
int editDistance(const char *a, const char *b) {
    int lenA = strlen(a);
    int lenB = strlen(b);

    int dp[MAX_WORD_LEN][MAX_WORD_LEN];

    for (int i = 0; i <= lenA; i++) {
        dp[i][0] = i;
    }

    for (int j = 0; j <= lenB; j++) {
        dp[0][j] = j;
    }

    for (int i = 1; i <= lenA; i++) {
        for (int j = 1; j <= lenB; j++) {
            int cost = (a[i - 1] == b[j - 1]) ? 0 : 1;

            int deletion = dp[i - 1][j] + 1;
            int insertion = dp[i][j - 1] + 1;
            int substitution = dp[i - 1][j - 1] + cost;

            int minimum = deletion;

            if (insertion < minimum) {
                minimum = insertion;
            }

            if (substitution < minimum) {
                minimum = substitution;
            }

            dp[i][j] = minimum;
        }
    }

    return dp[lenA][lenB];
}


/* Add a spelling suggestion candidate */
void addCandidate(Candidate candidates[], int *count, const char *word, int distance) {
    if (*count >= MAX_CANDIDATES) {
        return;
    }

    strcpy(candidates[*count].word, word);
    candidates[*count].distance = distance;
    (*count)++;
}


/* Traverse full Trie and collect close words */
void collectSuggestions(TrieNode *node, char *buffer, int depth, const char *input, Candidate candidates[], int *count) {
    if (node == NULL || depth >= MAX_WORD_LEN - 1) {
        return;
    }

    if (node->isEndOfWord) {
        buffer[depth] = '\0';

        int distance = editDistance(input, buffer);
        int inputLength = strlen(input);

        int allowedDistance;

        if (inputLength <= 4) {
            allowedDistance = 1;
        } else if (inputLength <= 7) {
            allowedDistance = 2;
        } else {
            allowedDistance = 3;
        }

        if (distance <= allowedDistance) {
            addCandidate(candidates, count, buffer, distance);
        }
    }

    for (int i = 0; i < ALPHABET_SIZE; i++) {
        if (node->children[i] != NULL) {
            buffer[depth] = (char)('a' + i);
            collectSuggestions(node->children[i], buffer, depth + 1, input, candidates, count);
        }
    }
}


/* Sort candidates by edit distance */
int compareCandidates(const void *a, const void *b) {
    Candidate *candidateA = (Candidate*)a;
    Candidate *candidateB = (Candidate*)b;

    if (candidateA->distance != candidateB->distance) {
        return candidateA->distance - candidateB->distance;
    }

    return strcmp(candidateA->word, candidateB->word);
}


/* Build dictionary path relative to spellchecker.exe */
void buildDictionaryPath(const char *exePath, char *dictionaryPath) {
    const char *lastSlash1 = strrchr(exePath, '\\');
    const char *lastSlash2 = strrchr(exePath, '/');

    const char *lastSlash = lastSlash1;

    if (lastSlash2 != NULL && (lastSlash == NULL || lastSlash2 > lastSlash)) {
        lastSlash = lastSlash2;
    }

    if (lastSlash != NULL) {
        int folderLength = (int)(lastSlash - exePath + 1);
        strncpy(dictionaryPath, exePath, folderLength);
        dictionaryPath[folderLength] = '\0';
        strcat(dictionaryPath, "dictionary.txt");
    } else {
        strcpy(dictionaryPath, "dictionary.txt");
    }
}


/* Load dictionary words into Trie */
int loadDictionary(TrieNode *root, const char *dictionaryPath, int *wordCount) {
    FILE *file = fopen(dictionaryPath, "r");

    if (file == NULL) {
        return 0;
    }

    char rawWord[MAX_WORD_LEN];
    char cleanWord[MAX_WORD_LEN];

    while (fscanf(file, "%99s", rawWord) == 1) {
        if (normalizeWord(rawWord, cleanWord) > 0) {
            insertWord(root, cleanWord);
            (*wordCount)++;
        }
    }

    fclose(file);
    return 1;
}


/* Add new word into dictionary.txt */
void addWordToDictionary(TrieNode *root, const char *dictionaryPath, const char *word) {
    char cleanWord[MAX_WORD_LEN];

    if (normalizeWord(word, cleanWord) == 0) {
        printf("INVALID");
        return;
    }

    if (searchWord(root, cleanWord)) {
        printf("EXISTS");
        return;
    }

    FILE *file = fopen(dictionaryPath, "a");

    if (file == NULL) {
        printf("ERROR: Cannot open dictionary file");
        return;
    }

    fprintf(file, "\n%s", cleanWord);
    fclose(file);

    printf("ADDED");
}


/* Print autocomplete result */
void handleAutocomplete(TrieNode *root, const char *prefix) {
    char cleanPrefix[MAX_WORD_LEN];

    if (normalizeWord(prefix, cleanPrefix) == 0) {
        printf("NO_MATCHES");
        return;
    }

    TrieNode *prefixNode = findPrefixNode(root, cleanPrefix);

    if (prefixNode == NULL) {
        printf("NO_MATCHES");
        return;
    }

    char results[MAX_RESULTS][MAX_WORD_LEN];
    int count = 0;

    char buffer[MAX_WORD_LEN];
    strcpy(buffer, cleanPrefix);

    collectWords(prefixNode, buffer, strlen(cleanPrefix), results, &count, MAX_RESULTS);

    if (count == 0) {
        printf("NO_MATCHES");
        return;
    }

    for (int i = 0; i < count; i++) {
        printf("%s", results[i]);

        if (i < count - 1) {
            printf(",");
        }
    }
}


/* Print spelling suggestions */
void handleSuggestions(TrieNode *root, const char *word) {
    char cleanWord[MAX_WORD_LEN];

    if (normalizeWord(word, cleanWord) == 0) {
        printf("NO_SUGGESTIONS");
        return;
    }

    Candidate candidates[MAX_CANDIDATES];
    int candidateCount = 0;

    char buffer[MAX_WORD_LEN];

    collectSuggestions(root, buffer, 0, cleanWord, candidates, &candidateCount);

    if (candidateCount == 0) {
        printf("NO_SUGGESTIONS");
        return;
    }

    qsort(candidates, candidateCount, sizeof(Candidate), compareCandidates);

    int limit = candidateCount < 5 ? candidateCount : 5;

    for (int i = 0; i < limit; i++) {
        printf("%s", candidates[i].word);

        if (i < limit - 1) {
            printf(",");
        }
    }
}


/* Main function */
int main(int argc, char *argv[]) {
    if (argc < 2) {
        printf("Usage: spellchecker.exe <mode> <word>\n");
        printf("Modes: check, suggest, autocomplete, add, stats\n");
        return 1;
    }

    char dictionaryPath[300];
    buildDictionaryPath(argv[0], dictionaryPath);

    TrieNode *root = createNode();
    int wordCount = 0;

    int dictionaryLoaded = loadDictionary(root, dictionaryPath, &wordCount);

    char *mode = argv[1];

    if (strcmp(mode, "stats") == 0) {
        if (!dictionaryLoaded) {
            printf("ERROR: Dictionary file not found");
            return 1;
        }

        printf("DICTIONARY_WORDS=%d", wordCount);
        return 0;
    }

    if (argc < 3) {
        printf("ERROR: Missing word input");
        return 1;
    }

    if (!dictionaryLoaded && strcmp(mode, "add") != 0) {
        printf("ERROR: Dictionary file not found");
        return 1;
    }

    char *input = argv[2];
    char cleanInput[MAX_WORD_LEN];

    normalizeWord(input, cleanInput);

    if (strcmp(mode, "check") == 0) {
        if (searchWord(root, cleanInput)) {
            printf("CORRECT");
        } else {
            printf("INCORRECT");
        }
    }
    else if (strcmp(mode, "suggest") == 0) {
        handleSuggestions(root, input);
    }
    else if (strcmp(mode, "autocomplete") == 0) {
        handleAutocomplete(root, input);
    }
    else if (strcmp(mode, "add") == 0) {
        addWordToDictionary(root, dictionaryPath, input);
    }
    else {
        printf("ERROR: Invalid mode");
        return 1;
    }

    return 0;
}