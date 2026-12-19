# AI-Based Personalized Career Content Generator

An AI system that generates personalised career profiles for students from their **skills, academic interests and career goals**. For each student it produces:

1. **Professional summary**: headline, paragraph and highlights
2. **Skill-gap report**: current level vs. the level the target role expects, with priority
3. **Learning recommendations**: a week-by-week plan with course, project and practice steps
4. **Interview preparation**: elevator pitch, technical and behavioural questions with tips

All four formats are **kept consistent** with each other (see [How consistency works](#how-consistency-works)).

## Features

- **Claude AI engine** using the official Anthropic Python SDK and structured outputs (Pydantic schema)
- **Offline rules engine** with a knowledge base of 10 roles, so it works with no API key
- **10 automatic consistency checks** on every result, plus one automatic AI repair pass if a check fails
- **Streamlit web app** with charts and Markdown/JSON downloads
- **Command line tool** for batch use
- **Unit tests** with pytest

## Project structure

```
career-content-generator/
├── app.py                       # Streamlit web app
├── career_generator/
│   ├── models.py                # Pydantic data models (the shared CareerProfile)
│   ├── knowledge_base.py        # Role requirements, skill aliases, project ideas
│   ├── offline_engine.py        # Rule-based generator (no API needed)
│   ├── ai_engine.py             # Claude generator + repair loop
│   ├── consistency.py           # Cross-format consistency checks
│   ├── exporters.py             # Markdown / JSON export
│   ├── generator.py             # Single entry point for both engines
│   └── cli.py                   # Command line interface
├── examples/sample_student.json
├── tests/test_generator.py
├── web/index.html               # Standalone browser demo (offline engine)
├── requirements.txt
└── .env.example
```

## Setup

Requires Python 3.10 or newer.

```bash
git clone https://github.com/<your-username>/career-content-generator.git
cd career-content-generator
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

To use the AI engine, get an API key from the [Claude Console](https://console.anthropic.com), then:

```bash
cp .env.example .env             # Windows: copy .env.example .env
# open .env and paste your key after ANTHROPIC_API_KEY=
```

Never commit your `.env` file. It is already listed in `.gitignore`.

## Usage

**Web app**

```bash
streamlit run app.py
```

Fill in the sidebar, switch **Use Claude AI** on or off and click **Generate profile**.

**Command line**

```bash
# Offline (no key needed)
python -m career_generator examples/sample_student.json --offline

# With Claude, saved to a file
python -m career_generator examples/sample_student.json --out profile.md

# JSON output
python -m career_generator examples/sample_student.json --format json --out profile.json
```

**As a library**

```python
from career_generator import StudentInput, generate, parse_skills

student = StudentInput(
    name="Aisha Khan", degree="3rd year B.Tech", target_role="Data Analyst",
    skills=parse_skills("Python 4, SQL 2, Excel 4"),
    interests="Sports analytics", goal="Data analyst internship",
)
result = generate(student, use_ai=False)
print(result.profile.summary.paragraph)
```

**Tests**

```bash
pytest -q
```

## How consistency works

1. **One source of truth.** Every format is a field of a single `CareerProfile` object, generated together. Skill names, levels, gaps and the target role exist once and are reused everywhere.
2. **Linked by ids.** Each gap has an id (`g1`, `g2`, ...). Learning-plan blocks and interview questions point to those ids.
3. **Automatic checks.** `consistency.py` verifies, among other things:
   - the same target role and name appear in the summary and the interview pitch
   - strengths come only from the student's own skills, at the levels they entered
   - no skill is both a strength and a gap
   - every gap has exactly one learning plan, and the plan has nothing extra
   - every high or medium gap has an interview question
   - the plan fits the student's timeline
   - the summary never presents a gap skill as a strength
4. **Self-repair.** In AI mode, any failed checks are sent back to Claude once with instructions to fix them.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | none | Your Claude API key |
| `CLAUDE_MODEL` | `claude-opus-5-5` | Model used by the AI engine |

The AI engine turns on the API's server-side refusal fallback (`fallbacks="default"`), so if a request is declined it is retried on a fallback model in the same call. Remove those two lines in `ai_engine.py` if you don't want it.

## Tech stack

Python, Anthropic Claude API, Pydantic, Streamlit, pandas, pytest.

## License

MIT
