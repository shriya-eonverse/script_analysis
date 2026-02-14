#!/usr/bin/env python3
"""
Enhanced Screenplay Analysis with Deep Validation
Analyzes new, unseen screenplays using RAG + LLM + Multi-Pass Validation

Usage:
    python analyze_screenplay_enhanced.py path/to/screenplay.txt
    python analyze_screenplay_enhanced.py script.txt --save-json results.json
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any, Optional

# Add rag directory to path
RAG_DIR = Path(__file__).parent / "rag"
sys.path.insert(0, str(RAG_DIR))

from pipeline_validation import EnhancedScreenplayAnalysisPipeline


class EnhancedScreenplayAnalyzer:
    """
    Enhanced screenplay analyzer with deep validation
    """
    
    def __init__(self):
        self.pipeline = EnhancedScreenplayAnalysisPipeline()
    
    def analyze(self, script_path: str, save_json: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze screenplay with enhanced validation
        """
        script_path = Path(script_path)
        
        if not script_path.exists():
            print(f"\n[ERROR] Script not found: {script_path}")
            return {"status": "FAILED"}
        
        print(f"\n" + "="*80)
        print(f"ENHANCED SCREENPLAY ANALYSIS: {script_path.name}")
        print("="*80)
        
        # Run enhanced pipeline
        result = self.pipeline.analyze_script(str(script_path))
        
        # Display results
        self._display_results(result)
        
        # Save if requested
        if save_json:
            self._save_results(result, save_json)
        
        return result
    
    def _display_results(self, result: Dict[str, Any]):
        """Display analysis results"""
        
        if result.get("status") == "FAILED":
            print(f"\n[ERROR] Analysis failed: {result.get('error')}")
            return
        
        metadata = result.get("metadata", {})
        analysis = result.get("analysis", {})
        validation = result.get("validation", {})
        confidence = result.get("confidence", {})
        red_flags = result.get("red_flags_deep", {})
        
        print(f"\n" + "="*80)
        print(f"ANALYSIS RESULTS")
        print("="*80)
        
        # Metadata
        print(f"\n>> SCRIPT")
        print(f"  Title: {metadata.get('script_name')}")
        print(f"  Scenes: {metadata.get('scene_count')}")
        
        # Analysis sections from LLM
        print(f"\n>> SYNOPSIS")
        print(f"  {analysis.get('synopsis', 'N/A')}")
        
        print(f"\n>> THREE-ACT STRUCTURE")
        three_act = analysis.get('three_act_structure', 'N/A')
        if isinstance(three_act, dict):
            print(f"  ACT 1: {three_act.get('act_1', 'N/A')}")
            print(f"  ACT 2: {three_act.get('act_2', 'N/A')}")
            print(f"  ACT 3: {three_act.get('act_3', 'N/A')}")
        else:
            print(f"  {three_act}")
        
        print(f"\n>> EMOTIONAL ARC")
        emotional_arc = analysis.get('emotional_arc', 'N/A')
        if isinstance(emotional_arc, dict):
            print(f"  Opening: {emotional_arc.get('opening', 'N/A')}")
            print(f"  Rising: {emotional_arc.get('rising_action', 'N/A')}")
            print(f"  Climax: {emotional_arc.get('climax', 'N/A')}")
            print(f"  Resolution: {emotional_arc.get('resolution', 'N/A')}")
        else:
            print(f"  {emotional_arc}")
        
        print(f"\n>> STRENGTHS")
        strengths = analysis.get('strengths', [])
        if isinstance(strengths, list):
            for i, strength in enumerate(strengths, 1):
                print(f"  {i}. {strength}")
        else:
            print(f"  {strengths}")
        
        print(f"\n>> WEAKNESSES")
        weaknesses = analysis.get('weaknesses', [])
        if isinstance(weaknesses, list):
            for i, weakness in enumerate(weaknesses, 1):
                print(f"  {i}. {weakness}")
        else:
            print(f"  {weaknesses}")
        
        print(f"\n>> EXPERT SUGGESTIONS")
        suggestions = analysis.get('expert_suggestions', [])
        if isinstance(suggestions, list):
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        else:
            print(f"  {suggestions}")
        
        print(f"\n>> RED FLAGS")
        red_flag_analysis = analysis.get('red_flags', [])
        if isinstance(red_flag_analysis, list):
            for i, flag in enumerate(red_flag_analysis, 1):
                print(f"  {i}. {flag}")
        else:
            print(f"  {red_flag_analysis}")
        
        # Validation info
        print(f"\n>> CONTENT VALIDATION")
        grounding = validation.get("grounding_validation", {})
        print(f"  Grounding Score: {grounding.get('validation_score', 0):.0f}%")
        print(f"  Characters Found: {len(grounding.get('characters_found', []))}")
        if grounding.get('characters_hallucinated'):
            print(f"  [!] Hallucinated Characters: {', '.join(grounding['characters_hallucinated'])}")
        print(f"  Genre Accurate: {'Yes' if grounding.get('genre_accurate') else 'No'}")
        if grounding.get('critical_errors'):
            print(f"  [!] Critical Errors:")
            for error in grounding['critical_errors']:
                print(f"      - {error}")
        
        # Claim validation
        print(f"\n>> CLAIM VALIDATION")
        claim_score = validation.get("claim_validation_score", 0)
        print(f"  Claims Validated: {claim_score:.0f}%")
        print(f"  Passages Found: {validation.get('passage_count', {})}")
        
        # Confidence (recalculated)
        print(f"\n" + "="*80)
        print(f"RECALCULATED CONFIDENCE")
        print("="*80)
        print(f"  Original Confidence: {confidence.get('original_confidence', 0)}%")
        print(f"  Grounding Score: {confidence.get('grounding_score', 0):.0f}%")
        print(f"  Claim Validation: {confidence.get('claim_validation_score', 0):.0f}%")
        print(f"  Final Confidence: {confidence.get('overall_confidence', 0)}%")
        print(f"  Hallucination Flags: {confidence.get('hallucination_flags', 0)}")
        
        if confidence.get('critical_errors'):
            print(f"\n  [!] CRITICAL ISSUES:")
            for error in confidence['critical_errors']:
                print(f"      - {error}")
        
        # Deep red flags
        print(f"\n" + "="*80)
        print(f"DEEP RED FLAG ANALYSIS")
        print("="*80)
        print(f"  Total Flags: {red_flags.get('total_flags', 0)}")
        print(f"  Critical Flags: {red_flags.get('critical_count', 0)}")
        
        for flag in red_flags.get('flags', []):
            severity_marker = "[CRITICAL]" if flag['severity'] == "CRITICAL" else "[!]"
            print(f"\n  {severity_marker} {flag['type']} ({flag['severity']})")
            print(f"      Description: {flag['description']}")
            print(f"      Impact: {flag['impact']}")
        
        # Final verdict
        verdict = confidence.get('verdict', 'UNKNOWN')
        emoji = "[HIT]" if verdict == "HIT" else ("[RISKY]" if verdict == "RISKY" else "[FLOP]")
        
        print(f"\n" + "="*80)
        print(f"FINAL VERDICT: {emoji} {verdict}")
        print("="*80)
        print(f"  Confidence: {confidence.get('overall_confidence', 0)}%")
        
        if verdict == "HIT":
            print(f"  Status: GREENLIGHT - High confidence this will succeed")
        elif verdict == "RISKY":
            print(f"  Status: CONDITIONAL - Address critical errors and red flags")
        else:
            print(f"  Status: PASS - Significant concerns identified")
        
        print("="*80 + "\n")
    
    def _save_results(self, result: Dict[str, Any], output_path: str):
        """Save results to JSON"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"\n[OK] Results saved to: {output_path}")


def main():
    if len(sys.argv) < 2:
        print("""
Enhanced Screenplay Analysis with Deep Validation

Usage:
    python analyze_screenplay_enhanced.py path/to/screenplay.txt
    python analyze_screenplay_enhanced.py script.txt --save-json results.json

This enhanced analyzer performs:
    - Multi-pass script validation
    - Character & plot hallucination detection
    - Genre-aware context retrieval
    - Deep claim validation
    - Recalculated confidence scores
    - Critical red flag detection
""")
        sys.exit(1)
    
    script_path = sys.argv[1]
    
    # Extract save-json path if provided
    save_json = None
    for i, arg in enumerate(sys.argv):
        if arg == "--save-json" and i + 1 < len(sys.argv):
            save_json = sys.argv[i + 1]
            break
    
    # Run analysis
    analyzer = EnhancedScreenplayAnalyzer()
    result = analyzer.analyze(script_path, save_json=save_json)
    
    if result.get("status") == "FAILED":
        sys.exit(1)


if __name__ == "__main__":
    main()
