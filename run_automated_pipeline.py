# run_automated_pipeline.py
#!/usr/bin/env python3
"""
Complete Automated Screenplay Pipeline Runner
"""
import argparse
import yaml
import schedule
import time
from datetime import datetime
from pipeline.automated_scraper import IMSDBAutomatedScraper
from utils.email_notifier import EmailNotifier

def load_config(config_path="config/settings.yaml"):
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def main():
    parser = argparse.ArgumentParser(description="Automated Screenplay Pipeline")
    parser.add_argument("--limit", type=int, help="Limit number of scripts to process")
    parser.add_argument("--resume", action="store_true", help="Resume from last run")
    parser.add_argument("--genres", nargs="+", help="Filter by genres")
    parser.add_argument("--skip-ai", action="store_true", help="Skip AI analysis")
    parser.add_argument("--schedule", action="store_true", help="Run on schedule")
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config()
    
    # Initialize scraper
    scraper = IMSDBAutomatedScraper(config['scraper']['output_dir'])
    
    if args.schedule:
        # Schedule daily runs
        print("Scheduling daily pipeline runs at 2:00 AM...")
        
        def daily_job():
            print(f"Starting scheduled run at {datetime.now()}")
            scraper.run_full_pipeline(
                limit=config['limits']['daily_download_limit'],
                skip_downloaded=True
            )
        
        schedule.every().day.at("02:00").do(daily_job)
        
        while True:
            schedule.run_pending()
            time.sleep(60)
    else:
        # Run once
        successful, failed = scraper.run_full_pipeline(
            limit=args.limit or config['limits']['daily_download_limit'],
            skip_downloaded=args.resume
        )
        
        # Send notification
        notifier = EmailNotifier(config.get('notifications', {}))
        notifier.send_report(successful, failed)

if __name__ == "__main__":
    main()