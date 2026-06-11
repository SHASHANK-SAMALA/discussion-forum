# FROM ZERO TO AI AGENTS — THE COMPLETE GUIDE
## Starting from "What even is AI?" to Building Real Agents

> **Who this is for:** Someone who knows Python basics but has never touched AI/NLP/LangChain before.  
> **What you'll have at the end:** The conceptual understanding + hands-on experience to build real AI agent systems.  
> **How to read this:** In order. Every chapter builds on the last. Do the hands-on exercises — don't just read.

---

## 📚 TABLE OF CONTENTS

### PRE-PART: The Mind Map (Read This First)
- [The Big Picture — How Everything Connects](#big-picture)

### PART 1 — What is AI, ML, Deep Learning, NLP?
- [Chapter 1: Artificial Intelligence — What It Actually Is](#ch1)
- [Chapter 2: Machine Learning — Teaching by Example](#ch2)
- [Chapter 3: Deep Learning and Neural Networks](#ch3)
- [Chapter 4: NLP — Making Computers Understand Language](#ch4)
- [Chapter 5: Hands-On NLP with Python (No AI needed yet)](#ch5)

### PART 2 — The Transformer Revolution (How Modern AI Was Born)
- [Chapter 6: The Problem Before Transformers](#ch6)
- [Chapter 7: What is Attention? (The Key Idea)](#ch7)
- [Chapter 8: What is a Transformer? (Plain English)](#ch8)
- [Chapter 9: What is BERT? What is GPT? What is an LLM?](#ch9)
- [Chapter 10: What is a "Model" in AI? (The Word Explained)](#ch10)
- [Chapter 11: Hands-On: Using a Real Transformer Model](#ch11)

### PART 3 — Talking to LLMs (APIs and Prompts)
- [Chapter 12: What is an API? How Do You "Call" an AI?](#ch12)
- [Chapter 13: Tokens, Context Windows, Temperature — Deep Dive](#ch13)
- [Chapter 14: What is a Prompt? What is Prompt Engineering?](#ch14)
- [Chapter 15: Types of Messages (System, Human, AI)](#ch15)
- [Chapter 16: Hands-On: Your First LLM API Call](#ch16)

### PART 4 — What is an Agent? (The Central Concept)
- [Chapter 17: LLM vs Agent — The Key Difference](#ch17)
- [Chapter 18: What are Tools? What is Tool Calling?](#ch18)
- [Chapter 19: The ReAct Pattern — How Agents Think (Plain English First)](#ch19)
- [Chapter 20: All Agent Patterns Explained Simply](#ch20)
- [Chapter 21: Hands-On: Watch an Agent Think Step by Step](#ch21)

### PART 5 — LangChain (From Scratch)
- [Chapter 22: Why Does LangChain Exist? What Problem Does It Solve?](#ch22)
- [Chapter 23: LangChain's Building Blocks](#ch23)
- [Chapter 24: Chains, LCEL — Connecting Things Together](#ch24)
- [Chapter 25: What are Embeddings? (The "Meaning" of Text)](#ch25)
- [Chapter 26: What is RAG? (Giving AI Your Own Documents)](#ch26)
- [Chapter 27: Hands-On LangChain — 5 Mini Projects](#ch27)

### PART 6 — LangGraph (From Scratch)
- [Chapter 28: What is a Graph? (Not Math — Plain English)](#ch28)
- [Chapter 29: What is State? What is a Workflow?](#ch29)
- [Chapter 30: LangGraph Concepts: Nodes, Edges, State](#ch30)
- [Chapter 31: Why LangGraph Instead of Just LangChain?](#ch31)
- [Chapter 32: Memory, Checkpointing, Human-in-the-Loop](#ch32)
- [Chapter 33: Hands-On LangGraph — 4 Progressively Complex Agents](#ch33)

### PART 7 — MCP (Model Context Protocol)
- [Chapter 34: What Problem Does MCP Solve?](#ch34)
- [Chapter 35: What is a Server? What is a Client? (Plain English)](#ch35)
- [Chapter 36: MCP Concepts: Tools, Resources, Prompts](#ch36)
- [Chapter 37: Hands-On: Build Your Own MCP Server](#ch37)
- [Chapter 38: Connect MCP to LangGraph](#ch38)

### PART 8 — Putting It All Together
- [Chapter 39: Build a Full Research Agent (All Concepts Combined)](#ch39)
- [Chapter 40: Your Learning Roadmap — Week by Week](#ch40)

---

# PRE-PART: THE MIND MAP {#big-picture}

Before you read anything, understand how it all connects. Print this out and stick it on your wall.

```
THE WORLD OF AI AGENTS — HOW EVERYTHING CONNECTS
═══════════════════════════════════════════════════════════════════════

  🧠 THE BRAIN                    📦 THE FRAMEWORK             🌐 THE CONNECTIONS
  ──────────────                  ─────────────────             ──────────────────
                                  
  LLM (e.g., GPT-4,              LangChain                     MCP
  Claude, Gemini)                 = Makes it easier to          = Standardized way for
  = A trained neural              talk to LLMs, chain           AI to connect to 
  network that predicts           operations, build RAG         external tools/services
  text                            pipelines
                                                                
  ↓                               ↓                             ↓
  
  Takes text input                Wraps the LLM with             Like USB ports —
  Returns text output             tools, memory,                 any AI can connect
                                  prompts                        to any tool
                                  
                                  LangGraph                      
                                  = Controls the FLOW            
                                  of an agent — what            
                                  happens in what order          
                                  
══════════════════════════════════════════════════════════════════════

  ANALOGY:
  
  LLM          = A very smart person who knows a lot
  Tools        = The phone, computer, calculator that person can use
  LangChain    = The person's training / skillset
  LangGraph    = The person's workflow / decision process
  MCP          = The company's standard IT systems the person plugs into
  Agent        = The smart person + tools + workflow all together

══════════════════════════════════════════════════════════════════════

  PREREQUISITES TO UNDERSTAND EACH THING:
  
  To understand AGENTS:
    → You need: What is an LLM + What are Tools + What is Tool Calling
    
  To understand LANGCHAIN:
    → You need: What is an LLM + Prompt Engineering + Embeddings + RAG
    
  To understand LANGGRAPH:
    → You need: What is LangChain + What is a Graph + What is State
    
  To understand MCP:
    → You need: What is a Server + What is a Client + What are Tools
    
  To understand LLMs:
    → You need: What is NLP + What is a Transformer + What is a Model

  THIS GUIDE TEACHES ALL OF THESE IN THE RIGHT ORDER.
```

---

# PART 1 — WHAT IS AI, ML, DEEP LEARNING, NLP?

---

## Chapter 1: Artificial Intelligence — What It Actually Is {#ch1}

### The Short Answer
AI is any system that can do things that normally require human intelligence — like recognizing faces, understanding language, or playing chess.

### The Longer Explanation

Imagine you want to build a program to tell if an email is spam or not.

**The old way (Rule-Based / NOT AI):**
```
if "FREE MONEY" in email:
    mark_as_spam()
if "Nigerian Prince" in email:
    mark_as_spam()
if "Click here to win" in email:
    mark_as_spam()
```

Problems: Spammers just change words. "Fr33 M0ney!" bypasses your rule. You'd need millions of rules. Impossible to maintain.

**The AI way:**
```
Show the computer thousands of examples:
- "You won a prize! Click here!" → SPAM
- "Your meeting is tomorrow at 3pm" → NOT SPAM
- "EARN $5000 DAILY!!! LIMITED TIME" → SPAM
- "Hi, how are you?" → NOT SPAM

Let the computer LEARN the pattern itself.
```

That's the core idea of AI: **instead of writing the rules yourself, you let the computer learn the rules from examples.**

### The 3 Eras of AI

```
ERA 1: Rule-Based AI (1950s-1980s)
  "If X then Y" — programmers write all the rules manually
  Problem: Can't handle anything you didn't think of

ERA 2: Machine Learning (1990s-2010s)  
  Computer learns patterns from data
  Problem: Needs you to tell it what features to look at
  Example: To detect spam, you tell it "look at word frequency"

ERA 3: Deep Learning (2010s-now)
  Computer learns everything — even what features matter
  Problem: Needs massive data and computing power
  Example: You just give it raw emails, it figures out everything
```

### Key Vocabulary

| Word | What it means |
|------|--------------|
| **Algorithm** | A set of steps to solve a problem (like a recipe) |
| **Model** | The result of training — a file that has "learned" something (we'll go deeper in Chapter 10) |
| **Training** | The process of showing a computer examples so it learns |
| **Inference** | Using the trained model to make predictions on new data |
| **Data** | The examples the computer learns from |
| **Features** | The inputs you give the model (e.g., word count, sender, subject) |
| **Label** | The answer you're trying to predict (e.g., spam/not spam) |

---

## Chapter 2: Machine Learning — Teaching by Example {#ch2}

### What is Machine Learning?

Machine Learning (ML) is a type of AI where computers learn from data without being explicitly programmed.

Think of it like teaching a child:
- You don't explain the rules of "cat vs dog"
- You show them 1000 pictures: "that's a cat, that's a dog..."
- They learn to recognize cats and dogs on their own

### The 3 Types of Machine Learning

**1. Supervised Learning** (most common)
```
You give: examples + correct answers
Computer learns: the mapping between input and output

Example:
  Input: Email text
  Output: Spam / Not Spam
  
  Input: House size, location, age
  Output: Price in rupees
```

**2. Unsupervised Learning**
```
You give: examples only (no answers)
Computer learns: hidden patterns/groupings

Example:
  Input: 10,000 customer purchase histories
  Output: "Group 1: buyers who buy shoes + bags
           Group 2: buyers who buy electronics
           Group 3: buyers who buy food + household"
  (you didn't tell it what groups to find — it found them!)
```

**3. Reinforcement Learning**
```
Computer learns by trial and error, getting rewards/penalties

Example:
  Computer plays chess
  Win = +10 points (reward)
  Lose = -10 points (penalty)
  Slowly learns which moves lead to wins
  
This is how AlphaGo defeated the world chess champion.
```

### The Machine Learning Process

```
STEP 1: COLLECT DATA
  Get lots of examples (emails, images, text, etc.)

STEP 2: PREPARE DATA
  Clean it, format it, split into training/testing sets

STEP 3: CHOOSE A MODEL TYPE
  Linear Regression? Decision Tree? Neural Network?
  (depends on your problem)

STEP 4: TRAIN
  Feed training data to model
  Model adjusts its internal numbers (called "weights")
  until it gets the right answers most of the time

STEP 5: EVALUATE
  Test on data it hasn't seen before
  Is it accurate enough?

STEP 6: DEPLOY
  Put it in production, make predictions on real data
```

### Simple Example in Python

```python
# Simple supervised learning — no deep learning, just basic ML
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

# Training data
emails = [
    "FREE MONEY click here now",      # spam
    "WIN a prize today!!!",           # spam
    "Meeting tomorrow at 3pm",        # not spam
    "Your report is ready",           # not spam
    "EARN BIG money fast easy",       # spam
    "Lunch plans for Friday?",        # not spam
]
labels = [1, 1, 0, 0, 1, 0]  # 1 = spam, 0 = not spam

# Convert text to numbers (computers can't understand words directly)
vectorizer = CountVectorizer()
X = vectorizer.fit_transform(emails)

# Train a simple model
model = MultinomialNB()
model.fit(X, labels)

# Test on new emails
new_emails = ["FREE gift waiting for you", "Meeting rescheduled to 4pm"]
X_new = vectorizer.transform(new_emails)
predictions = model.predict(X_new)
# Output: [1, 0] — correctly identifies spam and not spam
```

**What just happened?**
- `CountVectorizer`: converted words → numbers (a word-count table)
- `MultinomialNB`: a simple mathematical model that learned "spam emails have these words more often"
- No rules were manually written — the model learned from examples!

---

## Chapter 3: Deep Learning and Neural Networks {#ch3}

### The Problem with Regular ML

In regular ML, **you** have to decide what features matter:
- For spam detection: "use word frequency"
- For image recognition: "use pixel brightness, edge detection"
- For sentiment analysis: "use word counts, negation words"

This is called **feature engineering** — and it's hard and requires expertise.

**Deep Learning solves this.** You give it raw data, it figures out what features matter by itself.

### What is a Neural Network?

A neural network is loosely inspired by the human brain — it's made of interconnected "neurons" organized in layers.

```
INPUT LAYER          HIDDEN LAYERS         OUTPUT LAYER
(raw data)        (learn features)         (prediction)

  Word 1  ──────────── ● ─────── ● ──────── "Spam"
  Word 2  ────── ● ─── ● ─── ● ─ ● ──────── "Not Spam"
  Word 3  ──────────── ● ─────── ●
  Word 4  ────── ● ─── ●
  ...
  
  Each ● is a neuron. Each line is a weight.
  Training = adjusting all those weights until output is correct.
```

### The Key Insight

Each layer learns a different level of abstraction:

```
For IMAGE RECOGNITION:
  Layer 1: learns to detect edges and corners
  Layer 2: learns to detect shapes (circles, rectangles)
  Layer 3: learns to detect parts (eyes, nose, wheels)
  Layer 4: learns to detect objects (face, car, cat)
  
You never told it to do this — it discovered this structure on its own!
```

### Why "Deep" Learning?

"Deep" just means **many layers**. Early neural nets had 2-3 layers. Modern ones have hundreds.

```
Shallow network: Input → Hidden → Output
Deep network:    Input → Hidden1 → Hidden2 → Hidden3 → ... → Hidden100 → Output
```

More layers = can learn more complex patterns = more powerful but needs more data and compute.

### Parameters / Weights — What Makes a Model "Big"

Every connection between neurons has a number called a **weight**. These weights are what get "learned" during training.

```
Small model (old): millions of parameters
  Example: A basic spam classifier → ~10,000 parameters

Large model (modern LLM): billions of parameters
  GPT-3:    175 billion parameters
  GPT-4:    ~1 trillion parameters (estimated)
  Claude 3: hundreds of billions
  
More parameters = can understand more complex patterns
                = needs more computing power to run
                = costs more money
```

This is why you "rent" a model from OpenAI/Anthropic instead of running it yourself — they need thousands of GPUs to run these things.

---

## Chapter 4: NLP — Making Computers Understand Language {#ch4}

### What is NLP?

NLP = Natural Language Processing. It's the branch of AI that deals with human language (text and speech).

"Natural language" means human language (English, Hindi, Telugu...) as opposed to programming languages.

### Why is Language Hard for Computers?

Think about how ambiguous language is:

```
"I saw the man with the telescope"
  Who has the telescope? Me or the man?

"Bank" 
  River bank? Financial bank? 

"The trophy doesn't fit in the suitcase because it's too big"
  What is "too big"? The trophy or the suitcase?
  (You knew instantly, right? Computers struggled with this for decades)

"That movie was sick!"
  Sick = good or bad?
```

Language has context, ambiguity, sarcasm, idioms, and cultural references. This is extremely difficult to handle with rules.

### The NLP Task Landscape

NLP includes many sub-tasks:

| Task | What it does | Example |
|------|-------------|---------|
| **Tokenization** | Split text into pieces | "I love Python" → ["I", "love", "Python"] |
| **POS Tagging** | Label parts of speech | "Python" → Noun |
| **NER** | Find named entities | "Modi lives in Delhi" → Person + Location |
| **Sentiment Analysis** | Detect emotion | "Great product!" → Positive |
| **Text Classification** | Categorize text | Email → Spam/Not Spam |
| **Machine Translation** | Translate languages | English → Hindi |
| **Summarization** | Shorten long text | 10-page article → 2-paragraph summary |
| **Question Answering** | Answer questions from text | "What year was India founded?" → 1947 |
| **Text Generation** | Generate new text | "Once upon a time..." → full story |

**LLMs can do ALL of these tasks**, plus more. That's what makes them so powerful.

### How Did NLP Work Before LLMs?

**1. Bag of Words (2000s)**
```
"I love pizza" → {"I": 1, "love": 1, "pizza": 1}
"Pizza love I" → {"I": 1, "love": 1, "pizza": 1}  ← SAME! Order lost!

Problem: Ignores word order, no understanding of meaning
```

**2. TF-IDF (2000s)**
```
Words that appear everywhere are less important ("the", "a", "is")
Words that appear rarely but in specific documents are more important

Better for search, but still no real "understanding"
```

**3. Word2Vec / GloVe (2013-2014) — First real breakthrough**
```
Map words to numbers (vectors) where similar words are close together

king - man + woman ≈ queen   ← This was mind-blowing when it worked!
Paris - France + Italy ≈ Rome

"love" and "affection" are close in vector space
"cat" and "dog" are close (both animals)
"cat" and "car" are far apart

This gave computers a basic "understanding" of word meaning
```

**4. LSTM/RNN (2015-2017)**
```
Process text sequentially (word by word, remembering previous words)
Could do translation, sentiment analysis reasonably well
Problem: Forgets things from the beginning of long sentences
         Very slow to train
```

**5. Transformers (2017-now)**
```
Look at ALL words simultaneously (not one by one)
Can understand relationships between distant words
Scales to billions of parameters
This is what GPT and Claude are built on → Chapter 8
```

---

## Chapter 5: Hands-On NLP with Python {#ch5}

Let's get hands-on with basic NLP before we even touch LLMs. This teaches you what NLP *tasks* are — skills LLMs do automatically but which required specialized libraries before.

### Setup

```bash
pip install nltk spacy
python -m spacy download en_core_web_sm
```

### Exercise 1: Tokenization

```python
import nltk
nltk.download('punkt')
nltk.download('averaged_perceptron_tagger')
nltk.download('maxent_ne_chunker')
nltk.download('words')

from nltk.tokenize import word_tokenize, sent_tokenize

text = """
Sundar Pichai is the CEO of Google. 
He was born in Chennai, India.
Google was founded in 1998 by Larry Page and Sergey Brin.
"""

# WORD TOKENIZATION: Split into individual words
words = word_tokenize(text)
print("Words:", words[:10])
# Output: ['Sundar', 'Pichai', 'is', 'the', 'CEO', 'of', 'Google', '.', ...]

# SENTENCE TOKENIZATION: Split into sentences
sentences = sent_tokenize(text)
print("\nSentences:")
for i, s in enumerate(sentences, 1):
    print(f"  {i}: {s.strip()}")
```

**What you see:** The text gets broken into tokens (words). Notice that punctuation is its own token. This is exactly what happens inside LLMs — before the AI can "think", text must be tokenized.

### Exercise 2: Parts of Speech (POS) Tagging

```python
from nltk.tokenize import word_tokenize
from nltk import pos_tag

sentence = "The quick brown fox jumps over the lazy dog"
words = word_tokenize(sentence)
pos_tags = pos_tag(words)

print("POS Tags:")
for word, tag in pos_tags:
    descriptions = {
        'NN': 'Noun', 'NNS': 'Noun(plural)', 'NNP': 'Proper Noun',
        'VB': 'Verb', 'VBZ': 'Verb(3rd person)', 'VBD': 'Verb(past)',
        'JJ': 'Adjective', 'RB': 'Adverb', 'DT': 'Determiner',
        'IN': 'Preposition', 'PRP': 'Pronoun'
    }
    desc = descriptions.get(tag, tag)
    print(f"  {word:15} → {tag:6} ({desc})")

# Output:
# The             → DT     (Determiner)
# quick           → JJ     (Adjective)
# brown           → JJ     (Adjective)
# fox             → NN     (Noun)
# jumps           → VBZ    (Verb 3rd person)
```

**Why this matters:** Understanding grammar structure helps understand meaning. "He broke the window" and "The window was broken by him" mean the same but have different structures.

### Exercise 3: Named Entity Recognition (NER)

```python
import spacy

# Load English model
nlp = spacy.load("en_core_web_sm")

text = """
Elon Musk founded SpaceX in 2002 in Hawthorne, California.
Tesla, another company he leads, is headquartered in Austin, Texas.
He was born in Pretoria, South Africa on June 28, 1971.
"""

doc = nlp(text)

print("Named Entities found:")
for entity in doc.ents:
    print(f"  '{entity.text}' → {entity.label_} ({spacy.explain(entity.label_)})")

# Output:
# 'Elon Musk'       → PERSON (People, including fictional)
# 'SpaceX'          → ORG (Companies, agencies, institutions)
# '2002'            → DATE (Absolute or relative dates or periods)
# 'Hawthorne'       → GPE (Countries, cities, states)
# 'California'      → GPE (Countries, cities, states)
# 'Tesla'           → ORG
# 'Austin'          → GPE
# 'Texas'           → GPE
# 'Pretoria'        → GPE
# 'South Africa'    → GPE
# 'June 28, 1971'   → DATE
```

**Real use case:** Automatically extract all company names from 1000 news articles. Used in financial analysis, news aggregation, information extraction.

### Exercise 4: Simple Sentiment Analysis

```python
# Before LLMs, this was done with word lists
positive_words = {"good", "great", "excellent", "amazing", "love", "wonderful", "fantastic", "best"}
negative_words = {"bad", "terrible", "awful", "hate", "worst", "horrible", "poor", "disappointing"}

def simple_sentiment(text):
    words = text.lower().split()
    pos_count = sum(1 for w in words if w in positive_words)
    neg_count = sum(1 for w in words if w in negative_words)
    
    if pos_count > neg_count:
        return "Positive", pos_count, neg_count
    elif neg_count > pos_count:
        return "Negative", pos_count, neg_count
    else:
        return "Neutral", pos_count, neg_count

reviews = [
    "This product is amazing and wonderful, I love it!",
    "Terrible quality, horrible packaging, worst purchase ever",
    "It is okay, nothing special",
    "The food was great but the service was terrible",  # ← mixed sentiment!
]

for review in reviews:
    sentiment, pos, neg = simple_sentiment(review)
    print(f"Review: {review[:40]}...")
    print(f"Result: {sentiment} (pos_words={pos}, neg_words={neg})\n")
```

**Notice the problem:** The last review ("food was great but service was terrible") is Mixed — but this simple approach can't handle that. This is why we need LLMs — they actually *understand* language.

### What You Just Learned

These are the **building blocks of NLP**:
- Breaking text into pieces (tokenization)
- Understanding grammar (POS tagging)
- Finding important entities (NER)
- Basic sentiment (though simplified)

**The key realization:** All of this required separate, specialized tools. An LLM does ALL of this automatically, plus much more, in a single model. That's the revolution we'll study next.

---

# PART 2 — THE TRANSFORMER REVOLUTION

---

## Chapter 6: The Problem Before Transformers {#ch6}

### The Old Approach: Reading Word by Word

Before Transformers (2017), the best NLP models were called **RNNs** (Recurrent Neural Networks) and **LSTMs**.

They worked like this:

```
Processing: "The bank on the river bank near the bank had no money"

Word 1: "The"     → State: [0.1, 0.2, 0.0, ...]
Word 2: "bank"    → State: [0.5, 0.3, 0.1, ...]  ← which meaning of bank?
Word 3: "on"      → State: [0.4, 0.3, 0.2, ...]
Word 4: "the"     → State: [0.3, 0.4, 0.1, ...]
Word 5: "river"   → State: [0.2, 0.6, 0.0, ...]  ← NOW we know "bank" = river bank!
                                                      But we already processed "bank"...
```

**The Problems:**
1. **Forgets the beginning:** By the time it reaches the end of a long sentence, it's "forgotten" what was at the start (the memory/state gets overwritten)
2. **Sequential = slow:** Has to process word-by-word, can't parallelize
3. **Long-range dependencies:** Hard to connect "The trophy... it" when "it" is 20 words later

### The Key Question

What if instead of reading word by word, the model could **look at all words at once** and figure out which words are most related to each other?

That's exactly what the **Attention Mechanism** does.

---

## Chapter 7: What is Attention? (The Key Idea) {#ch7}

### The Human Analogy

When you read this sentence:
> "The animal didn't cross the street because **it** was too tired."

How do you know "it" refers to "animal" and not "street"?

You **pay attention** to certain words more than others. "Animal" and "tired" are related (animals get tired). "Street" and "tired" don't make as much sense together.

Your brain automatically figures out these relationships across the whole sentence.

### What Attention Does

Attention allows each word to **look at all other words** and figure out how much to "pay attention" to each one.

```
Sentence: "The animal didn't cross the street because it was too tired"
                                                        ↑
                     For the word "it", which words matter most?

Attention weights (how much "it" pays attention to each word):
  
  "The"       → 0.01  (almost none)
  "animal"    → 0.72  ← HIGH! "it" = "the animal"
  "didn't"    → 0.02
  "cross"     → 0.05
  "the"       → 0.01
  "street"    → 0.08  (some, but less)
  "because"   → 0.03
  "it"        → 0.02
  "was"       → 0.02
  "too"       → 0.02
  "tired"     → 0.02

The model has learned: "it" attends most strongly to "animal"
→ Therefore "it" = "animal"
```

### Multi-Head Attention

The real power: you run attention **multiple times in parallel** (multiple "heads"), each learning different kinds of relationships:

```
Head 1: Learns grammatical relationships (subject-verb)
Head 2: Learns coreference (pronoun → what it refers to)
Head 3: Learns semantic relationships (synonyms, related concepts)
Head 4: Learns positional patterns (what follows what)
...
Head 12: ...

All heads run simultaneously, results are combined.
```

This is what gives Transformers their incredible ability to understand language.

---

## Chapter 8: What is a Transformer? (Plain English) {#ch8}

### The Architecture

A Transformer has two main parts (in the original paper):
- **Encoder**: Reads and understands input
- **Decoder**: Generates output

```
ORIGINAL TRANSFORMER (for translation, 2017):

INPUT TEXT (English)              OUTPUT TEXT (French)
"I love machine learning"         "J'aime l'apprentissage automatique"
        ↓                                   ↑
   ENCODER                           DECODER
  (understand                       (generate
   the input)                        output)
        ↓                              ↑
    [understanding of input] ─────────┘
```

Modern LLMs (GPT, Claude) only use the **Decoder** part — they're trained to predict the next word, which turns out to be incredibly powerful.

### How a Modern LLM Transformer Works

```
YOU TYPE: "The capital of France is"

STEP 1: Tokenization
  "The" → token 464
  "capital" → token 3361
  "of" → token 286
  "France" → token 4881
  "is" → token 318

STEP 2: Embedding (convert tokens to vectors)
  464 → [0.2, -0.5, 0.1, 0.8, ...]   (vector of ~1024 numbers)
  3361 → [0.7, 0.1, -0.3, 0.2, ...]
  ...

STEP 3: Pass through Transformer layers (many times)
  Each layer uses Attention + some math (Feed Forward Networks)
  Each layer refines the "understanding"
  
STEP 4: After final layer, predict the next token
  The model outputs probabilities:
    "Paris" → 0.82  ← most likely
    "Lyon"  → 0.05
    "Nice"  → 0.03
    "the"   → 0.01
    ...

STEP 5: Output "Paris"

STEP 6: Now input is: "The capital of France is Paris"
  Predict next token:
    "." → 0.45
    "," → 0.20
    "and" → 0.15
    ...

STEP 7: Continue until model outputs END token

FINAL RESULT: "The capital of France is Paris."
```

**This is literally all an LLM does: predict the next token, over and over.**

But because it's trained on essentially all human text, this simple prediction mechanism creates something that can reason, write code, analyze data, and have conversations.

---

## Chapter 9: What is BERT? GPT? LLM? {#ch9}

### Family Tree of Modern Language Models

```
TRANSFORMER PAPER
(Google, 2017: "Attention Is All You Need")
         │
         ├─── ENCODER-ONLY ──────── BERT (Google, 2018)
         │                           Use: Understanding, classification
         │                           Tasks: Sentence similarity, NER, Q&A
         │                           NOT a generative model
         │
         ├─── DECODER-ONLY ─────── GPT (OpenAI, 2018)
         │                          GPT-2 (2019) - first to impress
         │                          GPT-3 (2020) - scaled massively  
         │                          GPT-4 (2023) - still state of art
         │                          Also: Claude (Anthropic), Gemini (Google)
         │
         └─── ENCODER-DECODER ──── T5 (Google), BART (Facebook)
                                    Use: Translation, summarization
```

### What is an LLM?

**LLM = Large Language Model**

It's a language model that is:
- **Large**: Billions or hundreds of billions of parameters
- **Language**: Works on text (understands and generates human language)
- **Model**: A neural network trained on data

```
LLM = A very large transformer model trained on massive amounts of text
      (essentially, a large portion of the internet + books)

Training data includes:
  - Wikipedia (all languages)
  - GitHub (all public code)
  - Books (billions of books scanned)
  - Web pages (crawled internet)
  - Scientific papers
  - News articles
  - etc.
  
Training process:
  "Given this text, predict the next word. If wrong, adjust weights."
  "Repeat 10^21 times."
  
Result: A model that has somehow learned language, facts, reasoning,
        coding, math, and much more from statistical patterns.
```

### Key LLMs You'll Use

| Model | Company | Notes |
|-------|---------|-------|
| GPT-4o | OpenAI | Very capable, expensive |
| GPT-3.5-turbo | OpenAI | Cheaper, less capable |
| Claude 3.5 Sonnet | Anthropic | Excellent for coding and analysis |
| Claude 3 Haiku | Anthropic | Fastest and cheapest Anthropic model |
| Gemini Pro | Google | Strong multimodal capabilities |
| Llama 3 | Meta | Open-source, can run locally |
| Mistral | Mistral AI | European, open-source options |

---

## Chapter 10: What is a "Model" in AI? {#ch10}

This word confused you, and rightly so — it's overloaded. Let's clarify all uses.

### The Word "Model" Has 3 Meanings in AI

**Meaning 1: The Mathematical Structure**
```
Like a formula in math: y = mx + b
The "model" is the formula structure.
Training = finding the right values for m and b.

For a neural network:
The "model" is the architecture of neurons and layers.
Training = finding the right weights for all connections.
```

**Meaning 2: The Trained Artifact (a File)**
```
After training, the model is saved to a file.
GPT-4 is a file (actually many files, ~1TB+ in size).
When you "load a model", you're loading this file into memory.
When you "run a model", you're doing math with these saved numbers.
```

**Meaning 3: A Service You Call**
```
When OpenAI says "model: gpt-4o" in their API,
they mean: "use this specific trained version of GPT-4"

model = "claude-3-5-sonnet-20241022"
This is just a name for a specific version of a trained model
that Anthropic is hosting on their servers.
You're calling THEIR computer, not running anything locally.
```

### How Models Relate to LangChain/LangGraph

```
In LangChain code:
  from langchain_anthropic import ChatAnthropic
  
  model = ChatAnthropic(model="claude-3-5-sonnet-20241022")
  
  Here "model" is:
  - An object in Python (Meaning 3 + a Python wrapper)
  - That points to a specific trained neural network (Meaning 2)
  - Running on Anthropic's servers
  - You interact with it via API calls
  
You NEVER download the model. You NEVER run it locally.
You just CALL it, like calling a phone number.
```

### Model vs LLM vs AI — The Difference

```
AI (broadest): Any system that does intelligent tasks
  Examples: Chess engine, spam filter, face recognition, self-driving car

Machine Learning Model: An AI that was trained on data
  Examples: Spam classifier, image classifier, recommendation system

LLM (specific): A large language model based on transformers
  Examples: GPT-4, Claude, Gemini

Chat Model: An LLM fine-tuned specifically for conversations
  Examples: ChatGPT, Claude.ai, Gemini Advanced
  (Same underlying LLM but trained on conversation examples)
```

---

## Chapter 11: Hands-On: Using a Real Transformer Model {#ch11}

Let's use HuggingFace to run a small transformer model locally. This shows you what "running a model" actually means — before we move to API-based models.

### Setup

```bash
pip install transformers torch
```

### Exercise 1: Text Generation (Mini-GPT)

```python
from transformers import pipeline

# Load a small text generation model (GPT-2, 117M parameters, runs on CPU)
# NOTE: First run will download the model (~500MB)
generator = pipeline("text-generation", model="gpt2")

# Generate text
result = generator(
    "The future of artificial intelligence is",
    max_new_tokens=50,    # generate 50 new tokens
    temperature=0.7,      # some creativity
    num_return_sequences=2  # generate 2 different continuations
)

print("Generated text 1:")
print(result[0]['generated_text'])
print("\nGenerated text 2:")
print(result[1]['generated_text'])
```

**What's happening:**
- `pipeline()` downloads and loads the GPT-2 model into memory
- You give it a starting text ("prompt")
- It predicts the next token, then the next, then the next...
- Returns 50 new tokens as text

### Exercise 2: Sentiment Analysis (BERT)

```python
from transformers import pipeline

# Sentiment analysis model (fine-tuned BERT)
sentiment_analyzer = pipeline("sentiment-analysis")

reviews = [
    "This restaurant was absolutely fantastic! Best food I've had.",
    "Terrible experience. Food was cold, service was rude.",
    "It was okay, nothing special but not bad either.",
    "The location is great but the food is mediocre.",  # mixed!
]

for review in reviews:
    result = sentiment_analyzer(review)
    label = result[0]['label']
    score = result[0]['score']
    print(f"Review: {review[:50]}...")
    print(f"Result: {label} (confidence: {score:.2%})\n")
```

**Compare to Chapter 5's simple word-based approach:** This model actually **understands** the review, not just counts positive/negative words.

### Exercise 3: Question Answering (BERT)

```python
from transformers import pipeline

qa = pipeline("question-answering")

context = """
LangChain is a framework for developing applications powered by language models.
It was created by Harrison Chase and first released in October 2022.
LangChain provides tools for chaining LLM calls, adding memory, using tools,
and building retrieval augmented generation (RAG) systems.
LangGraph, released in 2024, is an extension for building stateful multi-agent applications.
"""

questions = [
    "Who created LangChain?",
    "When was LangChain released?",
    "What is LangGraph used for?",
]

for question in questions:
    result = qa(question=question, context=context)
    print(f"Q: {question}")
    print(f"A: {result['answer']} (confidence: {result['score']:.2%})\n")
```

**What just happened:** The model read the context paragraph and answered specific questions from it. This is the precursor to **RAG** (Retrieval Augmented Generation) that LangChain makes much more powerful.

### What You Learned From This Part

```
BEFORE TRANSFORMERS:
- Separate tools for each NLP task
- Needed expertise to choose the right approach
- Struggled with language understanding

AFTER TRANSFORMERS (BERT, GPT, etc.):
- One architecture handles everything
- Just load and use
- Much better at actually "understanding" language

AFTER LLMs (GPT-4, Claude, etc.):
- Even more powerful
- Can reason, write code, analyze, converse
- But too large to run locally → need to use via API

NEXT: How to use these LLMs via API
```

---

# PART 3 — TALKING TO LLMs (APIs AND PROMPTS)

---

## Chapter 12: What is an API? How Do You "Call" an AI? {#ch12}

### What is an API?

**API = Application Programming Interface**

Think of it like a restaurant menu:
```
The Kitchen (API Server) makes food (processes requests)
You (API Client) order from the menu (send requests)
The Waiter (HTTP) takes your order and brings back food

You don't need to know HOW the kitchen makes food.
You just need to know WHAT you can order (the menu = API docs).
```

### HTTP APIs — The Standard

Most APIs (including OpenAI, Anthropic) work over HTTP — the same protocol your browser uses to load websites.

```
YOUR COMPUTER                           ANTHROPIC'S SERVER
(API Client)                            (API Server)
      │                                       │
      │ ── HTTP Request ──────────────────>  │
      │    Method: POST                       │  "Here's a message
      │    URL: api.anthropic.com/v1/messages │   process it and
      │    Headers: Authorization: my-key     │   return a response"
      │    Body: {"messages": [...]}          │
      │                                       │
      │ <── HTTP Response ─────────────────── │
      │    Status: 200 OK                     │  "Here's the AI's
      │    Body: {"content": "..."}           │   response"
```

### What is an API Key?

An API key is like a password that proves who you are to the API.

```
Without an API key: "Who are you? Go away."
With an API key:    "Oh, it's you! Here you go."

API keys are used for:
1. Authentication (proving who you are)
2. Rate limiting (preventing abuse — you can only make X calls per minute)
3. Billing (tracking which account to charge)

NEVER share your API key. NEVER put it in code you share publicly.
```

### Setting Up API Keys Safely

```bash
# 1. Create a .env file in your project
# .env file contents:
ANTHROPIC_API_KEY=sk-ant-api03-xxxxx
OPENAI_API_KEY=sk-xxxxx

# 2. Add .env to .gitignore (NEVER commit this!)
echo ".env" >> .gitignore

# 3. Install python-dotenv
pip install python-dotenv
```

```python
# 4. Load in your Python code
from dotenv import load_dotenv
import os

load_dotenv()  # Reads .env file and sets environment variables

api_key = os.getenv("ANTHROPIC_API_KEY")
print(api_key[:10])  # Just print first 10 chars to verify it loaded
```

### Making a Raw API Call (No LangChain)

Before using LangChain, let's make a raw API call so you understand what's actually happening:

```python
import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

# Create a client object (manages the connection to Anthropic)
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Make a call
response = client.messages.create(
    model="claude-3-haiku-20240307",  # Which model to use
    max_tokens=1024,                   # Maximum tokens to generate
    messages=[
        {
            "role": "user",
            "content": "What is 2 + 2? Explain your answer."
        }
    ]
)

# The response is an object. The text is inside:
print(response.content[0].text)
```

**Look at the structure:**
- `model`: Which AI to use
- `max_tokens`: How long the response can be (in tokens)
- `messages`: A list of conversation turns. Each has `role` and `content`

---

## Chapter 13: Tokens, Context Windows, Temperature {#ch13}

### Tokens (Deep Dive)

We introduced this concept in Chapter 1. Let's go deeper.

**What exactly is a token?**
```python
# OpenAI's tokenizer (tiktoken) — let's see real tokenization
pip install tiktoken

import tiktoken

enc = tiktoken.encoding_for_model("gpt-4")

text = "Hello, I'm learning about AI agents in Hyderabad!"
tokens = enc.encode(text)

print(f"Text: {text}")
print(f"Number of tokens: {len(tokens)}")
print(f"Token IDs: {tokens}")

# Decode each token to see what it represents
for token in tokens:
    piece = enc.decode([token])
    print(f"  Token {token:6} = '{piece}'")
```

**Output would look like:**
```
Token  15339 = 'Hello'
Token     11 = ','
Token    358 = ' I'
Token   2846 = "'m"
Token   4477 = ' learning'
Token    922 = ' about'
Token   15592 = ' AI'
Token  20539 = ' agents'
Token    304 = ' in'
Token  39220 = ' Hyder'
Token   19851 = 'abad'    ← "Hyderabad" split into 2 tokens!
Token      0 = '!'
```

**Notice:** "Hyderabad" gets split into "Hyder" + "abad" because it's not a common word. Common English words are single tokens. Rare words get split.

### Context Window (Deep Dive)

The context window is the model's working memory — everything it can "see" at once.

```
WHAT COUNTS TOWARD THE CONTEXT WINDOW:

┌─────────────────────────────────────────────────────────────────┐
│ CONTEXT WINDOW (e.g., 200,000 tokens = ~150,000 words)         │
│                                                                   │
│ ┌──────────────────────────────────────────────────────────┐    │
│ │ System Prompt: "You are a helpful assistant..."          │    │
│ │ (~500 tokens)                                            │    │
│ └──────────────────────────────────────────────────────────┘    │
│                                                                   │
│ ┌──────────────────────────────────────────────────────────┐    │
│ │ Message 1: "Hello, what is Python?"                      │    │
│ │ (~10 tokens)                                             │    │
│ └──────────────────────────────────────────────────────────┘    │
│                                                                   │
│ ┌──────────────────────────────────────────────────────────┐    │
│ │ Response 1: "Python is a programming language..."        │    │
│ │ (~200 tokens)                                            │    │
│ └──────────────────────────────────────────────────────────┘    │
│                                                                   │
│ ... (more conversation) ...                                       │
│                                                                   │
│ ┌──────────────────────────────────────────────────────────┐    │
│ │ Current Message: "What is an agent?"                     │    │
│ │ (~8 tokens)                                              │    │
│ └──────────────────────────────────────────────────────────┘    │
│                                                                   │
│ TOTAL USED: ~750 tokens out of 200,000                           │
└─────────────────────────────────────────────────────────────────┘

When you pass this to the model, it sees ALL of it simultaneously.
That's why it can refer back to earlier things in the conversation.
```

**What happens when you exceed the context window?**
- Either: The API throws an error
- Or: The model silently drops the oldest messages (and "forgets" them)
- This is the memory problem that agents need to solve!

### Temperature

Temperature controls randomness in the model's output.

**How it works technically:**
```
Before outputting a token, the model has probabilities for every possible next token:

Temperature = 0 (deterministic):
  "Paris" → 0.91
  "Lyon"  → 0.05
  "Nice"  → 0.03
  "Lyon"  → 0.01
  → ALWAYS picks "Paris" (most likely)

Temperature = 1.0 (normal):
  Same probabilities as above, used as-is
  → Usually picks "Paris" but occasionally picks others

Temperature = 2.0 (high):
  Probabilities get flattened:
  "Paris" → 0.40  (less certain)
  "Lyon"  → 0.25
  "Nice"  → 0.20
  "Rome"  → 0.15
  → Could pick anything! More creative but less accurate
```

**Practical Guide:**
```python
# For factual Q&A, coding, agents → temperature = 0
# You want consistent, correct answers
model = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0)

# For general chat, analysis → temperature = 0.3 - 0.7
# Slightly varied but still accurate
model = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0.5)

# For creative writing, brainstorming → temperature = 0.8 - 1.0
# More varied, creative responses
model = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0.9)
```

---

## Chapter 14: What is a Prompt? What is Prompt Engineering? {#ch14}

### What is a Prompt?

A prompt is the text you send to an LLM to get a response.

```
Simple prompt:    "What is Python?"
Better prompt:    "Explain Python programming language to a 10-year-old
                   in 3 sentences with a real-world example."
Complex prompt:   "You are a Python tutor teaching beginners. A student just
                   asked: 'What is Python?' Explain in simple terms with an
                   analogy, then give one real-world use case, and end with
                   a motivating sentence. Keep it under 100 words."
```

All three are prompts. The difference is how well they tell the AI what you want.

### What is Prompt Engineering?

Prompt engineering = the skill of crafting prompts that get you the best results from LLMs.

It's surprisingly important. The same model with a bad prompt vs a good prompt can produce dramatically different outputs.

### Prompt Engineering Techniques

**1. Be Specific and Clear**
```python
# BAD:
"Write about dogs"

# GOOD:
"Write a 3-paragraph blog post for first-time dog owners about the top 
3 mistakes they make in the first week with a new puppy. Use a friendly, 
encouraging tone. Include one practical tip per mistake."
```

**2. Role Assignment**
```python
# Give the model a role — it performs better with context
"You are a senior Python developer with 10 years of experience.
Review this code and suggest improvements, focusing on readability
and performance..."

"You are a helpful cooking assistant. The user is a beginner cook
who doesn't know technical terms. Explain all techniques simply."
```

**3. Few-Shot Examples**
```python
# Show examples of what you want
"""
Task: Classify the sentiment of these reviews.

Example 1:
Review: "The food was amazing, definitely coming back!"
Sentiment: Positive

Example 2:
Review: "Cold food, rude staff, never again."
Sentiment: Negative

Now classify:
Review: "It's okay, nothing special."
Sentiment:"""
```

**4. Chain of Thought (Tell it to think step by step)**
```python
# BAD (for complex reasoning):
"What is 17% of 358?"

# GOOD:
"Solve this step by step:
What is 17% of 358?
Show your working."

# Response with step-by-step is more reliable for math!
```

**5. Structured Output**
```python
"Extract the following information from the text and return it as JSON:
- name (string)
- age (number)
- city (string)
- occupation (string)

Text: 'John Smith is a 32-year-old software engineer based in Bangalore.'

Return ONLY the JSON, no other text."
```

---

## Chapter 15: Types of Messages (System, Human, AI) {#ch15}

When you call an LLM API, you don't just send a single message. You send a structured conversation with **roles**.

### The Three Roles

```
┌─────────────────────────────────────────────────────────┐
│                    CONVERSATION STRUCTURE               │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │ SYSTEM MESSAGE                                   │   │
│  │ role: "system"                                   │   │
│  │ Hidden from user. Sets the AI's behavior.        │   │
│  │ "You are a helpful customer service agent for    │   │
│  │  Swiggy. Only answer food delivery questions."   │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │ HUMAN MESSAGE (User turn)                        │   │
│  │ role: "user"                                     │   │
│  │ What the user typed.                             │   │
│  │ "Where is my order?"                             │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │ AI MESSAGE (Assistant turn)                      │   │
│  │ role: "assistant"                                │   │
│  │ What the AI responded.                           │   │
│  │ "Let me help you track your order..."            │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
│  (Human and AI messages alternate in conversation)      │
└─────────────────────────────────────────────────────────┘
```

### Why This Matters

**The System Message** is the most powerful tool you have:
```python
# Without system message: generic AI behavior
response = model.invoke("What can you do?")
# → "I'm Claude, I can help with writing, coding, analysis..."

# With system message: controlled behavior
messages = [
    SystemMessage("You are a Python tutor. You ONLY answer Python questions. 
                   If asked about anything else, politely redirect to Python."),
    HumanMessage("What can you do?")
]
response = model.invoke(messages)
# → "I'm your Python tutor! I can help you learn Python, debug code, 
#    explain concepts, and review your scripts. What Python question do you have?"
```

### Conversation History

To have a real conversation (where the AI remembers previous messages), you include the full history:

```python
from anthropic import Anthropic

client = Anthropic()
conversation_history = []

def chat(user_message):
    # Add user message to history
    conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    # Send FULL history to API
    response = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=1024,
        system="You are a helpful assistant.",
        messages=conversation_history  # ← All messages, not just the latest
    )
    
    assistant_reply = response.content[0].text
    
    # Add AI response to history too
    conversation_history.append({
        "role": "assistant",
        "content": assistant_reply
    })
    
    return assistant_reply

# Test conversation
print(chat("My name is Ravi and I live in Hyderabad."))
print(chat("What's my name?"))  # Should correctly say "Ravi"
print(chat("Where do I live?"))  # Should correctly say "Hyderabad"
```

**IMPORTANT:** The AI has NO memory. You have to send the full history every time. If you don't include previous messages, it won't know about them. This is why memory management is a key challenge in building agents.

---

## Chapter 16: Hands-On — Your First LLM API Call {#ch16}

### Setup

```bash
pip install anthropic langchain langchain-anthropic python-dotenv
```

### Exercise 1: Simple Question

```python
from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

# Create model (this is just a Python object — no API call yet)
model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)

# Send a message (THIS is the API call)
response = model.invoke([
    HumanMessage("What is the capital of India? Answer in one sentence.")
])

print(type(response))  # AIMessage object
print(response.content)  # The text
# → "The capital of India is New Delhi."
```

### Exercise 2: System Prompt Effect

```python
# Compare behavior with different system prompts

# Version 1: No system prompt
response1 = model.invoke([
    HumanMessage("What is Python?")
])

# Version 2: With system prompt
response2 = model.invoke([
    SystemMessage("You are a teacher explaining concepts to a 10-year-old. 
                   Use simple words, short sentences, and one fun analogy."),
    HumanMessage("What is Python?")
])

# Version 3: Different persona
response3 = model.invoke([
    SystemMessage("You are a grumpy programmer who has been using Python for 20 years.
                   You speak in short, slightly impatient sentences."),
    HumanMessage("What is Python?")
])

print("VERSION 1 (No system):")
print(response1.content[:200])

print("\nVERSION 2 (Teacher for kids):")
print(response2.content[:200])

print("\nVERSION 3 (Grumpy programmer):")
print(response3.content[:200])
```

**DO THIS EXERCISE.** The difference in outputs will show you why system prompts are so powerful.

### Exercise 3: Structured Output

```python
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)

text_about_person = """
Priya Sharma is a 28-year-old software engineer at Infosys in Pune.
She has been coding for 6 years, primarily in Java and Python.
She recently started learning machine learning.
"""

response = model.invoke([
    SystemMessage("Extract information and return ONLY valid JSON, no other text."),
    HumanMessage(f"""
Extract from this text:
- name
- age
- company
- city
- years_experience
- skills (as a list)

Text: {text_about_person}
""")
])

import json
data = json.loads(response.content)
print(data)
# {'name': 'Priya Sharma', 'age': 28, 'company': 'Infosys', 
#  'city': 'Pune', 'years_experience': 6, 'skills': ['Java', 'Python', 'machine learning']}
```

### Exercise 4: Building a Simple Chatbot

```python
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0.7)

# Conversation history (starts with just system message)
history = [
    SystemMessage("You are a friendly Python tutor. You help beginners learn Python. 
                   Keep responses concise — maximum 3 sentences. 
                   Always give a simple code example when relevant.")
]

print("Python Tutor Bot (type 'quit' to exit)")
print("=" * 40)

while True:
    user_input = input("\nYou: ").strip()
    
    if user_input.lower() == 'quit':
        print("Goodbye!")
        break
    
    # Add user message to history
    history.append(HumanMessage(user_input))
    
    # Get AI response
    response = model.invoke(history)
    
    # Add AI response to history
    history.append(response)
    
    print(f"\nBot: {response.content}")
```

**Try asking:** "What is a list?", "How do I loop through it?", "Give me an exercise" — and see how it remembers the context!

---

# PART 4 — WHAT IS AN AGENT?

This is the central concept that everything else builds toward.

---

## Chapter 17: LLM vs Agent — The Key Difference {#ch17}

### An LLM (Without Agent): Input → Output

```
WITHOUT AGENT:

USER: "What is the weather in Hyderabad right now?"

LLM: "I don't have access to real-time weather data. 
      My knowledge has a cutoff date and I cannot browse 
      the internet. You can check weather.com or a weather app."

→ The LLM knows it can't do this. It's stuck.
   It can only use information from its training.
```

### An Agent: Can Take Actions

```
WITH AGENT:

USER: "What is the weather in Hyderabad right now?"

AGENT (internally):
  Step 1: Think — "I need real-time weather data. I have a weather_search tool."
  Step 2: Act   — Calls weather_search("Hyderabad")
  Step 3: Observe — weather_search returns "32°C, Sunny, Humidity: 65%"
  Step 4: Think — "Now I have the data. I can answer."
  Step 5: Respond — "The current weather in Hyderabad is 32°C and sunny, 
                      with 65% humidity."

→ The agent TOOK AN ACTION to get real information.
```

### The Fundamental Definition

```
An AGENT = An LLM + The ability to take actions (Tools) + A loop

The LOOP:
  1. LLM looks at the task and available tools
  2. LLM decides what to do (think or use a tool)
  3. If tool: run the tool, observe the result
  4. Go back to step 1 with the observation
  5. Repeat until task is complete
  6. Return final answer

This loop is what makes it an "agent" — it acts autonomously 
to complete multi-step tasks.
```

### The Spectrum from LLM to Agent

```
SIMPLE CALL                                                FULL AGENT
────────────────────────────────────────────────────────────────────→
│                      │                   │                        │
Single                Chain              Simple                 Multi-step
LLM call          (input → process       Agent                  Agent with
                   → output)          (LLM + 1 tool)            many tools,
                                                                 memory, loops
│                      │                   │                        │
model.invoke()       Chain            Tool calling           LangGraph agent
(one shot)           (LCEL)           + loop                 + tools + memory
```

---

## Chapter 18: What are Tools? What is Tool Calling? {#ch18}

### What is a Tool?

A tool is a function the AI can call to get information or take an action in the real world.

```
Examples of tools an AI agent might have:

INFORMATION TOOLS:              ACTION TOOLS:
- web_search("query")           - send_email(to, subject, body)
- get_weather("city")           - create_file(name, content)
- calculator(expression)        - post_tweet(message)
- database_lookup(query)        - book_appointment(date, time)
- read_file(path)               - place_order(item, quantity)

The AI cannot do these things itself — it needs to call these functions.
Tools are just Python functions that you write!
```

### How Tool Calling Works

This is the most important concept for agents:

```
STEP 1: You define tools as Python functions

STEP 2: You tell the LLM about these tools
  "You have access to these tools: web_search, calculator, get_weather"

STEP 3: User asks something

STEP 4: LLM decides — "I need to use web_search for this"

STEP 5: LLM outputs a SPECIAL RESPONSE:
  Instead of text, it outputs: 
  {
    "tool_name": "web_search",
    "arguments": {"query": "India cricket score today"}
  }

STEP 6: YOUR CODE sees this special response
  and calls the actual web_search function

STEP 7: web_search returns results

STEP 8: YOU feed the results back to the LLM

STEP 9: LLM now has the information and gives final answer

KEY INSIGHT: The LLM doesn't actually run the tool.
IT JUST SAYS WHAT TOOL TO CALL AND WITH WHAT ARGUMENTS.
YOUR PYTHON CODE runs the actual tool.
```

### Defining Tools in LangChain

```python
from langchain_core.tools import tool

# Method 1: Using the @tool decorator
@tool
def calculate(expression: str) -> str:
    """
    Calculate a mathematical expression.
    Use this when you need to do math.
    
    Args:
        expression: A math expression like "25 * 4" or "sqrt(144)"
    """
    import math
    # Make math functions available for eval
    safe_dict = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
    result = eval(expression, {"__builtins__": {}}, safe_dict)
    return str(result)

@tool  
def get_word_count(text: str) -> str:
    """
    Count the number of words in a text.
    
    Args:
        text: The text to count words in
    """
    count = len(text.split())
    return f"The text has {count} words."

@tool
def get_current_time() -> str:
    """
    Get the current date and time.
    Use this when asked about the current time or date.
    """
    from datetime import datetime
    now = datetime.now()
    return now.strftime("Current date: %B %d, %Y. Current time: %H:%M")

# Test the tools directly (they're just Python functions!)
print(calculate.invoke({"expression": "25 * 4 + 7"}))  
# "107"

print(get_word_count.invoke({"text": "Hello world how are you"}))  
# "The text has 5 words."

print(get_current_time.invoke({}))  
# "Current date: January 15, 2025. Current time: 14:30"
```

**Key points about tool definitions:**
- The **docstring** (the text in triple quotes) is critically important — the LLM reads this to understand when and how to use the tool
- The **function name** should be descriptive
- The **argument names** and types give the LLM information about what to pass

---

## Chapter 19: The ReAct Pattern {#ch19}

### What is ReAct?

**ReAct = Reasoning + Acting**

It's a pattern for how agents think. Published in a 2022 paper: "ReAct: Synergizing Reasoning and Acting in Language Models."

The insight: the best agents **think out loud** before taking actions. This produces better results than just acting immediately.

### The ReAct Loop — Plain English First

```
TASK: "What is the GDP of India, and how does it compare to the GDP of 
       the US as a percentage?"

REACT AGENT (thinking out loud):

THOUGHT 1: "I need two pieces of information: India's GDP and the US's GDP.
            I should search for India's GDP first."

ACTION 1: web_search("India GDP 2024")
OBSERVATION 1: "India's GDP is approximately $3.7 trillion in 2024"

THOUGHT 2: "Good, now I need US's GDP."

ACTION 2: web_search("United States GDP 2024")
OBSERVATION 2: "US GDP is approximately $28.8 trillion in 2024"

THOUGHT 3: "Now I need to calculate the percentage.
            India/US × 100 = 3.7/28.8 × 100 = 12.8%"

ACTION 3: calculator("3.7 / 28.8 * 100")
OBSERVATION 3: "12.847..."

THOUGHT 4: "I have all the information I need. Let me compose the answer."

FINAL ANSWER: "India's GDP is approximately $3.7 trillion (2024), while 
              the US GDP is approximately $28.8 trillion. India's GDP is 
              roughly 12.8% of the US GDP."
```

### Why This Works Better Than Just Acting

```
WITHOUT ReAct (just acting):
  Task: "Calculate compound interest on ₹50,000 at 8% for 3 years"
  Action: calculator("50000 * 0.08 * 3")   ← WRONG! This is simple interest!
  Result: ₹12,000 (wrong)

WITH ReAct (thinking first):
  Thought: "Compound interest formula is P(1+r)^n - P. 
            P=50000, r=0.08, n=3"
  Action: calculator("50000 * (1 + 0.08)**3 - 50000")
  Result: ₹12,978 (correct!)
```

### ReAct in Code — What Actually Happens

```
What you write:
  messages = [
      SystemMessage("You are a helpful assistant with tools..."),
      HumanMessage("What is the population of Hyderabad?")
  ]
  response = model_with_tools.invoke(messages)

What the model returns (if it wants to use a tool):
  AIMessage(
    content="",  ← Empty text! 
    tool_calls=[{
      "name": "web_search",
      "args": {"query": "Hyderabad population 2024"},
      "id": "call_abc123"
    }]
  )

Your code then:
  1. Sees the tool_calls
  2. Runs web_search("Hyderabad population 2024")
  3. Gets back: "Hyderabad has approximately 10.5 million people (2024)"
  4. Adds this to messages as a ToolMessage
  5. Calls the model AGAIN

Now the model has the information and responds with text:
  AIMessage(
    content="Hyderabad has a population of approximately 10.5 million people 
             as of 2024, making it one of India's most populous cities."
  )
```

---

## Chapter 20: All Agent Patterns Explained Simply {#ch20}

### Pattern 1: ReAct (Think-Act-Observe)
**What it is:** Single agent that thinks, uses tools, observes results, thinks again.

**When to use:** Most standard tasks — research, Q&A with tools, data lookup.

```
User Task → Think → Maybe use tool → Observe → Think → ... → Final Answer
```

**Real example:** Customer service bot that can look up orders, check inventory, issue refunds.

---

### Pattern 2: Plan-and-Execute
**What it is:** First create a complete plan, then execute each step.

**When to use:** Complex tasks that need upfront planning. Long research tasks.

```
User Task → PLAN (create full list of steps) → EXECUTE each step → Combine → Answer
```

**Real example:** Writing a comprehensive business report — plan what sections to research, then research each one, then combine.

**Why different from ReAct?** ReAct makes decisions one step at a time. Plan-and-Execute decides the whole plan upfront, which can be more efficient for complex, predictable tasks.

---

### Pattern 3: Reflection / Self-Critique
**What it is:** Agent generates output, then critiques its own output, then improves it.

**When to use:** Writing tasks, code generation, anything where quality matters.

```
User Task → Generate answer → Critique own answer → Improve based on critique → Final Answer
```

**Real example:** Code generator that generates code, checks it for bugs, fixes them, tests again.

---

### Pattern 4: Multi-Agent (Supervisor)
**What it is:** One supervisor agent that delegates tasks to specialized sub-agents.

**When to use:** Complex tasks with distinct domains (research + coding + writing).

```
SUPERVISOR AGENT
  ├── Research Agent (specializes in web search, data gathering)
  ├── Code Agent (specializes in writing code)
  └── Writing Agent (specializes in writing reports)

User Task → Supervisor decides which agents to use → Routes to specialists → Combines
```

**Real example:** A startup assistant: research agent finds market data, code agent builds analysis tools, writing agent creates the pitch deck.

---

### Pattern 5: Parallelization
**What it is:** Multiple agents running simultaneously on different parts of a task.

**When to use:** Tasks that can be split into independent parts (faster execution).

```
                    ┌── Agent A: Research competitor 1 ──┐
Task → SPLIT ──────┤── Agent B: Research competitor 2 ──├── COMBINE → Report
                    └── Agent C: Research competitor 3 ──┘
All three run at the same time! (3x faster than sequential)
```

**Real example:** Competitive analysis report — research all competitors in parallel.

---

## Chapter 21: Hands-On — Watch an Agent Think {#ch21}

```python
from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

# Define some tools
@tool
def web_search(query: str) -> str:
    """Search the web for information. Use for current events, facts, data."""
    # In real use, this would call an actual search API
    # For this demo, we'll simulate results
    fake_results = {
        "India GDP 2024": "India's GDP is approximately $3.7 trillion in 2024",
        "population Hyderabad": "Hyderabad population is approximately 10.5 million (2024)",
        "Python popularity": "Python is the #1 most popular programming language in 2024",
    }
    # Simple matching for demo
    for key, value in fake_results.items():
        if any(word in query.lower() for word in key.lower().split()):
            return value
    return f"Search results for '{query}': No specific results found in demo database."

@tool
def calculator(expression: str) -> str:
    """Calculate mathematical expressions. Example: '25 * 4' or '100 / 3'"""
    try:
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Calculation error: {e}"

@tool
def get_time() -> str:
    """Get the current date and time."""
    from datetime import datetime
    return datetime.now().strftime("Today is %B %d, %Y at %H:%M")

# Set up the model with tools
model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)
tools = [web_search, calculator, get_time]
tools_map = {t.name: t for t in tools}
model_with_tools = model.bind_tools(tools)

# The agent loop — written from scratch so you can see every step
def run_agent(user_question: str, max_steps: int = 10):
    print(f"\n{'='*60}")
    print(f"QUESTION: {user_question}")
    print(f"{'='*60}")
    
    messages = [
        SystemMessage("You are a helpful assistant. Think step by step. "
                     "Use tools when you need real-time information or calculations."),
        HumanMessage(user_question)
    ]
    
    for step in range(max_steps):
        print(f"\n--- STEP {step + 1} ---")
        
        # Ask the model what to do next
        response = model_with_tools.invoke(messages)
        messages.append(response)
        
        # Check if model wants to use a tool
        if response.tool_calls:
            for tool_call in response.tool_calls:
                print(f"🔧 TOOL CALL: {tool_call['name']}({tool_call['args']})")
                
                # Run the actual tool function
                actual_tool = tools_map[tool_call['name']]
                result = actual_tool.invoke(tool_call['args'])
                print(f"📊 TOOL RESULT: {result}")
                
                # Add tool result to messages
                messages.append(ToolMessage(
                    content=result,
                    tool_call_id=tool_call['id']
                ))
        else:
            # No tool calls = model has final answer
            print(f"\n✅ FINAL ANSWER:")
            print(response.content)
            return response.content
    
    print("Max steps reached!")

# Test it!
run_agent("What is today's date, and if you invested ₹50,000 with 8% annual return for 5 years, how much would you have? (Use compound interest: P*(1+r)^n)")

run_agent("What is the population of Hyderabad?")

run_agent("Search for information about India's GDP and tell me what percentage it is of ₹100 crore (just as a fun comparison — compute what % 3.7 trillion USD is of 100 crore INR after conversion at 83 INR/USD)")
```

**Run this code.** Watch the steps print out. You'll see the agent:
1. Deciding what tool to call
2. The tool running
3. The result being fed back
4. The agent making a final decision

**This loop is the heart of every AI agent.** LangGraph just makes this loop more structured, controllable, and production-ready.

---

# PART 5 — LANGCHAIN (FROM SCRATCH)

---

## Chapter 22: Why Does LangChain Exist? {#ch22}

### The Problem

Before LangChain (pre-2022), building with LLMs looked like this:

```python
# The MESSY way (before LangChain)

import anthropic, requests, json, os, re

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Step 1: Load a PDF
import PyPDF2
with open("document.pdf", "rb") as f:
    reader = PyPDF2.PdfReader(f)
    text = "".join(page.extract_text() for page in reader.pages)

# Step 2: Split into chunks (LLMs can't handle huge documents)
# ... messy manual code to split text ...

# Step 3: Create embeddings for each chunk  
# ... call OpenAI embeddings API manually ...

# Step 4: Store in vector database
# ... connect to Pinecone/Weaviate, write schema, insert manually ...

# Step 5: When user asks question, search for relevant chunks
# ... embed the question, do vector search, format results ...

# Step 6: Build the prompt with retrieved chunks
# ... manual string formatting ...

# Step 7: Call the LLM
response = client.messages.create(
    model="claude-3-haiku-20240307",
    messages=[{"role": "user", "content": full_prompt}]
)

# Step 8: Parse the response
# ... handle different response formats ...

# Every new project: REPEAT ALL OF THIS
# Every new LLM: REWRITE ALL THE API CALLS
```

This is hundreds of lines of boilerplate for every project.

### What LangChain Does

LangChain is a framework that:
1. **Standardizes** the interface to any LLM (OpenAI, Anthropic, Gemini, local models — same code!)
2. **Provides pre-built components** for common patterns (loading docs, splitting, embedding, retrieval)
3. **Lets you chain operations** with simple `|` syntax
4. **Integrates with** hundreds of tools, databases, and services

```python
# THE LANGCHAIN WAY (same thing, much simpler):

from langchain_anthropic import ChatAnthropic
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA

# Load PDF
loader = PyPDFLoader("document.pdf")
docs = loader.load()

# Split
splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
chunks = splitter.split_documents(docs)

# Create searchable index
vectorstore = FAISS.from_documents(chunks, OpenAIEmbeddings())

# Create QA chain
qa = RetrievalQA.from_chain_type(
    llm=ChatAnthropic(model="claude-3-haiku-20240307"),
    retriever=vectorstore.as_retriever()
)

# Ask questions
answer = qa.invoke({"query": "What is this document about?"})
```

Same result, dramatically less code, works with ANY LLM.

---

## Chapter 23: LangChain's Building Blocks {#ch23}

LangChain has several core components. Think of them like LEGO pieces:

### 1. Chat Models (The Brain)

```python
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

# All these look the same to LangChain!
# Swap one for another without changing the rest of your code.

anthropic_model = ChatAnthropic(model="claude-3-haiku-20240307")
openai_model = ChatOpenAI(model="gpt-4o-mini")
google_model = ChatGoogleGenerativeAI(model="gemini-pro")

# All can be used the same way:
response = anthropic_model.invoke("Hello!")
response = openai_model.invoke("Hello!")  # Same code!
```

**This is the key benefit:** switch LLM providers without rewriting your app.

### 2. Prompt Templates (Reusable Prompts)

```python
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate

# Simple prompt template
simple_template = PromptTemplate.from_template(
    "Translate this text to {language}: {text}"
)

# Use it
prompt = simple_template.format(language="Hindi", text="Hello, how are you?")
# → "Translate this text to Hindi: Hello, how are you?"

# Chat prompt template (for multi-message conversations)
chat_template = ChatPromptTemplate.from_messages([
    ("system", "You are a {subject} tutor for {level} students."),
    ("human", "{question}")
])

# Format it
messages = chat_template.format_messages(
    subject="Python programming",
    level="beginner",
    question="What is a variable?"
)
# → [SystemMessage("You are a Python programming tutor for beginner students."),
#    HumanMessage("What is a variable?")]

# Use in a chain
model = ChatAnthropic(model="claude-3-haiku-20240307")
response = model.invoke(messages)
```

### 3. Output Parsers (Making Sense of AI Output)

```python
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.pydantic_v1 import BaseModel, Field
from typing import List

# String parser (simplest — just get the text)
parser = StrOutputParser()

# Pydantic parser (structured output with validation)
class ProductReview(BaseModel):
    product_name: str = Field(description="Name of the product")
    rating: int = Field(description="Rating from 1-5")
    pros: List[str] = Field(description="List of positive points")
    cons: List[str] = Field(description="List of negative points")
    summary: str = Field(description="One-sentence summary")

from langchain_core.output_parsers import PydanticOutputParser

parser = PydanticOutputParser(pydantic_object=ProductReview)

model = ChatAnthropic(model="claude-3-haiku-20240307")
prompt = ChatPromptTemplate.from_messages([
    ("system", "Extract product review information. {format_instructions}"),
    ("human", "{review_text}")
])

# The chain
chain = prompt | model | parser

# Use it
result = chain.invoke({
    "review_text": """
        I bought the Samsung Galaxy S24 last week. Battery life is fantastic 
        and camera is top-notch. Quite expensive though and the default apps 
        are bloated. Overall a great phone for power users.
    """,
    "format_instructions": parser.get_format_instructions()
})

print(type(result))  # ProductReview (a Pydantic object)
print(result.product_name)  # "Samsung Galaxy S24"
print(result.rating)  # 4 (estimated from review)
print(result.pros)  # ["Excellent battery life", "Great camera"]
print(result.cons)  # ["High price", "Bloated default apps"]
```

### 4. Document Loaders

```python
from langchain_community.document_loaders import (
    PyPDFLoader,           # Load PDF files
    TextLoader,            # Load .txt files
    CSVLoader,             # Load CSV files
    WebBaseLoader,         # Load web pages
    DirectoryLoader,       # Load all files in a folder
)

# Load a PDF
loader = PyPDFLoader("report.pdf")
documents = loader.load()
# Each document is a Document object with:
#   .page_content = the text
#   .metadata = {"source": "report.pdf", "page": 0}

print(f"Loaded {len(documents)} pages")
print(f"First page text (first 200 chars):")
print(documents[0].page_content[:200])

# Load a webpage
web_loader = WebBaseLoader("https://en.wikipedia.org/wiki/Hyderabad")
web_docs = web_loader.load()
print(f"Loaded webpage: {len(web_docs[0].page_content)} characters")
```

### 5. Text Splitters

```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

# LLMs have context limits.
# If a document is 50 pages, you can't pass it all to the LLM at once.
# Solution: split into chunks, embed each chunk, search for relevant chunks.

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,      # Each chunk is max 1000 characters
    chunk_overlap=200,    # 200 chars overlap between chunks (for context continuity)
    separators=["\n\n", "\n", " ", ""]  # Try to split at paragraph, then line, then word
)

text = """
Introduction to Python

Python is a high-level, interpreted programming language. 
It was created by Guido van Rossum and first released in 1991.

Key Features

Python's design philosophy emphasizes code readability.
Its syntax allows programmers to express concepts in fewer lines of code
than languages like C++ or Java.
"""

chunks = splitter.split_text(text)
print(f"Split into {len(chunks)} chunks")
for i, chunk in enumerate(chunks):
    print(f"\nChunk {i+1}:")
    print(chunk[:100] + "...")
```

---

## Chapter 24: Chains and LCEL {#ch24}

### What is a Chain?

A chain is when you connect multiple components so the output of one becomes the input of the next.

```
Prompt Template → Model → Output Parser
     (prepare input)   (call AI)   (process output)
```

### LCEL — LangChain Expression Language

LCEL uses the `|` (pipe) operator to chain components:

```python
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

model = ChatAnthropic(model="claude-3-haiku-20240307")
parser = StrOutputParser()

# A simple chain: Prompt → Model → Parser
summarize_chain = (
    ChatPromptTemplate.from_messages([
        ("system", "You are an expert summarizer. Summarize text concisely."),
        ("human", "Summarize this in {num_sentences} sentences:\n\n{text}")
    ])
    | model
    | parser
)

# Use it
result = summarize_chain.invoke({
    "text": """
        LangChain is an open-source framework that helps developers build 
        applications using large language models. It provides abstractions 
        for common patterns like RAG, agents, and chains. The framework 
        supports multiple LLM providers and has a large ecosystem of integrations.
    """,
    "num_sentences": 2
})
print(result)
# "LangChain is an open-source framework that simplifies building LLM-powered 
#  applications by providing abstractions for common patterns. It supports 
#  multiple LLM providers and offers a comprehensive ecosystem of integrations."
```

### Chaining Multiple Operations

```python
# More complex chain: translate, then summarize
from langchain_core.runnables import RunnableParallel, RunnableLambda

# Step 1: Translate to English
translate_chain = (
    ChatPromptTemplate.from_template(
        "Translate this to English. Return ONLY the translation:\n{text}"
    )
    | model
    | parser
)

# Step 2: Summarize
summarize_chain = (
    ChatPromptTemplate.from_template(
        "Summarize in 2 sentences:\n{text}"
    )
    | model
    | parser
)

# Chain them together
translate_then_summarize = (
    translate_chain 
    | (lambda english_text: {"text": english_text})  # reformat output for next chain
    | summarize_chain
)

# Test with Hindi text
hindi_text = "भारत एक विविधताओं वाला देश है जहाँ अनेक भाषाएँ और संस्कृतियाँ मिलती हैं।"
result = translate_then_summarize.invoke({"text": hindi_text})
print(result)
```

---

## Chapter 25: What are Embeddings? {#ch25}

### The Problem

The computer can only work with numbers. Text is not numbers. How do we search for "similar meaning" instead of exact word matches?

**Problem:** If I search for "car", I want to also find documents about "vehicle", "automobile", "sedan". A simple word search would miss these.

### What are Embeddings?

Embeddings are a way to convert words/sentences/documents into lists of numbers (vectors) where **similar meanings are represented by similar numbers**.

```
"king"   → [0.2, 0.8, -0.1, 0.5, 0.3, ...]  (1536 numbers)
"queen"  → [0.2, 0.7, -0.1, 0.5, 0.2, ...]  (very similar!)
"palace" → [0.3, 0.6, -0.2, 0.4, 0.3, ...]  (somewhat similar)
"pizza"  → [-0.5, 0.1, 0.8, -0.2, 0.9, ...]  (very different)

The vector captures MEANING.
Similar meanings = similar vectors = close together in "vector space"
```

### Famous Example

```
king - man + woman ≈ queen

Vector("king") - Vector("man") + Vector("woman") ≈ Vector("queen")

This mathematical operation worked! The vector space encodes 
real semantic relationships.
```

### What is a Vector Database?

A vector database stores embeddings and lets you search by meaning:

```
Regular database search:
  "Find all documents containing the word 'automobile'"
  → Only finds exact matches

Vector database search:
  "Find documents similar to the meaning of 'automobile'"
  → Finds: car, vehicle, sedan, SUV, bus, truck, motorcycle...
  (even if they don't contain the word "automobile")
  
This is "semantic search" — searching by meaning, not just keywords.
```

### Embeddings in Practice

```python
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

# Create embedding model
embedder = OpenAIEmbeddings()

# Some sample texts
texts = [
    "Python is a programming language",
    "JavaScript is used for web development", 
    "Machine learning trains models on data",
    "Deep learning uses neural networks",
    "Hyderabad is a city in Telangana",
    "Mumbai is the financial capital of India",
    "AI agents can autonomously complete tasks",
    "LangGraph builds stateful agent workflows",
]

# Create a vector store (search engine)
vectorstore = FAISS.from_texts(texts, embedder)

# Search by meaning
query = "What AI-related things can take actions?"
results = vectorstore.similarity_search(query, k=3)

print(f"Query: {query}")
print("\nMost similar texts:")
for i, doc in enumerate(results, 1):
    print(f"  {i}. {doc.page_content}")

# Should return things about agents, AI, models — not cities!
```

---

## Chapter 26: What is RAG? {#ch26}

### The Problem RAG Solves

LLMs are trained on data up to a certain date. They don't know about:
- Your company's internal documents
- Recent events after training cutoff
- Private or proprietary information

**RAG = Retrieval Augmented Generation**

Instead of relying only on what the LLM knows, we:
1. **Retrieve** relevant documents from our own knowledge base
2. **Augment** the prompt with those documents
3. The LLM **generates** an answer based on the retrieved information

```
WITHOUT RAG:
  User: "What was our Q3 2024 revenue?"
  LLM: "I don't have access to your company's financial data."

WITH RAG:
  User: "What was our Q3 2024 revenue?"
  
  Step 1: RETRIEVE — Search vector DB for "Q3 2024 revenue"
    → Found: "Q3 FY2024 Results: Total revenue ₹245 crore, up 12% YoY..."
    
  Step 2: AUGMENT — Add to prompt:
    "Answer the question using this context:
     [Q3 FY2024 Results: Total revenue ₹245 crore, up 12% YoY...]
     
     Question: What was our Q3 2024 revenue?"
     
  Step 3: GENERATE:
    LLM: "Based on the Q3 FY2024 results, your revenue was ₹245 crore, 
          which represents a 12% year-over-year increase."
```

### RAG Pipeline in LangChain

```python
from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel, RunnablePassthrough

# STEP 1: Create our "knowledge base"
# (In real use, you'd load from PDFs/databases)
company_docs = [
    "Q3 FY2024: Revenue was ₹245 crore, up 12% YoY. Net profit ₹32 crore.",
    "Q2 FY2024: Revenue was ₹218 crore, up 8% YoY. Net profit ₹28 crore.",
    "Q1 FY2024: Revenue was ₹201 crore, up 5% YoY. Net profit ₹25 crore.",
    "Our CEO is Rajesh Kumar, founded the company in 2015.",
    "We operate in 12 cities including Hyderabad, Mumbai, Bangalore.",
    "Our main product is an AI-powered HR management system.",
    "We have 450 employees as of December 2024.",
    "Our tech stack: Python, React, PostgreSQL, AWS.",
]

# STEP 2: Embed and store (build search index)
embedder = OpenAIEmbeddings()
vectorstore = FAISS.from_texts(company_docs, embedder)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# STEP 3: Build the RAG chain
model = ChatAnthropic(model="claude-3-haiku-20240307")

rag_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful assistant for a company. 
    Answer questions using ONLY the provided context.
    If the answer is not in the context, say "I don't have that information."
    
    Context:
    {context}"""),
    ("human", "{question}")
])

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | rag_prompt
    | model
    | StrOutputParser()
)

# STEP 4: Ask questions!
questions = [
    "What was Q3 revenue?",
    "Who is the CEO?",
    "How many employees do we have?",
    "What is our tech stack?",
    "What is our stock price?",  # This one is NOT in our docs
]

for question in questions:
    print(f"\nQ: {question}")
    answer = rag_chain.invoke(question)
    print(f"A: {answer}")
```

---

## Chapter 27: Hands-On LangChain — 5 Mini Projects {#ch27}

### Mini Project 1: Multi-Language Translator

```python
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)

translator = (
    ChatPromptTemplate.from_messages([
        ("system", "You are a professional translator. Translate accurately and naturally."),
        ("human", "Translate this to {language}. Return ONLY the translation:\n\n{text}")
    ])
    | model
    | StrOutputParser()
)

# Test
text = "Artificial intelligence is transforming every industry."
for lang in ["Hindi", "Telugu", "Tamil", "Spanish", "Japanese"]:
    translation = translator.invoke({"language": lang, "text": text})
    print(f"{lang:10}: {translation}")
```

---

### Mini Project 2: Resume Analyzer

```python
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser
from typing import List

class ResumeAnalysis(BaseModel):
    candidate_name: str = Field(description="Name of the candidate")
    years_experience: int = Field(description="Total years of experience")
    top_skills: List[str] = Field(description="Top 5 technical skills")
    strengths: List[str] = Field(description="Key strengths for the role")
    gaps: List[str] = Field(description="Skill gaps or areas of improvement")
    overall_score: int = Field(description="Overall match score out of 10")
    recommendation: str = Field(description="Hire/Maybe/No - with one sentence reason")

parser = PydanticOutputParser(pydantic_object=ResumeAnalysis)
model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)

analyzer = (
    ChatPromptTemplate.from_messages([
        ("system", "You analyze resumes for job fit. Return structured analysis.\n{format_instructions}"),
        ("human", "Job Role: {job_role}\n\nResume:\n{resume}")
    ])
    | model
    | parser
)

# Test
resume = """
Arjun Patel, 5 years experience
Skills: Python, Django, REST APIs, PostgreSQL, Docker
Previous: Senior Backend Developer at Flipkart (3 years), Software Engineer at TCS (2 years)
Education: B.Tech Computer Science, NIT Warangal, 2018
Projects: Built microservices handling 1M requests/day, Created ML pipeline for product recommendations
"""

result = analyzer.invoke({
    "job_role": "Machine Learning Engineer",
    "resume": resume,
    "format_instructions": parser.get_format_instructions()
})

print(f"Candidate: {result.candidate_name}")
print(f"Experience: {result.years_experience} years")
print(f"Score: {result.overall_score}/10")
print(f"Recommendation: {result.recommendation}")
print(f"Skill Gaps: {', '.join(result.gaps)}")
```

---

### Mini Project 3: Text Summarizer with Different Levels

```python
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

model = ChatAnthropic(model="claude-3-haiku-20240307")

def create_summarizer(level: str, words: int) -> callable:
    chain = (
        ChatPromptTemplate.from_messages([
            ("system", f"Summarize for a {level}. Use exactly {words} words or fewer."),
            ("human", "{text}")
        ])
        | model
        | StrOutputParser()
    )
    return chain

# Create different summarizers
expert_summarizer = create_summarizer("domain expert", 100)
simple_summarizer = create_summarizer("high school student", 50)
child_summarizer = create_summarizer("10-year-old child", 30)

long_text = """
Quantum computing leverages quantum mechanical phenomena such as superposition 
and entanglement to perform computations. Unlike classical bits that exist in 
binary states (0 or 1), quantum bits (qubits) can exist in multiple states 
simultaneously through superposition. This allows quantum computers to process 
vast amounts of information in parallel. Quantum entanglement enables qubits 
to be correlated in ways that have no classical equivalent, potentially enabling 
exponentially faster solutions to certain problems like cryptography, drug 
discovery, and optimization.
"""

print("EXPERT SUMMARY:")
print(expert_summarizer.invoke({"text": long_text}))

print("\nSIMPLE SUMMARY:")
print(simple_summarizer.invoke({"text": long_text}))

print("\nCHILD SUMMARY:")
print(child_summarizer.invoke({"text": long_text}))
```

---

### Mini Project 4: Customer Intent Classifier

```python
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json

model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)

intent_classifier = (
    ChatPromptTemplate.from_messages([
        ("system", """Classify customer message into one of these intents:
        - order_status: asking about their order
        - return_request: wants to return something
        - payment_issue: billing or payment problem
        - product_question: asking about a product
        - complaint: expressing dissatisfaction
        - general_inquiry: other questions
        
        Return ONLY a JSON with keys: "intent", "confidence" (0-100), "key_info"
        No other text."""),
        ("human", "{message}")
    ])
    | model
    | StrOutputParser()
)

messages = [
    "Where is my order #12345? It's been 5 days!",
    "I want to return the shoes I bought, they don't fit",
    "My credit card was charged twice for the same order",
    "Does the Samsung TV come with a wall mount?",
    "This is ridiculous, worst service ever!",
]

for msg in messages:
    result_str = intent_classifier.invoke({"message": msg})
    result = json.loads(result_str)
    print(f"Message: {msg[:50]}...")
    print(f"Intent: {result['intent']} (confidence: {result['confidence']}%)")
    print(f"Key info: {result['key_info']}\n")
```

---

### Mini Project 5: PDF Q&A System

```python
# Requires: pip install pypdf faiss-cpu langchain-openai
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_anthropic import ChatAnthropic
from langchain.chains import RetrievalQA

def build_pdf_qa_system(pdf_path: str):
    print(f"Loading {pdf_path}...")
    
    # Load PDF
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    print(f"  Loaded {len(documents)} pages")
    
    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = splitter.split_documents(documents)
    print(f"  Split into {len(chunks)} chunks")
    
    # Create searchable vector store
    print("  Creating search index...")
    vectorstore = FAISS.from_documents(chunks, OpenAIEmbeddings())
    
    # Build QA chain
    qa = RetrievalQA.from_chain_type(
        llm=ChatAnthropic(model="claude-3-haiku-20240307", temperature=0),
        chain_type="stuff",
        retriever=vectorstore.as_retriever(search_kwargs={"k": 4}),
        return_source_documents=True
    )
    
    print("  System ready!\n")
    return qa

# Use it
# qa_system = build_pdf_qa_system("your_document.pdf")
# result = qa_system.invoke({"query": "What is the main conclusion of this document?"})
# print(result["result"])
```

---

# PART 6 — LANGGRAPH (FROM SCRATCH)

---

## Chapter 28: What is a Graph? (Plain English) {#ch28}

### Not the Math Graph — The Flow Graph

When LangGraph says "graph", it means a **flow diagram** — a way to describe what steps happen and in what order.

```
A GRAPH has:
  ─ NODES: The steps/boxes (things that happen)
  ─ EDGES: The arrows (what leads to what)

Example (simple workflow graph):
  
  ┌──────────┐         ┌──────────────┐        ┌──────────┐
  │  START   │ ──────> │ Get Customer │ ──────> │ Answer   │
  └──────────┘         │   Question   │        │ Question │
                       └──────────────┘        └──────────┘
                                                     │
                                                     ▼
                                                  ┌──────┐
                                                  │  END │
                                                  └──────┘
```

### Conditional Edges (Decision Points)

The graph becomes powerful when you add decisions:

```
  ┌──────────┐     ┌───────────────────┐
  │  START   │ ──> │  AI thinks about  │
  └──────────┘     │    the question   │
                   └───────────────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
     [needs search]  [needs calculate]  [knows answer]
              │             │             │
              ▼             ▼             │
       ┌──────────┐  ┌──────────┐       │
       │  Search  │  │ Calculate│       │
       │   Web    │  │          │       │
       └──────────┘  └──────────┘       │
              │             │           │
              └──────┬──────┘           │
                     ▼                  │
              ┌──────────────┐          │
              │  AI processes│          │
              │   the result │ <────────┘
              └──────────────┘
                     │
              [done?] or [need more steps]
              │                    │
              ▼                    └───> (back to AI)
           ┌──────┐
           │  END │
           └──────┘
```

**THIS is what LangGraph does.** It lets you define this kind of flow for your agent, with decision points, loops, parallel paths, and more.

---

## Chapter 29: What is State? What is a Workflow? {#ch29}

### What is State?

State = **the information that flows through your graph and gets updated at each step.**

Think of it like a whiteboard in a meeting room. Everyone in the room (every node in the graph) can read from it and write to it.

```
INITIAL STATE (when user asks a question):
┌─────────────────────────────────────────────┐
│ STATE                                        │
│   messages: ["What is the GDP of India?"]   │
│   steps_taken: 0                            │
│   has_final_answer: False                   │
└─────────────────────────────────────────────┘

AFTER AI NODE RUNS:
┌─────────────────────────────────────────────┐
│ STATE                                        │
│   messages: ["What is GDP?",                │
│              "I need to search for this"]   │
│   steps_taken: 1                            │
│   has_final_answer: False                   │
└─────────────────────────────────────────────┘

AFTER SEARCH TOOL RUNS:
┌─────────────────────────────────────────────┐
│ STATE                                        │
│   messages: ["What is GDP?",                │
│              "I need to search for this",   │
│              "India GDP: $3.7 trillion"]    │
│   steps_taken: 2                            │
│   has_final_answer: False                   │
└─────────────────────────────────────────────┘

AFTER FINAL AI RESPONSE:
┌─────────────────────────────────────────────┐
│ STATE                                        │
│   messages: ["What is GDP?", ...,           │
│              "India's GDP is $3.7T"]        │
│   steps_taken: 3                            │
│   has_final_answer: True                    │
└─────────────────────────────────────────────┘
```

State is **shared memory for your workflow**. Each node reads the current state and can update it.

### What is a Workflow?

A workflow is the complete definition of your graph:
- Which nodes (steps) exist
- What order they run in
- When to use which path
- When to stop

```
WORKFLOW DEFINITION:
  Nodes:
    - "ai_agent": calls the LLM
    - "tools": runs any tool the LLM requested
    - "END": stop here
    
  Edges:
    - START → "ai_agent" (always start here)
    - "ai_agent" → "tools" (if AI wants to use a tool)
    - "ai_agent" → END (if AI has the final answer)
    - "tools" → "ai_agent" (after running tool, go back to AI)
```

---

## Chapter 30: LangGraph Concepts: Nodes, Edges, State {#ch30}

### Building Your First Graph — Step by Step

```python
from dotenv import load_dotenv
load_dotenv()

from typing import TypedDict, Annotated, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages

# ─────────────────────────────────────────────────
# STEP 1: DEFINE YOUR STATE
# TypedDict = a Python dict with defined structure
# ─────────────────────────────────────────────────
class MyState(TypedDict):
    # 'messages' is a list that accumulates (add_messages handles this)
    messages: Annotated[List[BaseMessage], add_messages]
    # 'step_count' is just a counter
    step_count: int

# ─────────────────────────────────────────────────
# STEP 2: DEFINE YOUR NODES
# A node is just a Python function that:
#   - Takes state as input
#   - Returns a dict of state updates
# ─────────────────────────────────────────────────
def greet_node(state: MyState) -> dict:
    """This node says hello"""
    user_message = state["messages"][-1].content
    response = AIMessage(f"Hello! You said: '{user_message}'. Processing...")
    return {
        "messages": [response],  # add_messages will append this
        "step_count": state.get("step_count", 0) + 1
    }

def farewell_node(state: MyState) -> dict:
    """This node says goodbye"""
    response = AIMessage(f"All done! Total steps: {state['step_count'] + 1}")
    return {
        "messages": [response],
        "step_count": state["step_count"] + 1
    }

# ─────────────────────────────────────────────────
# STEP 3: BUILD THE GRAPH
# ─────────────────────────────────────────────────
builder = StateGraph(MyState)

# Add nodes (name, function)
builder.add_node("greet", greet_node)
builder.add_node("farewell", farewell_node)

# Add edges (what connects to what)
builder.add_edge(START, "greet")       # Start goes to greet
builder.add_edge("greet", "farewell")  # Greet goes to farewell
builder.add_edge("farewell", END)      # Farewell is the last step

# Compile the graph (makes it runnable)
graph = builder.compile()

# ─────────────────────────────────────────────────
# STEP 4: RUN THE GRAPH
# ─────────────────────────────────────────────────
result = graph.invoke({
    "messages": [HumanMessage("I want to learn LangGraph!")],
    "step_count": 0
})

print("Final state messages:")
for msg in result["messages"]:
    role = "Human" if isinstance(msg, HumanMessage) else "AI"
    print(f"  {role}: {msg.content}")

print(f"\nTotal steps: {result['step_count']}")
```

### Conditional Edges (Decision Points)

```python
# Conditional edge: decides which node to go to based on state

def decide_next_step(state: MyState) -> str:
    """
    Router function: looks at state, returns NAME of next node
    """
    last_message = state["messages"][-1]
    
    # If the message asks about weather, go to weather node
    if "weather" in last_message.content.lower():
        return "weather_handler"
    
    # If it asks about time, go to time node
    elif "time" in last_message.content.lower():
        return "time_handler"
    
    # Otherwise, generic response
    else:
        return "generic_handler"

# Add conditional edge
builder.add_conditional_edges(
    "router_node",           # From this node
    decide_next_step,        # Use this function to decide
    {                        # Map return values to node names
        "weather_handler": "weather_node",
        "time_handler": "time_node",
        "generic_handler": "generic_node"
    }
)
```

---

## Chapter 31: Why LangGraph Instead of Just LangChain? {#ch31}

### LangChain's Limitation

LangChain's built-in agents are great for simple, linear tasks. But they struggle when you need:

```
WHAT BASIC LANGCHAIN AGENTS CAN'T DO EASILY:

1. CYCLES: "Keep searching until you find the answer"
   LangChain's chain goes A → B → C (linear, no loops)
   
2. HUMAN APPROVAL: "Pause and wait for human to approve this action"
   LangChain runs automatically, no easy pause mechanism
   
3. MULTIPLE AGENTS: "Research agent AND writing agent working together"
   Hard to coordinate multiple agents properly
   
4. SAVE & RESUME: "Save progress and continue later"
   No built-in persistence/checkpointing
   
5. COMPLEX STATE: "Track many pieces of information across steps"
   Hard to manage complex state in basic chains
```

### What LangGraph Adds

```
LANGGRAPH SOLVES THESE:

1. CYCLES: You define explicit loops in the graph
   ai_node → tool_node → ai_node → (until done) → END

2. HUMAN APPROVAL: interrupt_before=["dangerous_action_node"]
   Graph pauses, waits for human, then resumes

3. MULTIPLE AGENTS: Each agent is a subgraph
   supervisor_node routes between researcher_agent and writer_agent

4. SAVE & RESUME: Built-in checkpointing (MemorySaver, SQLiteSaver)
   Graph state auto-saved after every step

5. COMPLEX STATE: TypedDict with any fields you need
```

**Simple rule:**
- Simple chatbot or one-shot tasks → LangChain chains
- Loops, complex state, human interaction, multi-agent → LangGraph

---

## Chapter 32: Memory, Checkpointing, Human-in-the-Loop {#ch32}

### Memory in LangGraph

LangGraph distinguishes between:

**1. Within-conversation memory (Thread memory)**
```python
# Each conversation has a "thread_id"
# LangGraph saves the full state of that thread
# So you can ask follow-up questions

config1 = {"configurable": {"thread_id": "conversation-001"}}
result1 = app.invoke({"messages": [HumanMessage("My name is Priya")]}, config=config1)

# Later, same thread:
result2 = app.invoke({"messages": [HumanMessage("What's my name?")]}, config=config1)
# → "Your name is Priya" (it remembered!)

# Different thread — no memory:
config2 = {"configurable": {"thread_id": "conversation-002"}}
result3 = app.invoke({"messages": [HumanMessage("What's my name?")]}, config=config2)
# → "I don't know your name" (different thread, no memory)
```

**2. Cross-conversation memory (Long-term memory)**
```python
# Stored facts about a user that persist across all conversations
# Example: "User prefers formal language", "User is a Python developer"
# This requires a separate memory store (vector DB or SQL)
```

### Checkpointing — Save and Resume

```python
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver

# In-memory (lost when program ends — good for testing)
memory = MemorySaver()

# SQLite (persists to file — good for development)
memory = SqliteSaver.from_conn_string(":memory:")  # In-memory SQLite
memory = SqliteSaver.from_conn_string("agent_memory.db")  # Actual file

# Attach to graph
app = graph.compile(checkpointer=memory)

# Now every step is automatically saved
# If the program crashes mid-task, you can resume from the last checkpoint!
```

### Human-in-the-Loop

```python
from langgraph.graph import StateGraph, END, START

# Define the graph...
# ...

# Compile WITH interrupt
app = graph.compile(
    checkpointer=memory,
    interrupt_before=["execute_code"]  # Pause BEFORE this node runs
)

# Run it — will stop before execute_code
config = {"configurable": {"thread_id": "run-001"}}
result = app.invoke({"messages": [HumanMessage("Write and execute Python code to delete temp files")]}, config)

print("AGENT WANTS TO:")
# Inspect what's in the state — see the pending action
state = app.get_state(config)
print(state.values["messages"][-1].content)

# Human decides...
approval = input("\nApprove? (yes/no): ")

if approval.lower() == "yes":
    # Resume execution
    result = app.invoke(None, config)  # None = continue from where we paused
    print("Executed!")
else:
    print("Cancelled.")
```

---

## Chapter 33: Hands-On LangGraph — 4 Progressive Agents {#ch33}

### Agent 1: Simplest Possible Graph (Understand Structure)

```python
from dotenv import load_dotenv
load_dotenv()

from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]

model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)

def call_model(state: State):
    """The only node — just calls the model"""
    response = model.invoke(state["messages"])
    return {"messages": [response]}

# Build
graph = StateGraph(State)
graph.add_node("model", call_model)
graph.add_edge(START, "model")
graph.add_edge("model", END)
app = graph.compile()

# Run
result = app.invoke({"messages": [HumanMessage("What is 2 + 2?")]})
print(result["messages"][-1].content)  # "2 + 2 equals 4."
```

---

### Agent 2: Agent with Tools (The Core Loop)

```python
from dotenv import load_dotenv
load_dotenv()

from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

# Define tools
@tool
def get_weather(city: str) -> str:
    """Get weather for a city."""
    # Simulated
    weather_data = {
        "hyderabad": "32°C, Sunny, Humidity: 65%",
        "mumbai": "28°C, Humid, Humidity: 85%",
        "bangalore": "24°C, Cloudy, Humidity: 70%",
        "delhi": "35°C, Hot, Humidity: 40%",
    }
    return weather_data.get(city.lower(), f"Weather data not available for {city}")

@tool
def calculator(expression: str) -> str:
    """Calculate math expressions."""
    try:
        return str(eval(expression))
    except:
        return "Invalid expression"

# State
class State(TypedDict):
    messages: Annotated[list, add_messages]

# Model with tools
tools = [get_weather, calculator]
model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0).bind_tools(tools)

# Nodes
def agent_node(state: State):
    response = model.invoke(state["messages"])
    return {"messages": [response]}

def should_continue(state: State) -> str:
    """Route: does agent want to use tools or is it done?"""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "use_tools"
    return "done"

# Tool node (built-in, automatically runs the tools)
tool_node = ToolNode(tools)

# Build graph
graph = StateGraph(State)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "agent")
graph.add_conditional_edges("agent", should_continue, {
    "use_tools": "tools",
    "done": END
})
graph.add_edge("tools", "agent")  # After tools, go back to agent

app = graph.compile()

# Test it
from langchain_core.messages import HumanMessage

questions = [
    "What's the weather in Hyderabad and Bangalore?",
    "What is 15% of 48000?",
    "Compare weather in Mumbai and Delhi",
]

for q in questions:
    print(f"\nQ: {q}")
    result = app.invoke({"messages": [HumanMessage(q)]})
    print(f"A: {result['messages'][-1].content}")
```

---

### Agent 3: Agent with Memory (Multi-turn Conversation)

```python
from dotenv import load_dotenv
load_dotenv()

from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

class State(TypedDict):
    messages: Annotated[list, add_messages]

model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0.5)

def chat_node(state: State):
    messages = [SystemMessage("You are a friendly assistant. Remember context across messages.")] + state["messages"]
    response = model.invoke(messages)
    return {"messages": [response]}

# Build graph WITH checkpointing
graph = StateGraph(State)
graph.add_node("chat", chat_node)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# Same thread_id = same conversation
config = {"configurable": {"thread_id": "conversation-1"}}

print("Chat (type 'quit' to exit, 'new' for new conversation)")
print("="*50)

thread_num = 1
while True:
    user_input = input("\nYou: ").strip()
    
    if user_input.lower() == 'quit':
        break
    elif user_input.lower() == 'new':
        thread_num += 1
        config = {"configurable": {"thread_id": f"conversation-{thread_num}"}}
        print(f"[Started new conversation #{thread_num}]")
        continue
    
    result = app.invoke(
        {"messages": [HumanMessage(user_input)]},
        config=config
    )
    
    print(f"Bot: {result['messages'][-1].content}")
```

**Try this:** Tell it your name and favorite color, then say "new" to start a new conversation, and ask it your name again. In the new conversation, it won't know. In the original, it will!

---

### Agent 4: Research Agent (Complete Real-World Example)

```python
from dotenv import load_dotenv
load_dotenv()

from typing import TypedDict, Annotated, List
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

# ── TOOLS ───────────────────────────────────────
@tool
def search_web(query: str) -> str:
    """Search the web for current information."""
    # In production: use SerpAPI, Tavily, or DuckDuckGo API
    # For demo: simulated results
    demo_db = {
        "langchain": "LangChain is an open-source framework for building LLM applications. Latest version: 0.3.x",
        "langgraph": "LangGraph is built on top of LangChain for stateful multi-agent workflows. Released in early 2024.",
        "anthropic": "Anthropic is an AI safety company founded in 2021. Their latest model is Claude 3.5 Sonnet.",
        "openai": "OpenAI created GPT-4 and ChatGPT. Latest model: GPT-4o (2024).",
    }
    for key, value in demo_db.items():
        if key in query.lower():
            return f"Search results for '{query}': {value}"
    return f"Search results for '{query}': No specific results found. Try a more specific query."

@tool
def get_word_count(text: str) -> str:
    """Count words in text."""
    return f"{len(text.split())} words"

# ── STATE ─────────────────────────────────────────
class ResearchState(TypedDict):
    messages: Annotated[list, add_messages]
    topic: str
    search_count: int

# ── MODEL ─────────────────────────────────────────
tools = [search_web, get_word_count]
model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0).bind_tools(tools)

SYSTEM_PROMPT = """You are a research assistant. 
When given a topic, search for information at least 2-3 times to gather comprehensive data.
After gathering enough information, write a well-structured research summary.
Format your final answer with: Overview, Key Facts, and Conclusion sections."""

# ── NODES ──────────────────────────────────────────
def researcher(state: ResearchState):
    messages = [SystemMessage(SYSTEM_PROMPT)] + state["messages"]
    response = model.invoke(messages)
    return {
        "messages": [response],
        "search_count": state.get("search_count", 0)
    }

def update_search_count(state: ResearchState):
    """Track how many searches were done"""
    return {"search_count": state.get("search_count", 0) + 1}

# ── ROUTING ────────────────────────────────────────
def route(state: ResearchState) -> str:
    last_msg = state["messages"][-1]
    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        return "search"
    return "done"

# ── BUILD GRAPH ────────────────────────────────────
tool_node = ToolNode(tools)

graph = StateGraph(ResearchState)
graph.add_node("researcher", researcher)
graph.add_node("tools", tool_node)

graph.add_edge(START, "researcher")
graph.add_conditional_edges("researcher", route, {
    "search": "tools",
    "done": END
})
graph.add_edge("tools", "researcher")

app = graph.compile(checkpointer=MemorySaver())

# ── RUN ────────────────────────────────────────────
topic = "LangGraph and LangChain"
print(f"\n🔍 Researching: {topic}")
print("="*50)

config = {"configurable": {"thread_id": f"research-{topic[:20]}"}}

result = app.invoke({
    "messages": [HumanMessage(f"Research this topic and write a comprehensive summary: {topic}")],
    "topic": topic,
    "search_count": 0
}, config=config)

print("\n📄 RESEARCH REPORT:")
print(result["messages"][-1].content)
```

---

# PART 7 — MCP (MODEL CONTEXT PROTOCOL)

---

## Chapter 34: What Problem Does MCP Solve? {#ch34}

### The Problem: Every Integration is Custom

Imagine you're building an AI assistant. Your users want it to:
- Read/write files
- Query their database
- Search their Slack messages
- Access their Google Calendar
- Look up GitHub issues

**Without MCP:**
```
For each tool, you need to:
1. Learn that tool's specific API
2. Write custom integration code
3. Maintain it when the API changes
4. Rewrite it if you switch AI providers

Result: 5 tools × N AI systems = lots of duplicate, messy code
```

**With MCP:**
```
MCP is a STANDARD PROTOCOL that any AI can use to connect to any tool.

Tool developers (file system, Slack, GitHub) write ONE MCP server.
AI developers (Claude, GPT) implement ONE MCP client.

Any AI + Any tool = it just works (like USB).

5 tools × N AI systems = 5 + N (not 5×N)
```

### The USB Port Analogy

```
BEFORE USB (old world):
  Every device had its own connector.
  Printers: parallel port
  Keyboards: PS/2
  Mice: serial port
  Cameras: proprietary connectors
  
  Every device needed a different port on your computer.
  
AFTER USB:
  One standard connector.
  Any USB device works with any USB port.
  Plug and play.

MCP = USB for AI tools.
  MCP client = the USB port on your computer (in the AI)
  MCP server = any USB device (a tool/service)
  Protocol = the USB standard (MCP specification)
```

---

## Chapter 35: What is a Server? Client? (Plain English) {#ch35}

### Server and Client

These words come up constantly in tech. Let's make them clear:

```
CLIENT = The one who ASKS for things, makes requests
SERVER = The one who PROVIDES things, fulfills requests

In a restaurant:
  Client (you) = "I'll have the butter chicken please"
  Server (waiter + kitchen) = "Here you go!"

In web browsing:
  Client (your browser) = "Give me the homepage of flipkart.com"
  Server (Flipkart's computer) = "Here is the HTML for the homepage"

In AI context:
  Client (your AI agent) = "Use the search tool with query 'india gdp'"
  Server (MCP search server) = "Here are the search results: ..."
```

### Why "Server" When It's Just Your Local Machine?

In MCP, when you "run an MCP server", it doesn't mean a computer in a data center. It's often just a Python program running on your own laptop.

```
YOUR LAPTOP:
  ┌─────────────────────────────────────────────────┐
  │                                                  │
  │  ┌───────────────┐     talks to    ┌──────────┐ │
  │  │  Your AI App  │ <────────────> │  MCP     │ │
  │  │  (the client) │    MCP protocol │  Server  │ │
  │  └───────────────┘                │  (tool)  │ │
  │                                   └──────────┘ │
  │                                                  │
  └─────────────────────────────────────────────────┘

Both running on same machine! "Server" just means "the one providing the service."
```

---

## Chapter 36: MCP Concepts: Tools, Resources, Prompts {#ch36}

MCP has three types of things a server can provide:

### 1. Tools (Actions the AI can call)

```python
# A tool is a function the AI can invoke
# Example: file system tool

@mcp.tool()
def read_file(path: str) -> str:
    """Read contents of a file at the given path."""
    with open(path, 'r') as f:
        return f.read()

@mcp.tool()
def write_file(path: str, content: str) -> str:
    """Write content to a file."""
    with open(path, 'w') as f:
        f.write(content)
    return f"Written to {path}"

# The AI can call: read_file("/home/user/notes.txt")
# Or: write_file("/home/user/report.txt", "Report content here")
```

### 2. Resources (Data the AI can read)

```python
# Resources are like files or data sources the AI can access
# Think of them as a file system the AI can browse

@mcp.resource("file://{path}")
def get_file_resource(path: str) -> str:
    """Provide file content as a resource."""
    return open(path).read()

@mcp.resource("database://customers/{customer_id}")
def get_customer(customer_id: str) -> str:
    """Get customer data from database."""
    # Query database
    return json.dumps({"name": "Ravi", "email": "ravi@example.com"})
```

### 3. Prompts (Pre-built prompt templates)

```python
# Prompts are reusable templates the AI can use
@mcp.prompt()
def analyze_code_prompt(code: str, language: str) -> str:
    """Template for code analysis"""
    return f"""
    Please analyze this {language} code:
    
    ```{language}
    {code}
    ```
    
    Check for: bugs, security issues, performance problems, style issues.
    Provide specific line references.
    """
```

---

## Chapter 37: Hands-On — Build Your Own MCP Server {#ch37}

### Installation

```bash
pip install mcp
```

### A Simple MCP Server

```python
# file: my_mcp_server.py
import json
import os
from datetime import datetime
from mcp.server import Server
from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types

# Create the server
app = Server("my-tools-server")

# ── TOOL 1: Get current time ──────────────────────
@app.list_tools()
async def list_tools() -> list[types.Tool]:
    """Tell the AI what tools are available"""
    return [
        types.Tool(
            name="get_time",
            description="Get the current date and time",
            inputSchema={
                "type": "object",
                "properties": {},  # No inputs needed
                "required": []
            }
        ),
        types.Tool(
            name="read_file",
            description="Read a text file's contents",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path to the file to read"
                    }
                },
                "required": ["path"]
            }
        ),
        types.Tool(
            name="list_directory",
            description="List files in a directory",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Directory path to list"
                    }
                },
                "required": ["path"]
            }
        ),
        types.Tool(
            name="write_note",
            description="Save a note to a file",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["filename", "content"]
            }
        ),
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Run the requested tool"""
    
    if name == "get_time":
        now = datetime.now()
        return [types.TextContent(
            type="text",
            text=f"Current time: {now.strftime('%A, %B %d, %Y at %H:%M:%S')}"
        )]
    
    elif name == "read_file":
        path = arguments.get("path")
        if not os.path.exists(path):
            return [types.TextContent(type="text", text=f"Error: File not found: {path}")]
        with open(path, 'r') as f:
            content = f.read()
        return [types.TextContent(type="text", text=content)]
    
    elif name == "list_directory":
        path = arguments.get("path", ".")
        if not os.path.isdir(path):
            return [types.TextContent(type="text", text=f"Error: Not a directory: {path}")]
        files = os.listdir(path)
        return [types.TextContent(
            type="text",
            text=f"Files in {path}:\n" + "\n".join(f"  - {f}" for f in sorted(files))
        )]
    
    elif name == "write_note":
        filename = arguments.get("filename")
        content = arguments.get("content")
        notes_dir = "notes"
        os.makedirs(notes_dir, exist_ok=True)
        filepath = os.path.join(notes_dir, filename)
        with open(filepath, 'w') as f:
            f.write(content)
        return [types.TextContent(type="text", text=f"Note saved to {filepath}")]
    
    else:
        return [types.TextContent(type="text", text=f"Unknown tool: {name}")]

# ── RUN THE SERVER ────────────────────────────────
async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="my-tools-server",
                server_version="0.1.0",
                capabilities=app.get_capabilities(
                    notification_options=None,
                    experimental_capabilities={}
                )
            )
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

### Testing Your MCP Server

```python
# file: test_mcp_client.py
# Simple test client to verify your server works

import asyncio
import subprocess
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_server():
    print("Connecting to MCP server...")
    
    server_params = StdioServerParameters(
        command="python",
        args=["my_mcp_server.py"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize
            await session.initialize()
            print("Connected!")
            
            # List available tools
            tools = await session.list_tools()
            print(f"\nAvailable tools: {[t.name for t in tools.tools]}")
            
            # Test get_time
            result = await session.call_tool("get_time", {})
            print(f"\nTime: {result.content[0].text}")
            
            # Test list_directory
            result = await session.call_tool("list_directory", {"path": "."})
            print(f"\nDirectory:\n{result.content[0].text}")
            
            # Test write_note
            result = await session.call_tool("write_note", {
                "filename": "test_note.txt",
                "content": "This is a test note created by MCP!"
            })
            print(f"\nWrite result: {result.content[0].text}")
            
            # Test read_file
            result = await session.call_tool("read_file", {"path": "notes/test_note.txt"})
            print(f"\nRead result: {result.content[0].text}")

asyncio.run(test_server())
```

---

## Chapter 38: Connect MCP to LangGraph {#ch38}

```python
# file: langgraph_with_mcp.py
from dotenv import load_dotenv
load_dotenv()

import asyncio
from typing import TypedDict, Annotated
from langchain_core.messages import HumanMessage
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_core.tools import tool

# Convert MCP tools to LangChain tools
async def get_mcp_tools():
    server_params = StdioServerParameters(
        command="python",
        args=["my_mcp_server.py"]
    )
    
    tools = []
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            mcp_tools = await session.list_tools()
            
            for mcp_tool in mcp_tools.tools:
                # Create a LangChain tool that calls the MCP tool
                tool_name = mcp_tool.name
                tool_desc = mcp_tool.description
                
                # We'll create a simple wrapper
                async def call_mcp_tool(tool_name=tool_name, **kwargs):
                    async with stdio_client(server_params) as (r, w):
                        async with ClientSession(r, w) as sess:
                            await sess.initialize()
                            result = await sess.call_tool(tool_name, kwargs)
                            return result.content[0].text
                
                tools.append({
                    "name": tool_name,
                    "description": tool_desc,
                    "func": call_mcp_tool
                })
    
    return tools

# For a simpler demonstration, let's create LangChain tools 
# that internally call our MCP server
import subprocess
import json

def call_mcp_tool_sync(tool_name: str, arguments: dict) -> str:
    """Synchronously call an MCP tool"""
    # In production, you'd use a proper async approach
    # This is a simplified demo
    import tempfile, os
    
    # Write a small script that calls the MCP server
    # For demo purposes, we'll just implement the tools directly
    if tool_name == "get_time":
        from datetime import datetime
        return datetime.now().strftime("%A, %B %d, %Y at %H:%M:%S")
    elif tool_name == "list_directory":
        path = arguments.get("path", ".")
        files = os.listdir(path)
        return f"Files in {path}:\n" + "\n".join(f"  - {f}" for f in sorted(files))
    elif tool_name == "write_note":
        os.makedirs("notes", exist_ok=True)
        filepath = f"notes/{arguments['filename']}"
        with open(filepath, 'w') as f:
            f.write(arguments['content'])
        return f"Note saved to {filepath}"
    elif tool_name == "read_file":
        try:
            with open(arguments['path'], 'r') as f:
                return f.read()
        except FileNotFoundError:
            return f"File not found: {arguments['path']}"

# Create LangChain tools wrapping MCP
@tool
def get_current_time() -> str:
    """Get the current date and time using MCP file system server."""
    return call_mcp_tool_sync("get_time", {})

@tool
def list_files(path: str = ".") -> str:
    """List files in a directory using MCP server."""
    return call_mcp_tool_sync("list_directory", {"path": path})

@tool
def save_note(filename: str, content: str) -> str:
    """Save a note to a file using MCP server."""
    return call_mcp_tool_sync("write_note", {"filename": filename, "content": content})

@tool
def read_file(path: str) -> str:
    """Read a file using MCP server."""
    return call_mcp_tool_sync("read_file", {"path": path})

# Now build a LangGraph agent with these MCP-backed tools
class State(TypedDict):
    messages: Annotated[list, add_messages]

tools = [get_current_time, list_files, save_note, read_file]
model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0).bind_tools(tools)

def agent(state: State):
    response = model.invoke(state["messages"])
    return {"messages": [response]}

def route(state: State) -> str:
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return "end"

tool_node = ToolNode(tools)

graph = StateGraph(State)
graph.add_node("agent", agent)
graph.add_node("tools", tool_node)
graph.add_edge(START, "agent")
graph.add_conditional_edges("agent", route, {"tools": "tools", "end": END})
graph.add_edge("tools", "agent")

app = graph.compile()

# Test
print("Testing LangGraph Agent with MCP Tools\n" + "="*50)

tests = [
    "What time is it right now?",
    "List the files in the current directory",
    "Save a note called 'ai_learning.txt' with the content 'I am learning about AI agents!'",
]

for question in tests:
    print(f"\nQ: {question}")
    result = app.invoke({"messages": [HumanMessage(question)]})
    print(f"A: {result['messages'][-1].content}")
```

---

# PART 8 — PUTTING IT ALL TOGETHER

---

## Chapter 39: Build a Full Research Agent {#ch39}

This final project combines everything you've learned:

```python
# complete_research_agent.py
from dotenv import load_dotenv
load_dotenv()

from typing import TypedDict, Annotated, List
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
import json
from datetime import datetime

# ══════════════════════════════════════════════════════════
# TOOLS
# ══════════════════════════════════════════════════════════
@tool
def search_web(query: str) -> str:
    """
    Search the web for information about any topic.
    Use this for current events, facts, statistics, and research.
    """
    # In production: use Tavily, SerpAPI, or DuckDuckGo API
    # Simulated for this guide
    knowledge_base = {
        "artificial intelligence": """
            AI has seen explosive growth in 2024. Key developments:
            - Claude 3.5 Sonnet released by Anthropic (June 2024)
            - GPT-4o released by OpenAI (May 2024)  
            - AI agents becoming mainstream
            - Enterprise AI adoption accelerating
            - Key players: OpenAI, Anthropic, Google DeepMind, Meta AI
        """,
        "langchain": """
            LangChain 0.3 released in September 2024.
            Major features: Improved LCEL, better streaming, LangGraph integration.
            Community: 90,000+ GitHub stars.
            Used by thousands of companies for RAG and agent systems.
        """,
        "india tech industry": """
            India's tech industry in 2024:
            - IT exports: $245 billion in FY2024
            - 5.4 million IT professionals
            - Key hubs: Bangalore, Hyderabad, Pune, Chennai
            - AI startups: 3,000+ AI startups funded
            - Government initiatives: IndiaAI Mission ($1.25B)
        """,
    }
    
    for key in knowledge_base:
        if any(word in query.lower() for word in key.split()):
            return knowledge_base[key].strip()
    
    return f"Searching for '{query}'... Results: This topic requires more specific information. Consider narrowing your search."

@tool
def calculate(expression: str) -> str:
    """
    Calculate mathematical expressions.
    Examples: '245 * 1.12', 'sqrt(144)', '(100 - 85) / 100 * 100'
    """
    import math
    safe_math = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
    safe_math['abs'] = abs
    safe_math['round'] = round
    try:
        result = eval(expression, {"__builtins__": {}}, safe_math)
        return f"{expression} = {result}"
    except Exception as e:
        return f"Calculation error: {e}"

@tool
def save_to_file(filename: str, content: str) -> str:
    """
    Save content to a file. Use this to save research results.
    The filename should end in .md for reports.
    """
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    return f"✅ Saved to {filename}"

@tool
def get_current_date() -> str:
    """Get today's date and time."""
    return datetime.now().strftime("Today is %A, %B %d, %Y at %H:%M")

# ══════════════════════════════════════════════════════════
# STATE
# ══════════════════════════════════════════════════════════
class ResearchState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    topic: str
    iteration: int
    max_iterations: int

# ══════════════════════════════════════════════════════════
# NODES
# ══════════════════════════════════════════════════════════
tools_list = [search_web, calculate, save_to_file, get_current_date]
model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0).bind_tools(tools_list)

RESEARCH_SYSTEM = """You are an expert research assistant.

RESEARCH PROCESS:
1. Get today's date first
2. Search for the topic broadly
3. Search for specific angles (stats, recent developments, examples)
4. After 3+ searches, compile a comprehensive report
5. Save the report to a .md file
6. Provide a summary to the user

REPORT FORMAT (when writing final report):
# Research Report: [Topic]
*Generated on: [date]*

## Executive Summary
[2-3 sentence overview]

## Key Findings
- [Finding with source context]
- [Finding with data/stats]
- [Finding with implications]

## Recent Developments (2024)
[Latest news and trends]

## Key Statistics
[Important numbers, cite searches]

## Conclusion
[What this means, what to watch]

---
Always cite that you found this via web search.
Be factual, objective, and thorough.
"""

def research_agent(state: ResearchState):
    messages = [SystemMessage(RESEARCH_SYSTEM)] + state["messages"]
    response = model.invoke(messages)
    return {
        "messages": [response],
        "iteration": state.get("iteration", 0) + 1
    }

def route(state: ResearchState) -> str:
    last = state["messages"][-1]
    
    # Safety: don't loop forever
    if state.get("iteration", 0) >= state.get("max_iterations", 15):
        return "done"
    
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "use_tools"
    
    return "done"

# ══════════════════════════════════════════════════════════
# BUILD AND COMPILE GRAPH
# ══════════════════════════════════════════════════════════
tool_node = ToolNode(tools_list)
memory = MemorySaver()

graph = StateGraph(ResearchState)
graph.add_node("researcher", research_agent)
graph.add_node("tools", tool_node)

graph.add_edge(START, "researcher")
graph.add_conditional_edges("researcher", route, {
    "use_tools": "tools",
    "done": END
})
graph.add_edge("tools", "researcher")

research_app = graph.compile(checkpointer=memory)

# ══════════════════════════════════════════════════════════
# RUN IT
# ══════════════════════════════════════════════════════════
def run_research(topic: str):
    print(f"\n{'='*60}")
    print(f"🔍 RESEARCHING: {topic}")
    print(f"{'='*60}\n")
    
    config = {"configurable": {"thread_id": f"research-{topic[:20].replace(' ', '-')}"}}
    
    result = research_app.invoke({
        "messages": [HumanMessage(
            f"Please research this topic thoroughly and write a comprehensive report: {topic}"
        )],
        "topic": topic,
        "iteration": 0,
        "max_iterations": 15
    }, config=config)
    
    final_answer = result["messages"][-1].content
    print("\n📄 RESEARCH COMPLETE:")
    print(final_answer)
    
    return final_answer

if __name__ == "__main__":
    topic = input("\nWhat topic should I research? ").strip()
    if not topic:
        topic = "Artificial Intelligence in 2024"
    
    run_research(topic)
```

---

## Chapter 40: Your Learning Roadmap — Week by Week {#ch40}

```
WEEK 1 — FOUNDATIONS (Before any code)
───────────────────────────────────────
Goal: Understand what everything IS

□ Read Chapters 1-4 (AI, ML, Deep Learning, NLP)
□ Do exercises in Chapter 5 (NLTK/spaCy)
□ Read Chapters 6-10 (Transformers, LLMs, "Model")
□ Do exercises in Chapter 11 (HuggingFace)

Milestone: Can explain "what is a model", "what is NLP",
           "what is a transformer" without looking it up.

WEEK 2 — TALKING TO LLMs
──────────────────────────
Goal: Get comfortable calling LLMs

□ Set up environment (Chapter 12 — API keys, .env)
□ Read Chapters 12-15 (APIs, tokens, prompts, messages)
□ Do ALL exercises in Chapter 16
□ Build a chatbot that you're proud of

Milestone: Can call an LLM, use system prompts,
           build a simple multi-turn chatbot.

WEEK 3 — UNDERSTANDING AGENTS
───────────────────────────────
Goal: Understand what makes something an "agent"

□ Read Chapters 17-20 (agents, tools, ReAct, patterns)
□ Do Chapter 21 exercises (watch agent think)
□ Write 3 different tools yourself
□ Build your own agent loop from scratch (without LangGraph)

Milestone: Can explain the difference between an LLM and an agent.
           Built a working (simple) agent manually.

WEEK 4 — LANGCHAIN
────────────────────
Goal: Master LangChain's building blocks

□ Read Chapters 22-26 (LangChain components, RAG)
□ Complete ALL 5 Mini Projects in Chapter 27
□ Build a RAG system over your own documents (try a PDF you have)

Milestone: Can build chains, use prompt templates,
           parse structured output, build a RAG system.

WEEK 5 — LANGGRAPH
────────────────────
Goal: Build real agents with LangGraph

□ Read Chapters 28-32 (graphs, state, workflow, memory)
□ Build all 4 agents in Chapter 33 (understand each one)
□ Add memory to Agent 3 and test it with a real conversation

Milestone: Can define state, build nodes, add conditional edges,
           use checkpointing.

WEEK 6 — MCP
─────────────
Goal: Build and connect MCP servers

□ Read Chapters 34-37 (MCP concepts + build server)
□ Build the MCP server from Chapter 37
□ Test it with the client
□ Connect it to LangGraph (Chapter 38)

Milestone: Built a working MCP server. Connected it to an agent.

WEEK 7-8 — BUILD SOMETHING REAL
─────────────────────────────────
Goal: Build a complete project you can show

Ideas:
  - Customer support agent for a fictional product
  - Research assistant for a topic you care about
  - Code review agent (reads GitHub files)
  - Personal assistant with calendar + notes
  - Job application helper (reads JD + resume, gives advice)

Use the complete research agent from Chapter 39 as template.
Add real tools (Tavily API for real search, etc.)
Deploy it (FastAPI endpoint, simple CLI, or Gradio UI)

WEEK 9-10 — GO DEEPER
───────────────────────
Pick one of these to specialize in:
  □ Production: error handling, LangSmith, async, cost optimization
  □ Multi-agent: build a supervisor + specialist agents system
  □ RAG: build a production RAG system with real documents
  □ Open source models: run Llama 3 locally with Ollama
```

### Resources

| Resource | What You'll Learn | Free? |
|----------|------------------|-------|
| **LangGraph docs** — langchain-ai.github.io/langgraph | Official tutorials | ✅ |
| **LangChain docs** — python.langchain.com | Official docs | ✅ |
| **MCP docs** — modelcontextprotocol.io | MCP deep dive | ✅ |
| **HuggingFace course** — huggingface.co/learn | Transformers from scratch | ✅ |
| **fast.ai** — fast.ai | Deep learning, practical | ✅ |
| **Anthropic cookbook** — github.com/anthropics/anthropic-cookbook | Claude-specific patterns | ✅ |
| **LangChain cookbook** — github.com/langchain-ai/langchain | Real code examples | ✅ |
| **LangSmith** — smith.langchain.com | Debug your agents visually | Free tier |

### YouTube Channels
- **LangChain official** — tutorials for every new release
- **Sam Witteveen** — deep technical dives
- **AI Jason** — practical agent builds

---

## Common Mistakes and How to Avoid Them

```
MISTAKE 1: Skipping the fundamentals
  ❌ "I'll just copy agent code from the internet"
  ✅ Build the agent loop manually first (Chapter 21)
     so you understand what LangGraph is abstracting

MISTAKE 2: Bad system prompts
  ❌ System prompt: "You are a helpful assistant"
  ✅ System prompt: Specific role, rules, format, constraints
     Test different system prompts — they matter enormously

MISTAKE 3: Not handling tool errors
  ❌ tool_func() → crashes if API is down
  ✅ try/except in every tool, return error message as string
     Agent can handle "Search failed: timeout" gracefully

MISTAKE 4: No iteration limit
  ❌ Agent loops forever on a hard problem, racks up API costs
  ✅ max_iterations = 15, check in routing function

MISTAKE 5: Ignoring token costs
  ❌ Sending 50,000-token system prompt on every call
  ✅ Keep system prompt lean, use RAG for knowledge
     Use smaller models (Haiku) for testing

MISTAKE 6: Hardcoding API keys
  ❌ api_key = "sk-ant-abc123..."  # In your code
  ✅ Always .env + python-dotenv, always .gitignore the .env

MISTAKE 7: Not testing tools in isolation
  ❌ Build whole agent, test all at once, can't find bugs
  ✅ Test each tool function independently first:
     print(my_tool.invoke({"query": "test"}))

MISTAKE 8: Jumping to multi-agent before single agent works
  ❌ Building supervisor + 3 sub-agents as first project
  ✅ Make one agent work really well first

MISTAKE 9: State that's too complex
  ❌ State with 20 fields, most never used
  ✅ Start with just 'messages'. Add fields only when needed.

MISTAKE 10: Not reading error messages
  ❌ Error → search StackOverflow immediately
  ✅ Read the FULL error message. It usually tells you exactly
     what's wrong. LangGraph errors are especially clear.
```

---

## The Mental Model — Everything in One Picture

```
    ┌─────────────────────────────────────────────────────────────┐
    │                   YOUR AI AGENT SYSTEM                       │
    │                                                              │
    │   ┌─────────────────────────────────────────────────────┐   │
    │   │                     LANGGRAPH                        │   │
    │   │           (Controls the flow / workflow)             │   │
    │   │                                                      │   │
    │   │   [START] ──> [AGENT NODE] ──> [TOOL NODE] ──> ...  │   │
    │   │                    │                │               │   │
    │   │              reads/writes      uses tools           │   │
    │   │                    │                                 │   │
    │   │              ┌─────▼─────┐                          │   │
    │   │              │   STATE   │                          │   │
    │   │              │ {messages,│                          │   │
    │   │              │  memory,  │                          │   │
    │   │              │  data...} │                          │   │
    │   │              └───────────┘                          │   │
    │   └─────────────────────────────────────────────────────┘   │
    │                         │                                    │
    │              ┌──────────▼──────────┐                        │
    │              │      LANGCHAIN       │                        │
    │              │  (The connective     │                        │
    │              │   tissue)            │                        │
    │              │  - Model wrapper     │                        │
    │              │  - Prompt templates  │                        │
    │              │  - Output parsers    │                        │
    │              │  - Document loaders  │                        │
    │              │  - RAG pipeline      │                        │
    │              └──────────┬──────────┘                        │
    │                         │                                    │
    │              ┌──────────▼──────────┐                        │
    │              │        LLM           │                        │
    │              │  (Claude, GPT-4,     │                        │
    │              │   Gemini...)         │                        │
    │              │  The brain —         │                        │
    │              │  trained transformer │                        │
    │              │  that predicts text  │                        │
    │              └──────────┬──────────┘                        │
    │                         │                                    │
    │   ┌─────────────────────▼───────────────────────────────┐   │
    │   │                      MCP                             │   │
    │   │       (Standard protocol for connecting to tools)    │   │
    │   │                                                      │   │
    │   │   [File System] [Database] [Slack] [GitHub] [...]    │   │
    │   └─────────────────────────────────────────────────────┘   │
    └─────────────────────────────────────────────────────────────┘

BOTTOM LINE:
  NLP           = The field of making computers understand language
  Transformers  = The architecture that made modern AI possible
  LLM           = A huge transformer trained on text (the brain)
  Tools         = Python functions the AI can call
  Agent         = LLM + Tools + a Loop
  LangChain     = Makes it easy to build with LLMs (the plumbing)
  LangGraph     = Makes agent flows controllable (the workflow engine)
  MCP           = Standard for connecting AI to any tool (the USB standard)
  State         = Shared memory across your agent's workflow
  Graph         = A flowchart for your agent
  RAG           = Giving AI access to YOUR documents
  Embedding     = Converting text to numbers that capture meaning
  Checkpointing = Auto-saving your agent's progress
```

---

*This guide starts from the very beginning — AI, ML, NLP, transformers — and takes you all the way to building production-grade AI agents with LangChain, LangGraph, and MCP. Work through it in order. Do every exercise. Build every project. After this, you'll not only understand what these tools are, but why they exist and how to build with them confidently.*

---

**Covers:** Python, NLTK, spaCy, HuggingFace Transformers, Anthropic API, OpenAI API, LangChain 0.3, LangGraph 0.2, MCP 1.0  
**Last updated for:** 2025
