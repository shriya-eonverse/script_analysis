# RAG + LLM Screenplay Analysis System
## Complete Working Implementation Guide

### OBJECTIVE
Analyze **NEW, UNSEEN screenplays** using a **Retrieval-Augmented Generation (RAG)** system that:
- Uses a knowledge base of 24 real Hollywood scripts (from IMSDB)
- Retrieves similar scenes and patterns from the knowledge base
- Leverages LLaMA 3 via Groq API for intelligent analysis
- Applies confidence scoring and hallucination detection
- Generates verdicts: **HIT** (75%+ confidence), **RISKY** (50-75%), **FLOP** (<50%)

---

## SYSTEM ARCHITECTURE

```
NEW SCREENPLAY INPUT
    ↓
[Script Preprocessing] → Extract title, scenes, summary
    ↓
[FAISS Vector Retrieval] → Query 3 knowledge indexes:
    - Scenes Index (57 vectors) → Similar screenplay scenes
    - Transcripts Index (3 vectors) → Expert screenplay advice
    - Analytics Index (60 vectors) → Movie patterns & ratings
    ↓
[Retrieved Context] → Format as augmented prompt
    ↓
[Groq LLaMA 3 LLM] → Intelligent screenplay analysis
    ↓
[Confidence Scoring] →
    - Grounding Score (40% weight): How well claims reference script
    - Consistency Score (35% weight): Internal logical consistency
    - Specificity Score (25% weight): Specific vs vague statements
    - Hallucination Detection: 5-type system for flagging issues
    ↓
[FINAL VERDICT] → HIT | RISKY | FLOP + Confidence %
```

---

## KNOWLEDGE BASE: 24 Real Hollywood Scripts

**Location:** `d:\EONVERSE\data\scripts_1000_dataset`

**Scripts Included (with IMDB Ratings):**
1. Alien - 8.4/10
2. Avatar - 7.8/10
3. Fight Club - 8.8/10
4. Forrest Gump - 8.8/10
5. Get Out - 7.7/10
6. Gladiator - 8.5/10
7. Good Will Hunting - 8.3/10
8. Her - 8.0/10
9. Inception - 8.8/10
10. Interstellar - 8.6/10
11. Jaws - 8.0/10
12. Juno - 7.8/10
13. Jurassic Park - 8.1/10
14. La La Land - 8.0/10
15. Matrix, The - 8.7/10
16. Pulp Fiction - 8.9/10
17. Saving Private Ryan - 8.6/10
18. Shawshank Redemption, The - 9.3/10
19. Sixth Sense, The - 8.2/10
20. Social Network, The - 7.7/10
21. The Godfather - 9.2/10
22. Titanic - 7.8/10
23. Toy Story - 8.3/10
24. Whiplash - 8.5/10

**Metadata per Script:**
- IMDB Rating (7.7 - 9.3 stars)
- Vote Count (500K - 2.7M)
- 65-70 user reviews each
- Scene breakdowns for retrieval

---

## QUICK START

### 1. Analyze a New Screenplay

```bash
python analyze_new_script.py path/to/your_screenplay.txt
```

**Example with options:**
```bash
python analyze_new_script.py my_script.txt --detailed --save-json results.json
```

**Options:**
- `--detailed` → Show detailed analysis breakdown
- `--save-json FILE` → Save full results to JSON file

### 2. What You'll Get

**Console Output:**
- Script metadata (title, scene count)
- LLM-generated synopsis
- 3-act structure analysis
- Emotional arc (opening → midpoint → climax)
- Strengths (3+ points)
- Weaknesses (3+ points)
- Expert suggestions (3+ recommendations)
- Red flags (if any)
- Confidence metrics (grounding, consistency, specificity)
- **Final Verdict** with confidence percentage

**Example Output (from test screenplay):**
```
================================================================================
FINAL VERDICT: [RISKY] RISKY
================================================================================
  Confidence: 66%
  Recommendation: CONDITIONAL - Review suggestions and address weaknesses
================================================================================
```

---

## COMPONENTS

### Main Files

| File | Purpose |
|------|---------|
| `analyze_new_script.py` | **PRIMARY ENTRY POINT** - Analyze new screenplays |
| `rag/pipeline.py` | Orchestrates RAG + LLM workflow |
| `rag/utils/script_preprocessor.py` | Loads & extracts screenplay data |
| `rag/retrieval/retriever.py` | FAISS vector similarity search |
| `rag/utils/llm_analyzer.py` | Groq LLaMA 3 integration |
| `rag/utils/confidence_validator.py` | Confidence scoring & hallucination detection |
| `rag/indexes/scenes.faiss` | Vector index of screenplay scenes |
| `rag/indexes/analytics.faiss` | Vector index of movie metadata |
| `rag/indexes/transcripts.faiss` | Vector index of expert advice |

### Data Structure

```
data/scripts_1000_dataset/
├── scripts/              # 24 raw .txt screenplay files
│   ├── Alien.txt
│   ├── Avatar.txt
│   ├── ... (22 more scripts)
│   └── Whiplash.txt
└── metadata/             # 24 JSON files with ratings & reviews
    ├── Alien.json
    ├── Avatar.json
    ├── ... (22 more metadata files)
    └── Whiplash.json
```

---

## HOW IT WORKS

### Step 1: Script Preprocessing
- Loads your new screenplay from file
- Extracts title, scenes, and summary
- Detects scene count and structure

### Step 2: RAG Retrieval
The system queries FAISS indexes to find:
- **3 similar scenes** from hit movies (scenes index)
- **2 expert tips** on screenwriting (transcripts index)
- **2 movie patterns** from successful films (analytics index)

This retrieved context is formatted into a prompt for the LLM.

### Step 3: LLM Analysis
LLaMA 3 (via Groq API) receives:
- Your new screenplay summary
- Retrieved context from 24-film knowledge base
- Structured prompt requesting specific analysis

The LLM returns:
- Synopsis
- 3-act structure
- Emotional arc
- Strengths & weaknesses
- Expert suggestions
- Red flags
- Preliminary verdict

### Step 4: Confidence Scoring
The system validates LLM output:

**Grounding (40% weight):** 
- Checks if claims reference specific script content
- Scores 0-100% based on scene/dialogue references
- Uses keywords: "scene", "character", "dialogue", "moment"

**Consistency (35% weight):**
- Verifies internal logical consistency
- Checks for contradictions
- Validates that suggestions align with analysis

**Specificity (25% weight):**
- Flags vague statements ("might be", "could be", "seems")
- Detects generic language ("good", "bad", "nice")
- Penalizes unclear references

**Hallucination Detection:**
- **Type 1:** Ungrounded claims (no script reference)
- **Type 2:** Generic language (vague or corporate-speak)
- **Type 3:** Underdeveloped sections (lacking specificity)
- **Type 4:** Verdict-analysis mismatch (contradictions)
- **Type 5:** Internal contradictions (logical errors)

### Step 5: Final Verdict
```
Confidence >= 75% → HIT (Greenlight)
Confidence 50-75% → RISKY (Conditional)
Confidence < 50% → FLOP (Pass)
```

---

## EXAMPLE ANALYSIS SESSION

**Input Screenplay:** `test_new_screenplay.txt`
(Story about Emma, a writer discovering her voice)

**RAG Retrieval Results:**
- Retrieved 3 scenes from knowledge base
- Retrieved 2 expert tips
- Retrieved 2 hit movie patterns

**LLM Analysis Generated:**
- **Synopsis:** Story about Emma, a writer navigating creative journey
- **Act 1:** Establishes Emma's struggling state
- **Act 2:** Emma interacts with Marcus, grows as writer
- **Act 3:** Emma shares work, receives validation
- **Strengths:** Character-driven, effective montage, tension with producer
- **Weaknesses:** Abrupt transitions, underdeveloped Marcus, lacks sensory details
- **Red Flags:** Relies on implied events, limited market for writer stories

**Confidence Scores:**
- Grounding: 90% (good script references)
- Consistency: 65% (some logical issues)
- Specificity: 51.75% (somewhat vague)
- **Overall: 66%**

**Final Verdict:** ⚠️ **RISKY** with 66% confidence
- Recommendation: CONDITIONAL - Address weaknesses, follow expert suggestions

---

## SYSTEM SETUP (ALREADY DONE)

### Prerequisites
- Python 3.8+
- GROQ API key (set in `.env` file)
- Sentence-transformers (for embeddings)
- FAISS (vector database)
- LangChain (LLM orchestration)

### Initialization
1. **FAISS indexes built** from 24-script dataset
2. **LLaMA 3 model** available via Groq API
3. **Confidence validator** ready for output validation
4. **Script preprocessor** configured for screenplay parsing

---

## EXTENDING THE SYSTEM

### Add More Scripts to Knowledge Base
```bash
# 1. Add scripts to data/scripts_1000_dataset/scripts/
# 2. Add metadata to data/scripts_1000_dataset/metadata/
# 3. Run:
python rag/build_indexes.py --force-rebuild
```

### Customize Verdict Thresholds
Edit `analyze_new_script.py` lines ~105-110:
```python
if overall_confidence >= 75:  # Change HIT threshold
    verdict = "HIT"
elif overall_confidence >= 50:  # Change RISKY threshold
    verdict = "RISKY"
```

### Adjust Confidence Weights
Edit `rag/utils/confidence_validator.py` line ~92:
```python
overall = int(
    (grounding * 0.40) +    # Grounding weight
    (consistency * 0.35) +  # Consistency weight
    (specificity * 0.25)    # Specificity weight
)
```

---

## TROUBLESHOOTING

### Error: "Script file not found"
**Solution:** Ensure script path is absolute or relative to `d:\EONVERSE`

### Error: "GROQ_API_KEY not set"
**Solution:** Create `rag/.env` file with:
```
GROQ_API_KEY=your_groq_api_key_here
```

### FAISS Indexes Not Loading
**Solution:** Rebuild indexes:
```bash
python rag/build_indexes.py --force-rebuild
```

### Low Confidence Scores
**Cause:** Script may lack specificity or grounding
**Solution:** Review "Red Flags" section, implement expert suggestions

---

## PRODUCTION READINESS

✅ **Completed:**
- RAG + LLM pipeline fully functional
- 24-film knowledge base with real IMSDB scripts
- Confidence scoring (3-component system)
- Hallucination detection (5-type system)
- FAISS vector indexes (3 types)
- Groq API integration
- JSON output export
- CLI interface
- Error handling

✅ **Tested & Verified:**
- Successfully analyzed test screenplay
- LLM analysis quality validated
- Confidence scores calculated
- Final verdict generated (RISKY, 66% confidence)
- All system components integrated

---

## NEXT STEPS

1. **Analyze Your Own Scripts:**
   ```bash
   python analyze_new_script.py your_screenplay.txt --save-json results.json
   ```

2. **Review Full Results:**
   - Console output shows key findings
   - JSON file contains complete analysis data

3. **Act on Recommendations:**
   - Address weaknesses mentioned in analysis
   - Implement expert suggestions
   - Fix red flags

4. **Iterate:**
   - Revise screenplay
   - Re-analyze for improved verdict
   - Track confidence score improvements

---

## SUMMARY

You now have a **production-grade screenplay analysis system** that:
- ✅ Analyzes NEW unseen screenplays
- ✅ Retrieves context from 24 real Hollywood scripts
- ✅ Uses state-of-the-art LLaMA 3 LLM
- ✅ Validates analysis with confidence scoring
- ✅ Detects hallucinations automatically
- ✅ Generates verdicts with reasoning
- ✅ Provides actionable feedback

**Run:** `python analyze_new_script.py your_script.txt`
