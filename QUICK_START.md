# RAG + LLM Screenplay Analysis - Quick Reference

## What This System Does

Analyzes **NEW screenplays** using a 24-film knowledge base + AI:
1. Retrieves relevant scenes from your knowledge base
2. Sends to LLaMA 3 AI for intelligent analysis  
3. Scores confidence (grounding, consistency, specificity)
4. Flags hallucinations automatically
5. Generates HIT | RISKY | FLOP verdict with % confidence

## How to Use (3 Steps)

### Step 1: Prepare Your Screenplay
- Save as `.txt` file
- Include proper screenplay formatting (INT/EXT scene headings)
- File can be anywhere

### Step 2: Run Analysis
```bash
cd d:\EONVERSE
python analyze_new_script.py your_screenplay.txt
```

### Step 3: Review Results
- **Console output** shows analysis + verdict
- **JSON file** (optional) has full details

## Command Examples

```bash
# Basic analysis - shows in console
python analyze_new_script.py script.txt

# Save results to JSON
python analyze_new_script.py script.txt --save-json results.json

# Show detailed breakdown
python analyze_new_script.py script.txt --detailed

# All options
python analyze_new_script.py script.txt --detailed --save-json results.json
```

## What You Get

**Analysis Output:**
- ✓ Synopsis (AI-generated summary)
- ✓ 3-act structure (Act 1 → Act 2 → Act 3)
- ✓ Emotional arc (Opening → Midpoint → Climax)
- ✓ Strengths (what works)
- ✓ Weaknesses (what needs work)
- ✓ Expert suggestions (how to improve)
- ✓ Red flags (potential issues)

**Confidence Scores:**
- Grounding (0-100%): How well backed by script
- Consistency (0-100%): Internal logic sound?
- Specificity (0-100%): Specific vs vague?
- **Overall Confidence (0-100%)**

**Hallucination Flags:**
- Ungrounded claims
- Generic language
- Underdeveloped sections
- Verdict-analysis mismatch
- Internal contradictions

**Final Verdict:**
- **HIT** ← Confidence ≥ 75% (GREENLIGHT)
- **RISKY** ← Confidence 50-75% (CONDITIONAL)
- **FLOP** ← Confidence < 50% (PASS)

## Knowledge Base (24 Real Scripts)

The system retrieves context from:
- **Scenes Index:** Similar screenplay scenes (57 vectors)
- **Transcripts Index:** Expert advice (3 vectors)
- **Analytics Index:** Movie patterns/ratings (60 vectors)

All from IMSDB + IMDB ratings (7.7-9.3 stars)

## Example Output

```
================================================================================
ANALYZING NEW SCREENPLAY: my_script.txt
================================================================================

>> SYNOPSIS
A story about Emma, a writer discovering her voice...

>> STRENGTHS
+ Character-driven narrative
+ Effective montage sequence
+ Tension with producer character

>> WEAKNESSES
- Abrupt scene transitions
- Underdeveloped secondary character
- Lacks sensory details

>> EXPERT SUGGESTIONS
* Add more context to inciting incident
* Deepen backstory for emotional resonance
* Enhance world-building with descriptions

>> RED FLAGS
! Relies on implied events rather than shown
! Market for writer stories is limited
! Needs clearer stakes and tension

================================================================================
>> CONFIDENCE ANALYSIS
================================================================================
Grounding Score:        90%
Consistency Score:      65%
Specificity Score:      51%
Overall Confidence:     66%

Hallucination Flags:    1 detected
  - Generic language in recommendations

================================================================================
FINAL VERDICT: [RISKY] RISKY
================================================================================
Confidence: 66%
Recommendation: CONDITIONAL - Address weaknesses, follow suggestions
================================================================================
```

## Key Metrics Explained

**Grounding (40% weight):**
- Does AI reference actual scenes from your script?
- Uses keywords: scene, character, dialogue, moment, action
- Higher = AI is reading your script carefully
- Lower = AI is making generic statements

**Consistency (35% weight):**
- Are the suggestions logically consistent?
- Do strengths match the analysis?
- Does verdict align with findings?
- Higher = coherent, logical analysis
- Lower = contradictions detected

**Specificity (25% weight):**
- Is feedback specific or vague?
- Examples: "specific" vs "might be something"
- Higher = concrete, actionable feedback
- Lower = generic corporate-speak

**Overall Confidence:**
- Weighted average: (Grounding×0.4) + (Consistency×0.35) + (Specificity×0.25)
- Reduced by 5% per hallucination flag detected
- Determines final verdict threshold

## Verdict Interpretation

**HIT (75%+ confidence)**
- Strong recommendation to greenlight
- Script meets quality standards
- AI findings are well-grounded and specific
- Market potential likely positive

**RISKY (50-75% confidence)**
- Conditional recommendation
- Review suggested improvements first
- Address flagged weaknesses
- Some uncertainty in analysis quality
- Potential upside with revisions

**FLOP (<50% confidence)**
- Significant concerns identified
- Consider fundamental changes
- Low confidence in analysis
- Weak market positioning
- Major structural issues

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Script not found" | Use absolute path or place in `d:\EONVERSE` |
| "GROQ_API_KEY not set" | Create `rag/.env` with your API key |
| "FAISS index error" | Run `python rag/build_indexes.py --force-rebuild` |
| Low confidence scores | Check Red Flags section - script may be underdeveloped |
| Slow analysis | First run loads indexes (~5 seconds), subsequent runs faster |

## API Requirements

System needs:
- ✓ **Groq API key** (free tier available)
- ✓ **Python 3.8+** (already installed)
- ✓ **Internet connection** (for Groq API calls)

Get Groq API key: https://console.groq.com

## Files & Locations

```
d:\EONVERSE\
├── analyze_new_script.py          ← MAIN ENTRY POINT
├── test_new_screenplay.txt        ← Example screenplay
├── RAG_SYSTEM_GUIDE.md            ← Full documentation
├── data/
│   └── scripts_1000_dataset/       ← 24-film knowledge base
│       ├── scripts/                ← 24 screenplays
│       └── metadata/               ← IMDB data
└── rag/
    ├── pipeline.py                 ← RAG orchestration
    ├── indexes/                    ← FAISS vectors
    └── utils/                      ← Confidence scoring
```

## One-Liner Quick Start

```bash
cd d:\EONVERSE && python analyze_new_script.py test_new_screenplay.txt
```

This analyzes the included test screenplay and shows full output.

---

**System Status:** ✅ READY FOR PRODUCTION USE

You have everything you need to analyze screenplays intelligently.
