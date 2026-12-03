# Day 4 · Thursday 3 December 2026 · Answer

**Anchor talk (10:00, remote):** Evaluating language models in Yoruba, Igbo and Hausa: lessons from IrokoBench (Inioluwa Atanda)

**Project clinic (12:30):** prepare your assistant's safety words and "not sure" message

| Lab | Time | Notebook | Open |
| --- | --- | --- | --- |
| 4A: Search, prompting and retrieval | 10:40 to 12:10 | `lab-a-search-and-prompts.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/UCREL/AI4Impact2026/blob/main/day4-answer/lab-a-search-and-prompts.ipynb) |
| 4B: Answer (project step 4) | 14:00 to 15:30 | `lab-b-assistant.ipynb` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/UCREL/AI4Impact2026/blob/main/day4-answer/lab-b-assistant.ipynb) |

**In Lab 4A:** keyword and similarity search in English and Igbo; AI that works where the internet does not (Dr John Vidler); write clear prompts and spot invented answers; compare three kinds of system on the same questions.

**In Lab 4B:** assemble your assistant: detect the language, route the question, expand it with your glossary, find the best answer and reply with its source, or say "I'm not sure".

**What your group produces today:** a working assistant and `assistant_config.json`. Save it twice (Drive and USB stick): Friday's tests rebuild your assistant from this file.

**Bring from Days 1 to 3:** your `knowledge_base.csv`, `glossary.csv` and `fact_cards.csv`.

Both notebooks run without internet except the cells marked ⭐ STRETCH.

## Data

| File | What it holds | Source and licence |
| --- | --- | --- |
| `data/search_questions.csv` | 60 practice questions in English and Igbo, each linked to the knowledge base row that answers it | Written from the checked starter knowledge bases; AI for Impact team, CC BY 4.0 |
| `data/prompt_outputs.csv` | 10 model answers to judge as "supported" or "invented", with the answer key | AI for Impact team, CC BY 4.0 |
| `data/three_systems.csv` | The questions and scoring sheet for comparing three kinds of system | AI for Impact team, CC BY 4.0 |
| `data/library_cards.csv`, `data/library_slips.csv` | 30 answer cards and 10 question slips for the library game (printed) | From the starter knowledge bases; AI for Impact team, CC BY 4.0 |
