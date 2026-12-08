# CLAUDE.md

Course content repository (teaching material, not an application).

## Setup

```bash
pip3 install -r requirements.txt
playwright install
```

## Structure

- `0-intro/` setup; `1-python/` fundamentals; `2-ui/` Streamlit; `3-data/` pandas; `4-api/` FastAPI and requests; `5-web/` scraping; `6-viz/` visualization
- Each module: `N-*-slides.ipynb`, `N-*.py` demos, `data/`, `solutions/` (`N-L-E.py`)

## Running

- Streamlit: `streamlit run <file>`; FastAPI: `fastapi dev <file> --reload`
- Tests: `pytest`
