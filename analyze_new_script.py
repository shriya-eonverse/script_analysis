#!/usr/bin/env python3
"""
Analyze a NEW Screenplay Using RAG + LLM

This is the main entry point for analyzing new, unseen screenplays.
The system will:
1. Load the new screenplay
2. Retrieve similar scenes and patterns from the 24-film knowledge base
3. Use LLaMA 3 via Groq to analyze with retrieved context
4. Apply confidence scoring and hallucination detection
5. Generate final verdict (HIT/RISKY/FLOP)

Usage:
    python analyze_new_script.py path/to/screenplay.txt
    python analyze_new_script.py path/to/screenplay.txt --detailed
    python analyze_new_script.py path/to/screenplay.txt --save-json output.json
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any, Optional

# Add rag directory to path
RAG_DIR = Path(__file__).parent / "rag"
sys.path.insert(0, str(RAG_DIR))

from pipeline import ScreenplayAnalysisPipeline
from utils.confidence_validator import ConfidenceValidator

# Note: This file uses ASCII-only output to avoid encoding issues on Windows


class NewScriptAnalyzer:
    """Analyzes new, unseen screenplays using RAG + LLM"""
    
    def __init__(self):
        self.pipeline = ScreenplayAnalysisPipeline()
        self.confidence_validator = ConfidenceValidator()
    
    def analyze(self, script_path: str, save_json: Optional[str] = None, detailed: bool = False) -> Dict[str, Any]:
        """
        Main entry point: Analyze a new screenplay
        
        Args:
            script_path: Path to the screenplay file
            save_json: Optional path to save results as JSON
            detailed: Show detailed analysis output
            
        Returns:
            Complete analysis results with confidence scores and verdict
        """
        script_path = Path(script_path)
        
        # Validate script exists
        if not script_path.exists():
            return {
                "error": f"❌ Script not found: {script_path}",
                "status": "FAILED"
            }
        
        print(f"\n" + "="*80)
        print(f"ANALYZING NEW SCREENPLAY: {script_path.name}")
        print("="*80)
        
        # Step 1: Use RAG pipeline to analyze
        print(f"\n[1/3] Running RAG + LLM analysis...")
        try:
            analysis_result = self.pipeline.analyze_script(str(script_path))
        except Exception as e:
            return {
                "error": f"Error during analysis: {e}",
                "status": "FAILED"
            }
        
        if "error" in analysis_result:
            return analysis_result
        
        # Step 2: Add confidence scoring
        print(f"\n[2/3] Calculating confidence scores...")
        analysis = analysis_result.get("analysis", {})
        
        # Calculate confidence from LLM response
        verdict_from_llm = analysis.get("final_verdict", "Risky")
        
        verdict_text, confidence_metrics = self.confidence_validator.validate_verdict(
            verdict=verdict_from_llm,
            analysis=analysis,
            retrieved_context=analysis_result["retrieval_context"],
            script_summary=analysis.get("synopsis", "")
        )
        
        # Build confidence result dict from metrics object
        confidence_result = {
            "grounding_score": confidence_metrics.grounding_score,
            "consistency_score": confidence_metrics.consistency_score,
            "specificity_score": confidence_metrics.specificity_score,
            "overall_confidence": confidence_metrics.overall_confidence,
            "hallucinations": [{"type": f"Flag {i+1}", "description": h} for i, h in enumerate(confidence_metrics.hallucination_flags)],
            "is_hallucinating": confidence_metrics.is_hallucinating
        }
        
        # Step 3: Generate final verdict
        print(f"\n[3/3] Generating final verdict...")
        overall_confidence = confidence_result.get("overall_confidence", 0)
        
        # Verdict logic
        if overall_confidence >= 75:
            verdict = "HIT"
            emoji = "✅"
        elif overall_confidence >= 50:
            verdict = "RISKY"
            emoji = "⚠️"
        else:
            verdict = "FLOP"
            emoji = "❌"
        
        # Build final result
        final_result = {
            "metadata": analysis_result["metadata"],
            "analysis": analysis,
            "confidence": {
                **confidence_result,
                "verdict": verdict
            },
            "retrieval_context": analysis_result["retrieval_context"],
            "status": "SUCCESS"
        }
        
        # Display results
        self._display_results(final_result, detailed)
        
        # Save if requested
        if save_json:
            self._save_results(final_result, save_json)
        
        return final_result
    
    def _display_results(self, result: Dict[str, Any], detailed: bool = False):
        """Display analysis results in formatted output"""
        
        metadata = result["metadata"]
        analysis = result["analysis"]
        confidence = result["confidence"]
        
        print(f"\n{'='*80}")
        print(f"📊 ANALYSIS RESULTS")
        print(f"{'='*80}")
        
        print(f"\n🎯 SCRIPT METADATA")
        print(f"  Title:        {metadata.get('script_name')}")
        print(f"  Scenes:       {metadata.get('scene_count')}")
        print(f"  Script Path:  {metadata.get('script_path')}")
        
        print(f"\n📋 SYNOPSIS")
        print(f"  {analysis.get('synopsis', 'N/A')}")
        
        print(f"\n🎬 THREE-ACT STRUCTURE")
        three_acts = analysis.get("three_act_structure", {})
        print(f"  Act 1: {three_acts.get('act_1', 'N/A')}")
        print(f"  Act 2: {three_acts.get('act_2', 'N/A')}")
        print(f"  Act 3: {three_acts.get('act_3', 'N/A')}")
        
        print(f"\n❤️ EMOTIONAL ARC")
        emotion = analysis.get("emotional_arc", {})
        print(f"  Opening: {emotion.get('opening', 'N/A')}")
        print(f"  Midpoint: {emotion.get('midpoint', 'N/A')}")
        print(f"  Climax: {emotion.get('climax', 'N/A')}")
        
        print(f"\n💪 STRENGTHS")
        for strength in analysis.get("strengths", []):
            print(f"  ✓ {strength}")
        
        print(f"\n⚠️ WEAKNESSES")
        for weakness in analysis.get("weaknesses", []):
            print(f"  ✗ {weakness}")
        
        print(f"\n💡 EXPERT SUGGESTIONS")
        for suggestion in analysis.get("expert_suggestions", []):
            print(f"  • {suggestion}")
        
        print(f"\n🚩 RED FLAGS")
        red_flags = analysis.get("red_flags", [])
        if red_flags:
            for flag in red_flags:
                print(f"  ⚠️ {flag}")
        else:
            print(f"  ✓ No red flags detected")
        
        # Display confidence metrics
        print(f"\n{'='*80}")
        print(f"📊 CONFIDENCE ANALYSIS")
        print(f"{'='*80}")
        print(f"  Grounding Score:        {confidence.get('grounding_score', 0)}%")
        print(f"  Consistency Score:      {confidence.get('consistency_score', 0)}%")
        print(f"  Specificity Score:      {confidence.get('specificity_score', 0)}%")
        print(f"  Overall Confidence:     {confidence.get('overall_confidence', 0)}%")
        print(f"\n  Hallucination Flags:    {len(confidence.get('hallucinations', []))} detected")
        
        if confidence.get('hallucinations'):
            for halluc in confidence.get('hallucinations', []):
                print(f"    - {halluc.get('type')}: {halluc.get('description')}")
        
        # Final verdict
        verdict = confidence.get("verdict")
        emoji = "✅" if verdict == "HIT" else ("⚠️" if verdict == "RISKY" else "❌")
        
        print(f"\n{'='*80}")
        print(f"🏆 FINAL VERDICT: {emoji} {verdict}")
        print(f"{'='*80}")
        print(f"  Confidence: {confidence.get('overall_confidence')}%")
        print(f"  Recommendation: ", end="")
        
        if verdict == "HIT":
            print("GREENLIGHT - High confidence this will succeed")
        elif verdict == "RISKY":
            print("CONDITIONAL - Review suggestions and address weaknesses")
        else:
            print("PASS - Significant concerns identified")
        
        print(f"{'='*80}\n")
        
        if detailed and confidence.get('detailed_analysis'):
            print(f"\n📖 DETAILED ANALYSIS")
            print(f"{confidence.get('detailed_analysis')}\n")
    
    def _save_results(self, result: Dict[str, Any], output_path: str):
        """Save results to JSON file"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"\n✅ Results saved to: {output_path}")


def main():
    if len(sys.argv) < 2:
        print(f"""
Usage:
    python analyze_new_script.py path/to/screenplay.txt
    python analyze_new_script.py path/to/screenplay.txt --detailed
    python analyze_new_script.py path/to/screenplay.txt --save-json output.json

Options:
    --detailed              Show detailed analysis breakdown
    --save-json FILE        Save results to JSON file
    --help                  Show this message
""")
        sys.exit(1)
    
    script_path = sys.argv[1]
    detailed = "--detailed" in sys.argv
    
    # Extract save-json path if provided
    save_json = None
    for i, arg in enumerate(sys.argv):
        if arg == "--save-json" and i + 1 < len(sys.argv):
            save_json = sys.argv[i + 1]
            break
    
    # Run analysis
    analyzer = NewScriptAnalyzer()
    result = analyzer.analyze(script_path, save_json=save_json, detailed=detailed)
    
    if result.get("status") == "FAILED":
        print(f"\n[ERROR] {result.get('error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
