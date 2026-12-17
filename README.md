# FITLY-PT – AI-Powered Personal Trainer and Client Management Platform

CSC455 Software Engineering – Fall 2026 – Holy Spirit University of Kaslik (USEK)

FITLY-PT is a mobile + web system that acts as an intelligent personal trainer. Trainees get real-time exercise-form feedback through the phone camera, track workouts and nutrition, and can connect to a personal trainer who follows them remotely through a web dashboard.

This repository contains the **Software Requirements and Design Document (SRDD)** and the diagrams of the project. The project covers analysis and design only, not implementation.

## Author

**Charbel El Khoury** – 202400503

I carried out this project individually, holding the Product Owner, Scrum Master and Developer roles.

## Repository structure

```
docs/
  FITLY-PT_SRDD.docx            editable document
  FITLY-PT_SRDD.pdf             submitted version
diagrams/
  *.dot                         Graphviz sources: activity diagrams 1 and 2, state machine,
                                Strategy and Observer patterns, architecture
  *.seq + seqdiag.py            text sources of the three sequence diagrams and their renderer
  *.png                         images of every diagram used in the SRDD
elicitation/
  questionnaire.md              prepared questionnaire for trainees
  pt-interview-guide.md         prepared interview guide for personal trainers
README.md
```

The use case diagram was drawn in draw.io; its image is in `diagrams/`.

## Regenerating the diagrams

Install Graphviz (and Python 3 with Pillow for the sequence diagrams), then run for example:

```
dot -Tpng -Gdpi=150 diagrams/state_workout_session.dot -o diagrams/state_workout_session.png
python3 diagrams/seqdiag.py diagrams/sequence_pt_dashboard.seq diagrams/sequence_pt_dashboard.png
```

## Workflow

- `main` holds the reviewed version of the project.
- Work is done on feature branches (for example `feature/diagrams`) and merged into `main` through a pull request.
- Commit messages are short and in the imperative form, for example "Add WorkoutSession state machine".
