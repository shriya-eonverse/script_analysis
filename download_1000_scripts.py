#!/usr/bin/env python3
"""
1000 Movie Scripts Downloader with IMDB Reviews & Ratings
Fetches scripts from IMSDB and metadata from IMDB API
"""

import requests
import json
import time
import os
import logging
from pathlib import Path
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin
import random

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('download_1000_scripts.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ScriptsDownloader1000:
    """Download 1000 scripts with IMDB ratings and reviews"""
    
    def __init__(self, output_dir="data/scripts_1000"):
        self.imsdb_url = "https://imsdb.com"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.metadata_dir = self.output_dir / "metadata"
        self.metadata_dir.mkdir(exist_ok=True)
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        
        self.stats = {
            'total_found': 0,
            'scripts_downloaded': 0,
            'metadata_collected': 0,
            'failed': 0,
            'failed_list': []
        }
        
        self.all_movies_metadata = []
    
    def get_all_movie_urls(self):
        """Get all movie script URLs from IMSDB"""
        logger.info("Fetching all movie script URLs from IMSDB...")
        
        all_urls = []
        
        try:
            # Get main scripts page
            response = requests.get(f"{self.imsdb_url}/scripts/", 
                                   headers=self.headers, timeout=30)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all script links
            # IMSDB has links in format /scripts/Movie-Title.html
            script_links = soup.find_all('a', href=True)
            
            for link in script_links:
                href = link.get('href', '')
                if '/scripts/' in href and href.endswith('.html'):
                    full_url = urljoin(self.imsdb_url, href)
                    title = link.get_text().strip()
                    if title:
                        all_urls.append({
                            'url': full_url,
                            'title': title,
                            'slug': href.split('/')[-1].replace('.html', '')
                        })
            
            self.stats['total_found'] = len(all_urls)
            logger.info(f"Found {len(all_urls)} scripts on IMSDB")
            
        except Exception as e:
            logger.error(f"Error fetching movie list: {e}")
        
        return all_urls
    
    def fetch_script_content(self, url, title):
        """Extract script content from IMSDB page"""
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            script_text = None
            
            # Try different extraction methods
            # Method 1: Look for <pre> tags
            pre_tags = soup.find_all('pre')
            if pre_tags:
                script_text = pre_tags[0].get_text()
            
            # Method 2: Look for table with script
            if not script_text:
                tables = soup.find_all('table')
                for table in tables:
                    table_text = table.get_text()
                    if 'FADE IN' in table_text or 'INT.' in table_text:
                        script_text = table_text
                        break
            
            # Method 3: Extract between markers
            if not script_text:
                all_text = soup.get_text()
                if 'FADE IN' in all_text or 'INT.' in all_text:
                    script_text = all_text
            
            if script_text and len(script_text) > 500:
                return script_text[:50000]  # Cap at 50KB per script
            
            return None
            
        except Exception as e:
            logger.warning(f"Failed to fetch {title}: {e}")
            return None
    
    def search_imdb_for_ratings(self, title):
        """Get IMDB ratings and reviews for a movie using IMDb API"""
        try:
            # Using IMDb API endpoint (no API key needed for basic search)
            search_url = "https://www.imdb.com/find"
            params = {'q': title, 'exact': 'true'}
            
            response = requests.get(search_url, params=params, 
                                   headers=self.headers, timeout=15)
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract rating from search results
            results = soup.find_all('div', class_='ipc-metadata-list-summary-item')
            
            if results:
                # Parse first result
                result = results[0]
                
                # Extract rating if available
                rating_elem = result.find('span', {'aria-label': lambda x: x and 'rating' in x.lower()})
                rating = None
                if rating_elem:
                    rating_text = rating_elem.get_text().strip()
                    try:
                        rating = float(rating_text.split('/')[0])
                    except:
                        pass
                
                # Extract number of votes
                votes = None
                votes_elem = result.find('span', string=lambda x: x and 'K' in x and 'votes' in x.lower())
                if votes_elem:
                    votes = votes_elem.get_text().strip()
                
                return {
                    'rating': rating,
                    'votes': votes,
                    'source': 'imdb_search'
                }
            
            return {'rating': None, 'votes': None, 'source': 'not_found'}
            
        except Exception as e:
            logger.warning(f"Failed to get IMDB data for {title}: {e}")
            return {'rating': None, 'votes': None, 'source': 'error', 'error': str(e)}
    
    def save_script_file(self, title, script_content, metadata):
        """Save script file with metadata"""
        try:
            # Create safe filename
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-')).strip()
            script_file = self.output_dir / f"{safe_title}.txt"
            
            # Save script content
            with open(script_file, 'w', encoding='utf-8', errors='ignore') as f:
                f.write(script_content)
            
            # Save metadata as JSON
            metadata_file = self.metadata_dir / f"{safe_title}.json"
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            return script_file, metadata_file
            
        except Exception as e:
            logger.error(f"Error saving {title}: {e}")
            return None, None
    
    def download_scripts_batch(self, max_scripts=1000):
        """Download up to max_scripts scripts with ratings"""
        logger.info(f"Starting download of up to {max_scripts} scripts...")
        
        # Get all available scripts with retries
        all_urls = []
        retry_count = 0
        max_retries = 3
        
        while not all_urls and retry_count < max_retries:
            try:
                all_urls = self.get_all_movie_urls()
            except Exception as e:
                retry_count += 1
                logger.warning(f"Attempt {retry_count} failed: {e}. Retrying in 5 seconds...")
                time.sleep(5)
        
        if not all_urls:
            logger.error("Could not fetch from IMSDB. Using fallback method...")
            all_urls = self.get_top_scripts_fallback()
        
        # Limit to max_scripts
        urls_to_fetch = all_urls[:max_scripts]
        logger.info(f"Will attempt to download {len(urls_to_fetch)} scripts")
        
        for idx, movie_info in enumerate(urls_to_fetch, 1):
            logger.info(f"\n[{idx}/{len(urls_to_fetch)}] Processing: {movie_info['title']}")
            
            # Retry logic for each script
            script_content = None
            for attempt in range(3):
                try:
                    # Fetch script content with exponential backoff
                    script_content = self.fetch_script_content(movie_info['url'], movie_info['title'])
                    if script_content:
                        break
                    logger.warning(f"  Attempt {attempt + 1}: No content found, retrying...")
                    time.sleep(2 ** attempt)  # 1s, 2s, 4s
                except Exception as e:
                    logger.warning(f"  Attempt {attempt + 1} failed: {e}")
                    time.sleep(2 ** attempt)
            
            if not script_content:
                logger.warning(f"No script content for {movie_info['title']}")
                self.stats['failed'] += 1
                self.stats['failed_list'].append(movie_info['title'])
                time.sleep(random.uniform(0.5, 1.5))
                continue
            
            # Get IMDB ratings with retry
            imdb_data = {'rating': None, 'votes': None, 'source': 'not_attempted'}
            for attempt in range(2):
                try:
                    logger.info(f"  Fetching IMDB data (attempt {attempt + 1})...")
                    imdb_data = self.search_imdb_for_ratings(movie_info['title'])
                    break
                except Exception as e:
                    logger.warning(f"  IMDB fetch failed: {e}")
                    time.sleep(1)
            
            # Create metadata
            metadata = {
                'title': movie_info['title'],
                'slug': movie_info['slug'],
                'imsdb_url': movie_info['url'],
                'script_length': len(script_content),
                'downloaded_at': datetime.now().isoformat(),
                'imdb': imdb_data
            }
            
            # Save both script and metadata
            script_file, meta_file = self.save_script_file(
                movie_info['title'], 
                script_content, 
                metadata
            )
            
            if script_file:
                self.stats['scripts_downloaded'] += 1
                self.stats['metadata_collected'] += 1
                self.all_movies_metadata.append(metadata)
                logger.info(f"  ✓ Saved: {script_file.name}")
                if imdb_data.get('rating'):
                    logger.info(f"    Rating: {imdb_data['rating']}/10")
            
            # Respectful rate limiting
            time.sleep(random.uniform(1.5, 3))
        
        return self.all_movies_metadata
    
    def get_top_scripts_fallback(self):
        """Fallback: Get popular scripts directly"""
        logger.info("Using fallback method to get top scripts...")
        
        popular_scripts = [
            ("Pulp Fiction", "https://imsdb.com/scripts/Pulp-Fiction.html"),
            ("Shawshank Redemption", "https://imsdb.com/scripts/Shawshank-Redemption,-The.html"),
            ("Forrest Gump", "https://imsdb.com/scripts/Forrest-Gump.html"),
            ("The Matrix", "https://imsdb.com/scripts/Matrix,-The.html"),
            ("Inception", "https://imsdb.com/scripts/Inception.html"),
            ("Fight Club", "https://imsdb.com/scripts/Fight-Club.html"),
            ("Good Will Hunting", "https://imsdb.com/scripts/Good-Will-Hunting.html"),
            ("The Godfather", "https://imsdb.com/scripts/Godfather.html"),
            ("The Dark Knight", "https://imsdb.com/scripts/Dark-Knight,-The.html"),
            ("Toy Story", "https://imsdb.com/scripts/Toy-Story.html"),
            ("Interstellar", "https://imsdb.com/scripts/Interstellar.html"),
            ("The Avengers", "https://imsdb.com/scripts/Avengers,-The.html"),
            ("Jurassic Park", "https://imsdb.com/scripts/Jurassic-Park.html"),
            ("Titanic", "https://imsdb.com/scripts/Titanic.html"),
            ("Avatar", "https://imsdb.com/scripts/Avatar.html"),
            ("Jaws", "https://imsdb.com/scripts/Jaws.html"),
            ("Alien", "https://imsdb.com/scripts/Alien.html"),
            ("The Terminator", "https://imsdb.com/scripts/Terminator,-The.html"),
            ("Back to the Future", "https://imsdb.com/scripts/Back-to-the-Future.html"),
            ("E.T.", "https://imsdb.com/scripts/E.T.-the-Extra-Terrestrial.html"),
        ]
        
        urls = []
        for title, url in popular_scripts:
            urls.append({
                'title': title,
                'url': url,
                'slug': url.split('/')[-1].replace('.html', '')
            })
        
        return urls
    
    def save_combined_metadata(self):
        """Save all metadata to a single JSON file"""
        try:
            combined_file = self.output_dir / "all_movies_metadata.json"
            with open(combined_file, 'w', encoding='utf-8') as f:
                json.dump(self.all_movies_metadata, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved combined metadata: {combined_file}")
            return combined_file
            
        except Exception as e:
            logger.error(f"Error saving combined metadata: {e}")
            return None
    
    def save_summary_report(self):
        """Save download summary"""
        try:
            summary = {
                'download_date': datetime.now().isoformat(),
                'total_scripts_found': self.stats['total_found'],
                'scripts_successfully_downloaded': self.stats['scripts_downloaded'],
                'metadata_collected': self.stats['metadata_collected'],
                'failed_downloads': self.stats['failed'],
                'output_directory': str(self.output_dir),
                'metadata_directory': str(self.metadata_dir),
                'scripts': self.all_movies_metadata
            }
            
            summary_file = self.output_dir / "download_summary.json"
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved summary report: {summary_file}")
            return summary_file
            
        except Exception as e:
            logger.error(f"Error saving summary: {e}")
            return None
    
    def print_statistics(self):
        """Print download statistics"""
        print("\n" + "="*70)
        print("DOWNLOAD STATISTICS")
        print("="*70)
        print(f"Total scripts found: {self.stats['total_found']}")
        print(f"Successfully downloaded: {self.stats['scripts_downloaded']}")
        print(f"Metadata collected: {self.stats['metadata_collected']}")
        print(f"Failed: {self.stats['failed']}")
        print(f"Output directory: {self.output_dir}")
        print(f"Metadata directory: {self.metadata_dir}")
        
        if self.stats['failed_list']:
            print(f"\nFailed scripts ({len(self.stats['failed_list'])}):")
            for title in self.stats['failed_list'][:10]:
                print(f"  - {title}")
            if len(self.stats['failed_list']) > 10:
                print(f"  ... and {len(self.stats['failed_list']) - 10} more")
        
        print("="*70)


def main():
    """Main execution"""
    print("\n" + "="*70)
    print("1000 MOVIE SCRIPTS DOWNLOADER WITH IMDB RATINGS")
    print("="*70)
    
    # Initialize downloader
    downloader = ScriptsDownloader1000(output_dir="data/scripts_1000")
    
    # Start download (will download as many as available, up to 1000)
    try:
        metadata = downloader.download_scripts_batch(max_scripts=1000)
        
        # Save results
        downloader.save_combined_metadata()
        downloader.save_summary_report()
        
        # Print statistics
        downloader.print_statistics()
        
        print("\n✅ Download complete!")
        print(f"Scripts location: {downloader.output_dir}")
        print(f"Metadata location: {downloader.metadata_dir}")
        
    except KeyboardInterrupt:
        logger.info("Download interrupted by user")
        downloader.save_summary_report()
        print("\n⚠️ Download interrupted. Partial results saved.")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
