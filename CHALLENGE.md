# Life Science Data Analysis Agent Challenge

## Overview

Build an AI-powered agent that analyses life science datasets and answers scientific questions. You will receive a benchmark dataset containing real research data and 50 questions with known answers, allowing you to measure your agent's accuracy.

**Time expectation:** 4–8 hours (AI-assisted coding tools are permitted)

---

## Resources

- **Questions:** [https://drive.google.com/file/d/1ahxg_LWia2IwdWRi0PkQtZt3QtBDS77q/view?usp=sharing]
- **Data:** [https://drive.google.com/file/d/1IymOoJNkf_S5jFH5IGOnZCUZsg6WhmMs/view?usp=sharing] (~4GB)

---

## The Task

Build an agent that:

1. **Loads data** — Parses the relevant files for a given question
2. **Interprets the question** — Understands what analysis is being requested
3. **Executes the analysis** — Runs appropriate statistical or computational methods
4. **Returns an answer** — Produces a result that can be validated against the expected answer

The benchmark covers a range of bioinformatics and biostatistics tasks including differential expression analysis, statistical testing, regression, genomic variant analysis, phylogenetics, and more.

---

## Objectives

### Core

- Agent accepts a question and data folder, returns an answer
- Runnable via CLI or script
- Report your accuracy against the benchmark (e.g., "28/50 correct")

### Bonus

- Handle a broad range of question types with appropriate methods
- Ask clarifying questions when a request is ambiguous
- Produce intermediate reasoning or show working
- Generate visualisations where relevant
- Robust error handling and recovery
- Thoughtful analysis of failure cases

---

## Deliverables

1. **Source code** with setup instructions
2. **Results file** mapping question ID to your agent's answer
3. **Accuracy score**
4. **Short write-up** covering:
   - Your approach and architecture
   - Trade-offs given time constraints
   - Failure analysis — which questions failed and why?
   - What you would improve with more time

---

## Technical Notes

- **Language:** Python 3.10+
- **LLM:** Your choice
- **Framework:** Your choice
- **Libraries:** Standard scientific Python stack expected (pandas, scipy, statsmodels, scikit-learn, etc.)

---

## Questions?

If anything is unclear, please reach out.

Good luck!
