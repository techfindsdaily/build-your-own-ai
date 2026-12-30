# Build Your Own AI: the files that belong to the book

By Bahaa Taha. Everything you build in the book, as it is at the end. Type the code yourself while you read, and use these files to compare or to catch up.

Fernbase is a made-up company. Every article and every customer message is invented.

| File or folder | What it is | Chapter |
|---|---|---|
| `demos` | the small experiment: rules against learning | 1 |
| `HelpDesk_Lab_Colab.ipynb` | the notebook for Google Colab | 5 to 10 |
| `data` | the 30 help center articles, the program that makes the examples, and the train, validation and test files | 6 |
| `training` | the training program, its exact versions, and a longer test program for Ollama | 8, 11 |
| `MODEL_CARD_TEMPLATE.md` | an empty model card | 10 |
| `round1.json`, `round2.json` | what the model answered after the first and the second round of training | 9 |
| `ollama` | the Modelfile, the tickets, the grader, the exam, and `chain.py`, the exam through the app; `EXPORT.md` tells how to convert the model on your own computer | 10, 11, 13 |
| `web` | the finished support desk in Next.js, with the locks and the logbook of Chapter 14 | 12 to 14 |
| `your-own-data` | the bike shop, with the mistakes already repaired | 15 |
| `audit.py` | counts the examples and compares the three groups | 15 |

The trained model is not included. You make it yourself with the notebook.

Keep this folder beside your project folder `helpdesk-lab`, not inside it. Copy `data` into the project when Chapter 6 or 11 needs it, and single files from `ollama` when a chapter asks for them. You make the folder `web` yourself in Chapter 12; use ours to compare. The code may be used in your own projects, private or commercial. It comes without any warranty.
