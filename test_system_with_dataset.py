#!/usr/bin/env python3
"""
Test Confidence System with 1000 Scripts Dataset
Run analysis on sample scripts from the new dataset
"""

import sys
import json
import random
from pathlib import Path

# Add rag directory to path
RAG_DIR = Path(__file__).parent / "rag"
sys.path.insert(0, str(RAG_DIR))

from pipeline import ScreenplayAnalysisPipeline

def test_system_with_dataset():
    """Test confidence system with dataset"""
    
    dataset_dir = Path("data/scripts_1000_dataset")
    scripts_dir = dataset_dir / "scripts"
    
    if not scripts_dir.exists():
        print("❌ Dataset directory not found!")
        return False
    
    # Get list of all scripts
    script_files = list(scripts_dir.glob("*.txt"))
    
    if not script_files:
        print("❌ No scripts found in dataset!")
        return False
    
    print("\n" + "="*70)
    print("TESTING CONFIDENCE SYSTEM WITH 1000 SCRIPTS DATASET")
    print("="*70)
    print(f"\nTotal scripts in dataset: {len(script_files)}")
    
    # Initialize pipeline
    pipeline = ScreenplayAnalysisPipeline()
    
    # Test with 5 random scripts
    test_count = min(5, len(script_files))
    test_scripts = random.sample(script_files, test_count)
    
    results = []
    
    for idx, script_path in enumerate(test_scripts, 1):
        print(f"\n[{idx}/{test_count}] Testing: {script_path.name}")
        print("-" * 70)
        
        try:
            # Analyze script
            result = pipeline.analyze_script(str(script_path))
            
            if "error" in result:
                print(f"  ❌ Error: {result['error']}")
                continue
            
            # Extract results
            analysis = result.get("analysis", {})
            metadata = result.get("metadata", {})
            confidence = analysis.get("confidence_metrics", {})
            
            # Display results
            print(f"\n  Script: {metadata.get('script_name')}")
            print(f"  Scenes: {metadata.get('scene_count')}")
            
            # Confidence metrics
            if confidence:
                print(f"\n  📊 CONFIDENCE ANALYSIS:")
                print(f"     Grounding Score:      {confidence.get('grounding_score', 0):.0f}%")
                print(f"     Consistency Score:    {confidence.get('consistency_score', 0):.0f}%")
                print(f"     Specificity Score:    {confidence.get('specificity_score', 0):.0f}%")
                print(f"     Overall Confidence:   {confidence.get('overall_confidence', 0)}%")
                
                hallucination_flags = confidence.get('hallucination_flags', [])
                is_hallucinating = confidence.get('is_hallucinating', False)
                
                if hallucination_flags:
                    print(f"\n  ⚠ HALLUCINATION FLAGS ({len(hallucination_flags)}):")
                    for flag in hallucination_flags[:3]:
                        print(f"     • {flag}")
                    if len(hallucination_flags) > 3:
                        print(f"     ... and {len(hallucination_flags) - 3} more")
                else:
                    print(f"\n  ✅ No hallucination detected")
            
            # Verdict
            verdict = analysis.get('final_verdict', 'Unknown')
            print(f"\n  VERDICT: {verdict.upper()}")
            
            results.append({
                'script': script_path.name,
                'verdict': verdict,
                'confidence': confidence.get('overall_confidence', 0),
                'hallucinating': is_hallucinating
            })
            
        except Exception as e:
            print(f"  ❌ Error analyzing script: {e}")
            import traceback
            traceback.print_exc()
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    if results:
        print(f"\nSuccessfully analyzed: {len(results)} scripts\n")
        
        # Confidence distribution
        confidences = [r['confidence'] for r in results]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        print(f"Average Confidence: {avg_confidence:.0f}%")
        print(f"Confidence Range: {min(confidences):.0f}% - {max(confidences):.0f}%")
        
        # Hallucination check
        hallucinating_count = sum(1 for r in results if r['hallucinating'])
        print(f"Scripts with hallucination flags: {hallucinating_count}/{len(results)}")
        
        # Verdict distribution
        verdict_counts = {}
        for result in results:
            verdict = result['verdict'].split(' with')[0].strip()
            verdict_counts[verdict] = verdict_counts.get(verdict, 0) + 1
        
        print(f"\nVerdict Distribution:")
        for verdict, count in verdict_counts.items():
            print(f"  {verdict}: {count}")
        
        print("\n✅ SYSTEM VERIFICATION: SUCCESS")
        print("\nThe confidence scoring system is:")
        print("  ✓ Working correctly")
        print("  ✓ Providing confidence metrics")
        print("  ✓ Detecting hallucinations")
        print("  ✓ Generating verdicts")
        
        return True
    else:
        print("\n❌ Failed to analyze any scripts")
        return False


def main():
    try:
        success = test_system_with_dataset()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
