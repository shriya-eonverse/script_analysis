# Complete Command Reference - Enhanced Screenplay Analysis

## Essential Commands

### Analyze a Screenplay
```bash
python analyze_screenplay_enhanced.py screenplay.txt
```

### Analyze and Save Results
```bash
python analyze_screenplay_enhanced.py screenplay.txt --save-json results.json
```

### Test with CARS 2
```bash
python analyze_screenplay_enhanced.py 1.txt
```

### Test and Save CARS 2 Results
```bash
python analyze_screenplay_enhanced.py 1.txt --save-json cars2_analysis.json
```

---

## Command Structure

### Basic Format
```
python analyze_screenplay_enhanced.py <screenplay_path> [OPTIONS]
```

### Arguments
- `screenplay_path`: Required. Path to screenplay file (e.g., `script.txt`, `1.txt`)

### Options
- `--save-json <output_path>`: Optional. Save full analysis as JSON to specified file

### Examples

**Minimal**:
```bash
python analyze_screenplay_enhanced.py script.txt
```

**With JSON Save**:
```bash
python analyze_screenplay_enhanced.py script.txt --save-json analysis.json
```

**With Full Paths**:
```bash
python analyze_screenplay_enhanced.py d:\EONVERSE\screenplays\my_script.txt --save-json d:\EONVERSE\results\analysis.json
```

**CARS 2 Test**:
```bash
python analyze_screenplay_enhanced.py 1.txt --save-json cars2_enhanced.json
```

---

## Output Examples

### Console Output Structure

```
================================================================================
ENHANCED SCREENPLAY ANALYSIS: {filename}
================================================================================

[STEP 1/6] Loading screenplay...
  Title: {Title}
  Scenes detected: {number}

[STEP 2/6] Extracting story skeleton...
  Characters found: {number}
  Genre detected: {genre}

[STEP 3/6] Validating story skeleton...
  Validation score: {percentage}%

[STEP 4/6] Retrieving context (genre-aware)...
  Retrieved {number} scenes
  Retrieved {number} expert tips

[STEP 5/6] Analyzing with LLaMA 3...

[STEP 6/6] Validating analysis claims...
  Claim validation score: {percentage}%

================================================================================
ANALYSIS RESULTS
================================================================================

>> SCRIPT
  Title: {title}
  Scenes: {number}

>> SYNOPSIS
  {synopsis text}

>> CONTENT VALIDATION
  Grounding Score: {percentage}%
  Characters Found: {number}
  Genre Accurate: {Yes/No}
  [!] Critical Errors:
      - {error message}

>> CLAIM VALIDATION
  Claims Validated: {percentage}%
  Passages Found: {dict with counts}

================================================================================
RECALCULATED CONFIDENCE
================================================================================
  Original Confidence: {percentage}%
  Grounding Score: {percentage}%
  Claim Validation: {percentage}%
  Final Confidence: {percentage}%
  Hallucination Flags: {number}
  [!] CRITICAL ISSUES:
      - {error message}

================================================================================
DEEP RED FLAG ANALYSIS
================================================================================
  Total Flags: {number}
  Critical Flags: {number}
  [!] {FLAG_TYPE} ({SEVERITY})
      Description: {description}
      Impact: {impact}

================================================================================
FINAL VERDICT: [{VERDICT}] {VERDICT}
================================================================================
  Confidence: {percentage}%
  Status: {status message}
================================================================================

[OK] Results saved to: {filepath}
```

---

## JSON Output Format

```json
{
  "metadata": {
    "script_name": "CARS 2",
    "script_path": "1.txt",
    "scene_count": 112
  },
  "analysis": {
    "synopsis": "...",
    "three_act_structure": {
      "act_1": "...",
      "act_2": "...",
      "act_3": "..."
    },
    "emotional_arc": {
      "opening": "...",
      "midpoint": "...",
      "climax": "..."
    },
    "strengths": ["...", "...", "..."],
    "weaknesses": ["...", "...", "..."],
    "expert_suggestions": ["...", "...", "..."],
    "red_flags": ["...", "...", "..."],
    "final_verdict": "Hit with confidence of X%",
    "confidence_metrics": {
      "grounding_score": 100.0,
      "consistency_score": 65.0,
      "specificity_score": 45.25,
      "overall_confidence": 74,
      "hallucination_flags": [],
      "is_hallucinating": false
    }
  },
  "validation": {
    "grounding_validation": {
      "validation_score": 65.0,
      "characters_found": ["CHARACTER_1", "CHARACTER_2"],
      "characters_hallucinated": [],
      "genre_accurate": true,
      "critical_errors": ["error message"]
    },
    "claim_validation_score": 60.02314814814815,
    "passage_count": {
      "dialogue": 97,
      "action": 112
    }
  },
  "confidence": {
    "original_confidence": 50,
    "grounding_score": 65.0,
    "claim_validation_score": 60.02314814814815,
    "overall_confidence": 56,
    "verdict": "RISKY",
    "hallucination_flags": 1,
    "critical_errors": ["error message"]
  },
  "retrieval_context": {
    "scenes_referenced": 3,
    "expert_tips_referenced": 2,
    "detected_genre": "action",
    "genre_confidence": 0.9238349414904536
  },
  "red_flags_deep": {
    "total_flags": 1,
    "critical_count": 0,
    "flags": [
      {
        "type": "UNSUPPORTED_CLAIMS",
        "severity": "MEDIUM",
        "description": "4 analysis claims have weak or no script support",
        "impact": "Recommendations may be off-target"
      }
    ]
  },
  "status": "SUCCESS"
}
```

---

## Practical Examples

### Example 1: Analyze Comedy Screenplay

```bash
cd d:\EONVERSE
python analyze_screenplay_enhanced.py screenplays/funny_script.txt --save-json results/comedy_analysis.json
```

**Expected Output**:
```
[STEP 2/6] Extracting story skeleton...
  Genre detected: comedy

[STEP 4/6] Retrieving context (genre-aware)...
  Retrieved from: Superbad, The Hangover, Bridesmaids
```

### Example 2: Analyze with Path Containing Spaces

```bash
python analyze_screenplay_enhanced.py "My Screenplay Folder/Script Title.txt" --save-json "Results/Script Title Analysis.json"
```

### Example 3: Batch Analysis

```bash
# Analyze multiple scripts
for script in screenplays/*.txt; do
  python analyze_screenplay_enhanced.py "$script" --save-json "results/${script%.txt}.json"
done
```

### Example 4: Compare Original vs Enhanced

```bash
# Run both systems
python analyze_new_script.py screenplay.txt > original.json
python analyze_screenplay_enhanced.py screenplay.txt > enhanced.json

# Compare results (using your preferred diff tool)
diff original.json enhanced.json
```

---

## Interpreting Results

### Confidence Levels

| Level | Verdict | Meaning |
|-------|---------|---------|
| ≥ 75% | HIT | ✅ Greenlight with confidence |
| 50-75% | RISKY | ⚠️ Needs conditional approval |
| < 50% | FLOP | ❌ Pass or major revisions |

### Red Flag Severity

| Severity | Action | Example |
|----------|--------|---------|
| CRITICAL | Must fix | Hallucinated main character |
| HIGH | Major concern | Completely wrong genre |
| MEDIUM | Notable issue | Some unsupported claims |

### Validation Scores

| Metric | What It Means | Good Score |
|--------|---------------|-----------|
| Grounding Score | Accuracy of characters/plot | 75%+ |
| Claim Validation | % of claims supported by script | 75%+ |
| Genre Accuracy | Genre detected correctly | Yes |
| Overall Confidence | Final verdict confidence | 75%+ for HIT |

---

## File Locations

### Input Files
- Screenplays: Place in any directory
- CARS 2 test: `d:\EONVERSE\1.txt`

### Output Files (if saved)
- JSON results: Wherever you specify with `--save-json`
- Console output: Always displayed in terminal
- Example: `d:\EONVERSE\cars2_enhanced_analysis.json`

---

## Troubleshooting Commands

### Check Python Installation
```bash
python --version
```

### Check Current Directory
```bash
cd d:\EONVERSE
dir
```

### Verify Script Exists
```bash
dir 1.txt
dir screenplays\*.txt
```

### Run with Debug Output
```bash
python -u analyze_screenplay_enhanced.py 1.txt
```

### Check Python Path
```bash
python -c "import sys; print(sys.path)"
```

---

## Advanced Usage

### Using Full Paths

```bash
python d:\EONVERSE\analyze_screenplay_enhanced.py d:\EONVERSE\1.txt --save-json d:\EONVERSE\results\cars2.json
```

### Using Relative Paths

```bash
cd d:\EONVERSE
python analyze_screenplay_enhanced.py screenplays/script.txt --save-json results/analysis.json
```

### Capturing Output to File

```bash
python analyze_screenplay_enhanced.py script.txt > analysis_output.txt 2>&1
```

### Using with JSON Pretty-Printer

```bash
python analyze_screenplay_enhanced.py script.txt --save-json results.json
# Then view with:
python -m json.tool results.json
```

---

## Performance Benchmarks

### Typical Processing Times

```
Loading screenplay:        ~1 second
Genre detection:           ~0.2 seconds
Grounding validation:      ~0.5 seconds
Context retrieval:         ~1 second
LLM analysis:              ~5-10 seconds
Claim validation:          ~1 second
Total:                     ~7-13 seconds
```

### Optimizations

**For faster processing**:
- Use shorter screenplays
- Reduce LLM analysis depth
- Cache genre results

**For better accuracy**:
- Use longer screenplays (more data)
- Adjust validation weights
- Fine-tune genre keywords

---

## Integration Examples

### Using in Python Script

```python
from analyze_screenplay_enhanced import EnhancedScreenplayAnalyzer

analyzer = EnhancedScreenplayAnalyzer()
result = analyzer.analyze("screenplay.txt", save_json="results.json")

print(f"Confidence: {result['confidence']['overall_confidence']}%")
print(f"Verdict: {result['confidence']['verdict']}")
```

### Batch Processing

```python
from pathlib import Path

scripts_dir = Path("screenplays")
for script_path in scripts_dir.glob("*.txt"):
    result = analyzer.analyze(str(script_path))
    print(f"{script_path.name}: {result['confidence']['verdict']}")
```

---

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Script file not found |
| 1 | Analysis failed |

---

## Common Errors & Solutions

### Error: "Script file not found"
```
python analyze_screenplay_enhanced.py nonexistent.txt
↓
[ERROR] Script not found: nonexistent.txt
```
**Solution**: Check file exists: `dir screenplay.txt`

### Error: "ModuleNotFoundError"
```
ModuleNotFoundError: No module named 'rag'
```
**Solution**: Ensure current directory is `d:\EONVERSE`

### Error: "No such file or directory"
```
FileNotFoundError: [Errno 2] No such file or directory: 'screenplay.txt'
```
**Solution**: Use full path or check file exists

---

## Quick Reference

**Run analysis**:
```bash
python analyze_screenplay_enhanced.py script.txt
```

**Save results**:
```bash
python analyze_screenplay_enhanced.py script.txt --save-json results.json
```

**Test system**:
```bash
python analyze_screenplay_enhanced.py 1.txt --save-json cars2_test.json
```

**View JSON results**:
```bash
python -m json.tool cars2_test.json
```

---

## Support Resources

**Documentation Files**:
- `ENHANCED_SYSTEM_GUIDE.md` - Complete architecture and configuration
- `IMPLEMENTATION_COMPLETE.md` - Technical implementation details
- `BEFORE_AND_AFTER.md` - Comparative analysis and improvements
- `GET_STARTED_ENHANCED.md` - Quick start guide with examples
- `DELIVERY_SUMMARY.md` - Delivery status and file locations
- `COMMAND_REFERENCE.md` - This file

**Example Output**:
- `cars2_enhanced_analysis.json` - Complete JSON output example

---

**Ready to analyze screenplays?** Start with:
```bash
python analyze_screenplay_enhanced.py your_screenplay.txt --save-json results.json
```
