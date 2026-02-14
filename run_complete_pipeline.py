# run_complete_pipeline.py
"""
COMPLETE END-TO-END PIPELINE
Creates movie list → Downloads scripts → Scrapes IMDB → Processes scripts → Creates dataset
"""
import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime

# Add to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_collection.create_movie_list import MovieListCreator
from data_collection.script_downloader import IMSDBScriptDownloader
from data_collection.imdb_scraper import IMDBScraper
from universal_processor import UniversalScriptProcessor
from data_collection.data_manager import DataManager

class CompleteDataPipeline:
    def __init__(self):
        self.movie_list_file = Path('data_collection/movie_list.json')
        self.data_manager = DataManager()
        self.start_time = None
        
        # Create all necessary directories
        self.create_directories()
    
    def create_directories(self):
        """Create all necessary directories"""
        dirs = [
            'data_collection',
            'data/scripts',
            'data/imdb_data',
            'data/processed',
            'data/final_dataset',
            'outputs/universal/json',
            'outputs/universal/reports',
            'outputs/universal/cleaned',
            'analysis'
        ]
        
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    def step_1_create_movie_list(self, target_count=100):
        """Step 1: Create movie list"""
        print("\n" + "="*70)
        print("STEP 1: CREATING MOVIE LIST")
        print("="*70)
        
        if self.movie_list_file.exists():
            print(f"Movie list already exists: {self.movie_list_file}")
            response = input("Recreate? (y/n): ").lower()
            
            if response != 'y':
                with open(self.movie_list_file, 'r', encoding='utf-8') as f:
                    movies = json.load(f)
                print(f"Loaded {len(movies)} movies from existing list")
                return movies
        
        creator = MovieListCreator()
        creator.output_file = self.movie_list_file
        creator.create_list(target_count)
        
        with open(self.movie_list_file, 'r', encoding='utf-8') as f:
            movies = json.load(f)
        
        return movies
    
    def step_2_download_scripts(self, movies, force=False):
        """Step 2: Download scripts from IMSDB"""
        print("\n" + "="*70)
        print("STEP 2: DOWNLOADING SCRIPTS FROM IMSDB")
        print("="*70)
        print(f"Target: {len(movies)} scripts\n")
        
        downloader = IMSDBScriptDownloader()
        results = downloader.download_from_movie_list(movies, force)
        
        downloader.print_summary()
        
        return results
    
    def step_3_scrape_imdb(self, movies):
        """Step 3: Scrape IMDB data"""
        print("\n" + "="*70)
        print("STEP 3: SCRAPING IMDB DATA")
        print("="*70)
        print(f"Target: {len(movies)} movies\n")
        
        scraper = IMDBScraper()
        results = scraper.scrape_batch(movies)
        
        return results
    
    def step_4_process_scripts(self):
        """Step 4: Process scripts with Universal Processor"""
        print("\n" + "="*70)
        print("STEP 4: PROCESSING SCRIPTS")
        print("="*70)
        
        processor = UniversalScriptProcessor(
            input_dir="data/scripts",
            output_dir="outputs/universal"
        )
        
        results = processor.run_batch()
        
        return results
    
    def step_5_create_dataset(self):
        """Step 5: Create master dataset"""
        print("\n" + "="*70)
        print("STEP 5: CREATING MASTER DATASET")
        print("="*70)
        
        # Combine IMDB data
        self.data_manager.combine_imdb_data()
        
        # Create master dataset
        df = self.data_manager.create_master_dataset()
        
        return df
    
    def step_6_generate_report(self):
        """Step 6: Generate final report"""
        print("\n" + "="*70)
        print("STEP 6: GENERATING FINAL REPORT")
        print("="*70)
        
        self.data_manager.print_summary()
        
        # Create summary file
        elapsed_time = time.time() - self.start_time
        hours = int(elapsed_time // 3600)
        minutes = int((elapsed_time % 3600) // 60)
        seconds = int(elapsed_time % 60)
        
        summary = {
            'completed_at': datetime.now().isoformat(),
            'total_time': f"{hours}h {minutes}m {seconds}s",
            'total_time_seconds': elapsed_time,
            'output_locations': {
                'movie_list': str(self.movie_list_file),
                'scripts': 'data/scripts/',
                'imdb_data': 'data/imdb_data/combined.json',
                'processed_scripts': 'outputs/universal/json/',
                'master_dataset_json': 'data/final_dataset/movies.json',
                'master_dataset_csv': 'data/final_dataset/movies.csv',
                'statistics': 'data/final_dataset/statistics.json'
            }
        }
        
        summary_path = Path('data/final_dataset/pipeline_summary.json')
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nPipeline summary saved: {summary_path}")
        
        return summary
    
    def run_full_pipeline(self, target_count=100, skip_steps=None):
        """Run complete pipeline"""
        self.start_time = time.time()
        skip_steps = skip_steps or []
        
        print("\n" + "="*80)
        print(" "*20 + "COMPLETE DATA COLLECTION PIPELINE")
        print("="*80)
        print(f"Target: {target_count} movies")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        try:
            # Step 1: Create movie list
            if 1 not in skip_steps:
                movies = self.step_1_create_movie_list(target_count)
            else:
                print("\n[SKIPPED] Step 1: Create movie list")
                with open(self.movie_list_file, 'r', encoding='utf-8') as f:
                    movies = json.load(f)
            
            # Step 2: Download scripts
            if 2 not in skip_steps:
                script_results = self.step_2_download_scripts(movies)
            else:
                print("\n[SKIPPED] Step 2: Download scripts")
            
            # Step 3: Scrape IMDB
            if 3 not in skip_steps:
                imdb_results = self.step_3_scrape_imdb(movies)
            else:
                print("\n[SKIPPED] Step 3: Scrape IMDB")
            
            # Step 4: Process scripts
            if 4 not in skip_steps:
                process_results = self.step_4_process_scripts()
            else:
                print("\n[SKIPPED] Step 4: Process scripts")
            
            # Step 5: Create dataset
            if 5 not in skip_steps:
                df = self.step_5_create_dataset()
            else:
                print("\n[SKIPPED] Step 5: Create dataset")
            
            # Step 6: Generate report
            if 6 not in skip_steps:
                summary = self.step_6_generate_report()
            else:
                print("\n[SKIPPED] Step 6: Generate report")
            
            # Final summary
            print("\n" + "="*80)
            print(" "*25 + "PIPELINE COMPLETE!")
            print("="*80)
            
            elapsed = time.time() - self.start_time
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            
            print(f"\nTotal time: {hours}h {minutes}m")
            print("\nOutput locations:")
            print("  1. Movie list: data_collection/movie_list.json")
            print("  2. Downloaded scripts: data/scripts/")
            print("  3. IMDB data: data/imdb_data/")
            print("  4. Processed scripts: outputs/universal/json/")
            print("  5. Master dataset (JSON): data/final_dataset/movies.json")
            print("  6. Master dataset (CSV): data/final_dataset/movies.csv")
            print("  7. Statistics: data/final_dataset/statistics.json")
            
            print("\n" + "="*80)
            print("Next steps:")
            print("  1. Open data/final_dataset/movies.csv in Excel")
            print("  2. Run: python analysis/explore_data.py")
            print("  3. Build ML models on the dataset")
            print("="*80 + "\n")
            
            return True
            
        except KeyboardInterrupt:
            print("\n\n[INTERRUPTED] Pipeline stopped by user")
            return False
        
        except Exception as e:
            print(f"\n\n[ERROR] Pipeline failed: {e}")
            import traceback
            traceback.print_exc()
            return False

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Complete Data Collection Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run full pipeline with 100 movies
  python run_complete_pipeline.py --count 100
  
  # Test with 10 movies
  python run_complete_pipeline.py --count 10
  
  # Skip certain steps
  python run_complete_pipeline.py --skip 1,2  # Skip list creation and download
  
  # Start from specific step
  python run_complete_pipeline.py --from-step 4  # Start from processing
        """
    )
    
    parser.add_argument(
        "--count", 
        type=int, 
        default=100, 
        help="Number of movies to collect (default: 100)"
    )
    
    parser.add_argument(
        "--skip", 
        type=str, 
        help="Skip specific steps (comma-separated, e.g., '1,2')"
    )
    
    parser.add_argument(
        "--from-step", 
        type=int, 
        help="Start from specific step (1-6)"
    )
    
    parser.add_argument(
        "--test",
        action="store_true",
        help="Test mode (only 5 movies)"
    )
    
    args = parser.parse_args()
    
    # Parse skip steps
    skip_steps = []
    if args.skip:
        skip_steps = [int(x) for x in args.skip.split(',')]
    
    if args.from_step:
        skip_steps = list(range(1, args.from_step))
    
    # Determine count
    count = 5 if args.test else args.count
    
    # Run pipeline
    pipeline = CompleteDataPipeline()
    success = pipeline.run_full_pipeline(count, skip_steps)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()