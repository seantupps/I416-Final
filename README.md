# Wikipedia Attention Decay Analysis

Quantifying collective attention spans across 80 diverse events in 8 distinct categories. This project analyzes the "Attention Half-life" of Wikipedia topics—from sudden crises and celebrity deaths to slow-burning scientific breakthroughs and ephemeral fads.

## Project Structure
- `fetch_pageviews.py`: Scripts to ingest data via the Wikimedia REST API.
- `analyze_attention.py`: Analysis pipeline that calculates half-life and generates visualizations.
- `data/`: Raw CSV files containing daily pageview data for 80 articles.
- `output/`: Final visualizations, including the 8-panel comparative grid.
- `requirements.txt`: Python dependencies.

## Setup Instructions

### 1. Prerequisites
- Python 3.10+ installed.

### 2. Installation
Clone this repository and install the required libraries:
```bash
pip install -r requirements.txt
```

### 3. Usage

#### Fetch New Data
To refresh the pageview data for all 80 topics:
```bash
python fetch_pageviews.py
```

#### Run Analysis & Visualization
To generate the aggregate statistics and the 8-panel visualization:
```bash
python analyze_attention.py
```
The results will be saved to `output/eight_panel_attention.png` and printed to the terminal.

## Methodology
The study defines "Attention Half-life" as the number of days it takes for pageview interest to drop to 50% of its peak value following a major event.

### Categories Analyzed:
1. **Unexpected Death** (e.g., Kobe Bryant, Prince)
2. **Planned Transition** (e.g., Coronation of Charles III)
3. **Cultural Milestone** (e.g., Barbie film, Game of Thrones)
4. **Crisis & Disaster** (e.g., Notre-Dame fire, Beirut explosion)
5. **Scientific Breakthrough** (e.g., James Webb Telescope)
6. **Public Scandal** (e.g., Partygate, Cambridge Analytica)
7. **Ephemeral Fad** (e.g., Pokémon Go, Wordle)
8. **Legal Ruling** (e.g., Roe v. Wade / Dobbs, Obergefell)

## Findings
- **Shock Events** (Deaths/Science) have the shortest attention spans, often decaying within 1.5 - 2 days.
- **Interactive/Utility Events** (Fads/Milestones) sustain attention far longer, with half-lives exceeding 9 days.
