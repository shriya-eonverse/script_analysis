# working_scraper.py
#!/usr/bin/env python3
"""
WORKING IMSDB Script Downloader - Actually extracts scripts
"""
import requests
from bs4 import BeautifulSoup
import re
import time
import os
import json
import logging
from urllib.parse import urljoin

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('download.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class WorkingIMSDBScriptDownloader:
    def __init__(self):
        self.base_url = "https://imsdb.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
        self.output_dir = "data/downloaded_scripts"
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Known working scripts for testing
        self.known_working = [
            "https://imsdb.com/scripts/Pulp-Fiction.html",
            "https://imsdb.com/scripts/Shawshank-Redemption,-The.html",
            "https://imsdb.com/scripts/Forrest-Gump.html",
            "https://imsdb.com/scripts/Matrix,-The.html",
            "https://imsdb.com/scripts/Inception.html",
            "https://imsdb.com/scripts/Fight-Club.html",
            "https://imsdb.com/scripts/Good-Will-Hunting.html",
            "https://imsdb.com/scripts/Toy-Story.html",
            "https://imsdb.com/scripts/Star-Wars.html",
            "https://imsdb.com/scripts/Jurassic-Park.html",
        ]
    
    def extract_script_from_page(self, url):
        """Extract script from IMSDB page - works with current site structure"""
        try:
            print(f"Downloading: {url}")
            response = requests.get(url, headers=self.headers, timeout=30)
            
            if response.status_code != 200:
                print(f"  ERROR: HTTP {response.status_code}")
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Method 1: Try to find the script in the specific table (current IMSDB structure)
            script_text = None
            
            # Look for the table that contains the script
            tables = soup.find_all('table')
            for table in tables:
                # Check if this table contains script content
                table_text = table.get_text()
                # Check for screenplay indicators
                if ('FADE IN:' in table_text.upper() or 
                    'INT.' in table_text or 
                    'EXT.' in table_text):
                    
                    # Clean the table text
                    script_text = self.clean_table_script(table_text)
                    if script_text and len(script_text) > 1000:  # Reasonable minimum
                        print(f"  Found script in table ({len(script_text)} chars)")
                        return script_text
            
            # Method 2: Try to get all text and extract between markers
            if not script_text:
                all_text = soup.get_text()
                
                # Try to find the script between common markers
                start_markers = ['FADE IN:', 'FADE IN', 'INT.', 'EXT.']
                for marker in start_markers:
                    start_idx = all_text.upper().find(marker.upper())
                    if start_idx != -1:
                        # Look for end markers
                        end_markers = ['THE END', 'FADE OUT', 'END OF SCRIPT', 'END']
                        end_idx = -1
                        for end_marker in end_markers:
                            idx = all_text.upper().find(end_marker.upper(), start_idx)
                            if idx != -1:
                                end_idx = idx + len(end_marker)
                                break
                        
                        if end_idx == -1:
                            # Take next 50,000 characters
                            script_text = all_text[start_idx:start_idx + 50000]
                        else:
                            script_text = all_text[start_idx:end_idx]
                        
                        if script_text and len(script_text) > 1000:
                            print(f"  Extracted script between markers ({len(script_text)} chars)")
                            return script_text
            
            # Method 3: Look for <pre> tags (some pages still use this)
            pre_tags = soup.find_all('pre')
            for pre in pre_tags:
                pre_text = pre.get_text()
                if len(pre_text) > 1000:
                    script_text = pre_text
                    print(f"  Found script in <pre> tag ({len(script_text)} chars)")
                    return script_text
            
            print(f"  WARNING: Could not find script text")
            return None
            
        except Exception as e:
            print(f"  ERROR: {str(e)[:100]}")
            return None
    
    def clean_table_script(self, text):
        """Clean script extracted from table"""
        # Remove navigation and other non-script elements
        lines = text.split('\n')
        cleaned_lines = []
        
        skip_patterns = [
            'back to', 'movie scripts', 'home', 'script search',
            'browse scripts', 'alphabetical', 'genre', 'contact',
            'terms', 'privacy', 'copyright', 'all rights reserved'
        ]
        
        in_script = False
        script_started = False
        
        for line in lines:
            line_stripped = line.strip()
            line_lower = line_stripped.lower()
            
            # Check if we're in script content
            if not in_script and ('FADE IN:' in line.upper() or 'INT.' in line or 'EXT.' in line):
                in_script = True
                script_started = True
            
            if in_script:
                # Skip navigation and footer lines
                if any(pattern in line_lower for pattern in skip_patterns):
                    continue
                
                # Skip empty lines at the beginning
                if not script_started and not line_stripped:
                    continue
                
                cleaned_lines.append(line_stripped)
                script_started = True
            
            # Check for end of script
            if ('THE END' in line.upper() or 'FADE OUT' in line.upper() or 
                'END OF SCRIPT' in line.upper()):
                break
        
        # Join lines back
        result = '\n'.join(cleaned_lines)
        
        # Remove excessive blank lines
        result = re.sub(r'\n\s*\n+', '\n\n', result)
        
        return result.strip()
    
    def download_script(self, url, filename=None):
        """Download and save a script"""
        script_text = self.extract_script_from_page(url)
        
        if script_text:
            # Create filename from URL if not provided
            if not filename:
                # Extract movie name from URL
                match = re.search(r'/scripts/([^/]+)\.html', url)
                if match:
                    filename = match.group(1).replace(',-The', '').replace('-', '_') + '.txt'
                else:
                    filename = f"script_{int(time.time())}.txt"
            
            filepath = os.path.join(self.output_dir, filename)
            
            # Save the script
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(script_text)
            
            print(f"  ✓ SAVED: {filename}")
            return filepath
        else:
            print(f"  ✗ FAILED to extract script")
            return None
    
    def download_from_list(self, urls, limit=None):
        """Download scripts from a list of URLs"""
        if limit:
            urls = urls[:limit]
        
        successful = []
        failed = []
        
        print(f"\n📥 Downloading {len(urls)} scripts...\n")
        
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}] ", end="")
            result = self.download_script(url)
            
            if result:
                successful.append(url)
            else:
                failed.append(url)
            
            # Be nice to the server
            if i < len(urls):
                time.sleep(2)  # 2 second delay between requests
        
        # Summary
        print(f"\n{'='*60}")
        print(f"📊 DOWNLOAD SUMMARY")
        print(f"{'='*60}")
        print(f"Successful: {len(successful)}")
        print(f"Failed: {len(failed)}")
        print(f"Saved to: {self.output_dir}")
        
        if failed:
            print(f"\nFailed URLs:")
            for url in failed:
                print(f"  - {url}")
        
        return successful, failed
    
    def test_download(self):
        """Test download with known working URLs"""
        print("🧪 Testing with known working scripts...\n")
        successful, failed = self.download_from_list(self.known_working[:3])
        return len(successful) > 0

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="IMSDB Script Downloader")
    parser.add_argument("--test", action="store_true", help="Test with known working scripts")
    parser.add_argument("--url", type=str, help="Download specific URL")
    parser.add_argument("--list", type=str, help="File containing list of URLs")
    parser.add_argument("--limit", type=int, default=5, help="Limit number of downloads")
    
    args = parser.parse_args()
    
    downloader = WorkingIMSDBScriptDownloader()
    
    if args.url:
        # Download single URL
        downloader.download_script(args.url)
    
    elif args.test:
        # Test download
        downloader.test_download()
    
    elif args.list and os.path.exists(args.list):
        # Download from file
        with open(args.list, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        downloader.download_from_list(urls, args.limit)
    
    else:
        # Download from known working list
        print("Downloading from known working scripts...")
        downloader.download_from_list(downloader.known_working, args.limit)
    
    print(f"\n✅ Done! Scripts saved to: {downloader.output_dir}")

if __name__ == "__main__":
    main()