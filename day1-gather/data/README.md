# Day 1 data

| File | What it holds | Source and licence |
| --- | --- | --- |
| `demo_questions.csv` | 60 everyday questions (market, weather, transport, school) in English and Igbo | Written by the AI for Impact team, CC BY 4.0. Igbo is a draft until `igbo_checked` is `yes` |
| `parallel_sample.csv` | 500 English sentences from news stories with Igbo translations, 5 to 30 English words each, from the en-ibo development set | MAFAND-MT, Adelani et al. (2022), "A Few Thousand Translations Go a Long Way! Leveraging Pre-trained Models for African News Translation", NAACL 2022. CC BY-NC 4.0 (non-commercial use only) |
| `sector_topics.csv` | 5 or 6 suggested topics for each of the six groups (health, agriculture, education, language, microfinance, environment), in English and Igbo | AI for Impact team, CC BY 4.0. Igbo labels are drafts |
| `uzondu_customer_questions.csv` | 40 questions that Uzondu Microfinance Bank customers typically ask, in four sections (accounts; deposits and transfers; mobile banking; loans and savings). `answered_by` names the starter row that already answers a question; blank means no row does yet. For the Livelihoods and microfinance group: use them as real wording to gather answers for, and as test questions. Many (charges, reversals, app problems) should be sent to a branch, not answered | Provided by Uzondu Microfinance Bank (Fr Cyprian Ezeakunne, Managing Director), November 2026, for use in this workshop. Credit Uzondu Microfinance Bank when you reuse them |
| `kb_template.csv` | Empty knowledge base with the 9 required columns | AI for Impact team |
| `kb_health.csv`, `kb_agriculture.csv`, `kb_education.csv`, `kb_language.csv`, `kb_microfinance.csv`, `kb_environment.csv` | 40 starter questions and answers for each of the six groups, in English and Igbo, each with a source | Written by the AI for Impact team from the public sources named in each row (WHO, FAO, IITA, NiMet, JAMB, WAEC, CBN, NDIC, NIHSA, NEMA, NERC and others; Uzondu rows from uzondumfb.com and the bank's account opening requirements, reviewed by Uzondu Microfinance Bank on 26 November 2026). Igbo checked by Dr Ignatius Ezeani, November 2026. Built by `build/kb/kb_<group>.py` |

## Knowledge base columns

`id, question_en, question_ig, answer_en, answer_ig, topic, source_url, source_name, added_by`

- `added_by` is `starter` for starter rows, `corrected` once a group fixes the Igbo, or the group name for new rows.
- Every row needs `source_url` or `source_name`.
