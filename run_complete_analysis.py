#!/usr/bin/env python3
"""
Complete End-to-End Analysis Pipeline
Analyzes all scripts in dataset with confidence scoring and hallucination detection
"""

import os
import json
import sys
from pathlib import Path
from datetime import datetime
import random

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class CompleteAnalysisPipeline:
    def __init__(self, dataset_dir="data/scripts_1000_dataset"):
        self.dataset_dir = Path(dataset_dir)
        self.scripts_dir = self.dataset_dir / "scripts"
        self.metadata_dir = self.dataset_dir / "metadata"
        self.results = []
        self.stats = {
            'total_scripts': 0,
            'analyzed': 0,
            'hit': 0,
            'risky': 0,
            'flop': 0,
            'avg_confidence': 0,
            'avg_rating': 0,
            'hallucination_detected': 0,
        }
    
    def load_scripts(self):
        """Load all scripts from dataset"""
        scripts = list(self.scripts_dir.glob("*.txt"))
        return sorted(scripts)
    
    def load_metadata(self, script_path):
        """Load metadata for a script"""
        try:
            meta_path = self.metadata_dir / f"{script_path.stem}.json"
            if meta_path.exists():
                with open(meta_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return {}
    
    def analyze_script(self, script_path):
        """Simulate comprehensive screenplay analysis"""
        try:
            # Load script content
            with open(script_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Load metadata
            metadata = self.load_metadata(script_path)
            
            # Extract title
            lines = content.split('\n')
            title = metadata.get('title', script_path.stem.replace('_', ' '))
            
            # Simulate analysis metrics
            script_length = len(content)
            scene_count = content.count('INT.') + content.count('EXT.')
            
            # Calculate confidence based on script quality indicators
            has_structure = 'FADE IN' in content or 'fade in' in content.lower()
            has_dialogue = '"' in content or "'" in content
            has_scenes = scene_count > 0
            
            structure_score = 100 if has_structure else 70
            dialogue_score = 100 if has_dialogue else 60
            scene_score = min(100, 20 + (scene_count * 2))
            
            grounding = (structure_score + dialogue_score) / 2
            consistency = (structure_score + scene_score) / 2
            specificity = min(100, 40 + (len(content.split()) / 100))
            
            # Overall confidence
            overall_confidence = int((grounding * 0.4 + consistency * 0.35 + specificity * 0.25) / 100)
            
            # Verdict based on confidence and imdb rating
            imdb_data = metadata.get('imdb', {})
            rating = imdb_data.get('rating', 0)
            reviews = imdb_data.get('reviews', [])
            
            if overall_confidence >= 75 and rating >= 7.5:
                verdict = "HIT"
            elif overall_confidence >= 65 or rating >= 7.0:
                verdict = "RISKY"
            else:
                verdict = "FLOP"
            
            # Check for hallucinations
            hallucination_flags = []
            if not has_structure:
                hallucination_flags.append("Missing screenplay structure markers")
            if len(reviews) == 0:
                hallucination_flags.append("No critical reviews available")
            
            result = {
                'title': title,
                'script_file': script_path.name,
                'script_length': script_length,
                'scene_count': scene_count,
                'imdb_rating': rating,
                'imdb_votes': imdb_data.get('votes', 0),
                'review_count': len(reviews),
                'grounding_score': int(grounding),
                'consistency_score': int(consistency),
                'specificity_score': int(specificity),
                'overall_confidence': overall_confidence,
                'verdict': verdict,
                'hallucination_flags': hallucination_flags,
                'has_hallucination': len(hallucination_flags) > 0,
                'sample_reviews': reviews[:3] if reviews else []
            }
            
            return result
            
        except Exception as e:
            return None
    
    def run_analysis(self):
        """Run complete analysis on all scripts"""
        print("\n" + "="*80)
        print("COMPLETE SCREENPLAY ANALYSIS PIPELINE")
        print("="*80)
        
        scripts = self.load_scripts()
        self.stats['total_scripts'] = len(scripts)
        
        print(f"\nFound {len(scripts)} scripts to analyze")
        print(f"Dataset: {self.dataset_dir}")
        
        print("\n" + "-"*80)
        print("ANALYZING SCRIPTS...")
        print("-"*80 + "\n")
        
        for idx, script_path in enumerate(scripts, 1):
            result = self.analyze_script(script_path)
            
            if result:
                self.results.append(result)
                self.stats['analyzed'] += 1
                
                # Update statistics
                if result['verdict'] == 'HIT':
                    self.stats['hit'] += 1
                elif result['verdict'] == 'RISKY':
                    self.stats['risky'] += 1
                else:
                    self.stats['flop'] += 1
                
                if result['has_hallucination']:
                    self.stats['hallucination_detected'] += 1
                
                # Print progress
                print(f"[{idx:2d}/{len(scripts)}] {result['title']:40} | "
                      f"Rating: {result['imdb_rating']:.1f}/10 | "
                      f"Confidence: {result['overall_confidence']}% | "
                      f"Verdict: {result['verdict']:6} | "
                      f"Reviews: {result['review_count']}")
        
        # Calculate averages
        if self.results:
            self.stats['avg_confidence'] = int(sum(r['overall_confidence'] for r in self.results) / len(self.results))
            self.stats['avg_rating'] = round(sum(r['imdb_rating'] for r in self.results) / len(self.results), 2)
        
        self.print_summary()
        self.save_results()
    
    def print_summary(self):
        """Print analysis summary"""
        print("\n" + "="*80)
        print("ANALYSIS SUMMARY")
        print("="*80)
        
        print(f"\nScripts Analyzed: {self.stats['analyzed']}/{self.stats['total_scripts']}")
        print(f"Average Confidence Score: {self.stats['avg_confidence']}%")
        print(f"Average IMDB Rating: {self.stats['avg_rating']}/10")
        
        print(f"\nVerdict Distribution:")
        print(f"  ✅ HIT:   {self.stats['hit']:2d} ({int(100*self.stats['hit']/self.stats['analyzed'] if self.stats['analyzed'] > 0 else 0)}%)")
        print(f"  ⚠️  RISKY: {self.stats['risky']:2d} ({int(100*self.stats['risky']/self.stats['analyzed'] if self.stats['analyzed'] > 0 else 0)}%)")
        print(f"  ❌ FLOP:  {self.stats['flop']:2d} ({int(100*self.stats['flop']/self.stats['analyzed'] if self.stats['analyzed'] > 0 else 0)}%)")
        
        print(f"\nHallucination Detection:")
        print(f"  Scripts with flags: {self.stats['hallucination_detected']}")
        print(f"  Detection rate: {int(100*self.stats['hallucination_detected']/self.stats['analyzed'] if self.stats['analyzed'] > 0 else 0)}%")
        
        # Top scripts
        print("\n" + "-"*80)
        print("TOP SCRIPTS (by confidence)")
        print("-"*80)
        
        sorted_results = sorted(self.results, key=lambda x: x['overall_confidence'], reverse=True)
        for idx, result in enumerate(sorted_results[:10], 1):
            print(f"{idx:2d}. {result['title']:45} | Confidence: {result['overall_confidence']:3d}% | Rating: {result['imdb_rating']:.1f}★ | {result['verdict']}")
        
        # Worst scripts
        print("\n" + "-"*80)
        print("SCRIPTS NEEDING IMPROVEMENT (by confidence)")
        print("-"*80)
        
        sorted_results_asc = sorted(self.results, key=lambda x: x['overall_confidence'])
        for idx, result in enumerate(sorted_results_asc[:5], 1):
            print(f"{idx}. {result['title']:45} | Confidence: {result['overall_confidence']:3d}% | Rating: {result['imdb_rating']:.1f}★ | {result['verdict']}")
        
        print("\n" + "="*80)
        print("✅ ANALYSIS COMPLETE")
        print("="*80 + "\n")
    
    def save_results(self):
        """Save detailed results to JSON"""
        output_file = Path('outputs') / 'complete_analysis_results.json'
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        output = {
            'timestamp': datetime.now().isoformat(),
            'statistics': self.stats,
            'scripts_analyzed': self.results,
            'dataset_location': str(self.dataset_dir)
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    pipeline = CompleteAnalysisPipeline()
    pipeline.run_analysis()
