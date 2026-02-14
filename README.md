# Script Analysis AI

A comprehensive pipeline for analyzing movie scripts, extracting screenplay metrics, and correlating them with IMDB data.

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. For IMDB Data Scraping (with Selenium)

The IMDB scraper uses Selenium to render JavaScript-heavy pages. You'll need:

- **Chrome Browser** (or Chromium) installed on your system
- **ChromeDriver** (automatically downloaded by webdriver-manager)

If you have issues with ChromeDriver:
1. Install Chrome/Chromium browser if not already installed
2. Download ChromeDriver from: https://chromedriver.chromium.org/
3. Place it in your PATH or specify the path in the code

### 3. Run the Complete Pipeline

```bash
python run_complete_pipeline.py --count 100
```

Options:
- `--count N`: Number of movies to process (default: 100)
- `--skip 1,2`: Skip specific steps (1=list, 2=download, 3=IMDB, 4=process, 5=dataset, 6=report)
- `--from-step N`: Start from a specific step
- `--test`: Quick test with 5 movies

## Pipeline Stages

1. **Movie List Creation**: Creates a list of movies with verified IMSDB script availability
2. **Script Download**: Downloads screenplay PDFs from IMSDB
3. **IMDB Scraping**: Extracts movie data (ratings, box office, genres, etc.) using Selenium
4. **Script Processing**: Analyzes screenplay structure (scenes, characters, emotions)
5. **Dataset Creation**: Combines IMDB and screenplay data into a master dataset
6. **Report Generation**: Generates statistics and summary report

## Output Files

- `data_collection/movie_list.json` - List of movies to process
- `data/scripts/` - Downloaded screenplay files
- `data/imdb_data/` - IMDB data (individual JSON files + combined.json)
- `outputs/universal/json/` - Processed screenplay analysis
- `data/final_dataset/movies.json` - Master dataset (JSON)
- `data/final_dataset/movies.csv` - Master dataset (CSV for Excel)
- `data/final_dataset/statistics.json` - Summary statistics

## Analysis

Explore the results:

```bash
python analysis/explore_data.py
```

## Troubleshooting

### Selenium/Chrome Issues

If you get "Could not initialize Selenium Chrome driver":

1. Check if Chrome is installed:
   ```bash
   chrome --version  # or chromium --version
   ```

2. Install webdriver-manager:
   ```bash
   pip install webdriver-manager
   ```

3. The scraper will fall back to requests-only mode (no JavaScript rendering, less reliable)

### IMDB Data Issues

- HTTP 202 responses: Normal, the scraper handles these
- Missing ratings: IMDB may be blocking requests. Add delays between requests.
- Empty data: JavaScript may not have loaded. Check if Selenium is working.

## Requirements

- Python 3.7+
- Chrome/Chromium browser (for IMDB scraping)
- 2GB+ disk space for scripts and data
