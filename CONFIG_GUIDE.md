# IMDB Scraper Configuration Guide

## Environment Variables (Optional)

You can customize the scraper behavior by setting environment variables:

```bash
# Windows (PowerShell)
$env:IMDB_USE_SELENIUM = "true"
$env:IMDB_TIMEOUT = "15"
$env:IMDB_RETRIES = "3"

# Linux/Mac
export IMDB_USE_SELENIUM=true
export IMDB_TIMEOUT=15
export IMDB_RETRIES=3
```

## Python Configuration

Edit `data_collection/imdb_scraper.py` to customize:

### Disable Selenium (fallback to requests only)
```python
scraper = IMDBScraper(use_selenium=False)
```

### Adjust Timeouts
```python
class IMDBScraper:
    def __init__(self, ...):
        self.retry_delay = 2  # seconds between retries
        self.max_retries = 3  # number of retry attempts
```

### Modify Chrome Options
```python
options = webdriver.ChromeOptions()
options.add_argument('--headless')  # Run in background
options.add_argument('--no-sandbox')  # Disable sandbox
options.add_argument('--disable-dev-shm-usage')  # Reduce memory
options.add_argument('--disable-gpu')  # Disable GPU
```

## Advanced Selenium Configuration

### Use Chromium instead of Chrome
```python
from selenium.webdriver.chromium.webdriver import WebDriver as ChromiumWebDriver

# In IMDBScraper.__init__():
self.driver = webdriver.Chromium(options=options)
```

### Use Brave browser
```python
options = webdriver.ChromeOptions()
options.binary_location = "/path/to/brave"
self.driver = webdriver.Chrome(options=options)
```

### Use Firefox
```python
from selenium import webdriver
from selenium.webdriver.firefox.options import Options as FirefoxOptions

firefox_options = FirefoxOptions()
firefox_options.add_argument('--headless')
self.driver = webdriver.Firefox(options=firefox_options)
```

## Proxy Configuration

To use a proxy with Selenium:

```python
options = webdriver.ChromeOptions()
options.add_argument('--proxy-server=http://proxy.example.com:8080')
self.driver = webdriver.Chrome(options=options)
```

## Custom Headers

Modify in `IMDBScraper.__init__()`:

```python
self.headers = {
    'User-Agent': 'Your Custom User Agent',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Referer': 'https://www.imdb.com/',
    'Custom-Header': 'custom-value'
}
```

## Performance Tuning

### Increase Timeout for Slow Connections
```python
def fetch_page_selenium(self, url):
    self.driver.set_page_load_timeout(30)  # 30 seconds instead of 10
    ...
```

### Reduce Wait Time
```python
def fetch_page_selenium(self, url):
    time.sleep(1)  # Instead of 2 seconds
```

### Parallel Processing
For faster scraping, modify `scrape_batch()`:

```python
from concurrent.futures import ThreadPoolExecutor

def scrape_batch(self, movie_list):
    results = []
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(self.scrape_movie_data, 
                  m['imdb_id'], m['title']) for m in movie_list]
        for future in futures:
            results.append(future.result())
    ...
```

## Rate Limiting

Adjust request delays in `run_complete_pipeline.py`:

```python
# In IMDBScraper.scrape_batch():
time.sleep(5)  # Increased from 3 seconds
```

Or implement adaptive rate limiting:

```python
import random
time.sleep(random.uniform(2, 5))  # Random 2-5 seconds
```

## Data Storage

### Custom Output Directory
```python
scraper = IMDBScraper(output_dir="custom_path/imdb_data")
```

### Database Instead of JSON
Modify `scrape_movie_data()` to use SQLite, PostgreSQL, etc.

## Logging

Add detailed logging:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('imdb_scraper.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.debug(f"Scraping {url}")
```

## Error Recovery

### Retry Failed Movies
```python
def scrape_batch(self, movie_list):
    results = []
    failed = []
    
    for movie in movie_list:
        data = self.scrape_movie_data(movie['imdb_id'], movie['title'])
        if data:
            results.append(data)
        else:
            failed.append(movie)
    
    # Retry failed movies
    for movie in failed:
        data = self.scrape_movie_data(movie['imdb_id'], movie['title'])
        if data:
            results.append(data)
    
    return results
```

### Save Progress
```python
import json

def scrape_batch(self, movie_list):
    results = []
    
    for i, movie in enumerate(movie_list):
        data = self.scrape_movie_data(movie['imdb_id'], movie['title'])
        if data:
            results.append(data)
        
        # Save progress every 10 movies
        if (i + 1) % 10 == 0:
            with open('progress.json', 'w') as f:
                json.dump({'completed': i+1, 'total': len(movie_list)}, f)
    
    return results
```

## Monitoring

### Add Progress Bar
```bash
pip install tqdm
```

```python
from tqdm import tqdm

def scrape_batch(self, movie_list):
    results = []
    for movie in tqdm(movie_list, desc="Scraping movies"):
        data = self.scrape_movie_data(movie['imdb_id'], movie['title'])
        if data:
            results.append(data)
    return results
```

### Memory Monitoring
```python
import psutil
import os

def scrape_batch(self, movie_list):
    process = psutil.Process(os.getpid())
    
    for movie in movie_list:
        data = self.scrape_movie_data(movie['imdb_id'], movie['title'])
        
        # Log memory usage every 10 movies
        if len(results) % 10 == 0:
            mem = process.memory_info().rss / 1024 / 1024
            print(f"Memory usage: {mem:.1f} MB")
```

## API Integration

### Export to Database
```python
import sqlite3

def save_to_db(self, movie_data):
    conn = sqlite3.connect('movies.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO movies (imdb_id, title, rating, votes)
        VALUES (?, ?, ?, ?)
    ''', (movie_data['imdb_id'], movie_data['title'], 
          movie_data['imdb_rating'], movie_data['vote_count']))
    conn.commit()
    conn.close()
```

### Upload to Cloud
```python
import requests

def upload_to_cloud(self, movie_data):
    response = requests.post(
        'https://api.example.com/movies',
        json=movie_data,
        headers={'Authorization': 'Bearer YOUR_TOKEN'}
    )
    return response.status_code == 200
```

---

For questions or issues, see README.md or IMDB_SCRAPER_IMPROVEMENTS.md
