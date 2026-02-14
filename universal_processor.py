# universal_processor.py
#!/usr/bin/env python3
"""
UNIVERSAL SCREENPLAY PROCESSOR - WINDOWS FIXED VERSION
Handles all script formats with multiple fallback mechanisms
"""
import os
import re
import json
import logging
from datetime import datetime
from pathlib import Path

# Configure logging for Windows (no Unicode symbols)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('universal_processor.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class UniversalScriptProcessor:
    def __init__(self, input_dir="data/downloaded_scripts", output_dir="outputs/universal"):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        
        # Create directory structure
        self.dirs = {
            'json': self.output_dir / 'json',
            'reports': self.output_dir / 'reports',
            'cleaned': self.output_dir / 'cleaned',
            'debug': self.output_dir / 'debug',
            'failed': self.output_dir / 'failed'
        }
        
        for dir_path in self.dirs.values():
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def get_script_files(self):
        """Get all script files from input directory"""
        return list(self.input_dir.glob("*.txt"))
    
    def universal_clean(self, text):
        """
        Universal cleaning with multiple strategies
        """
        logger.debug("Starting universal cleaning")
        
        # Strategy 1: Remove HTML/XML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Strategy 2: Remove JavaScript/CSS
        text = re.sub(r'<script.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<style.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Strategy 3: Remove page numbers and headers
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        
        # Strategy 4: Remove common non-script content
        non_script_patterns = [
            r'^.*script\s+by.*$',
            r'^.*written\s+by.*$',
            r'^.*copyright.*$',
            r'^.*all\s+rights\s+reserved.*$',
            r'^.*draft.*$',
            r'^.*revision.*$',
            r'^.*confidential.*$',
            r'back\s+to\s+scripts?',
            r'movie\s+scripts?',
            r'home\s*$',
            r'contact\s+us',
            r'terms\s+of\s+use',
            r'privacy\s+policy',
        ]
        
        for pattern in non_script_patterns:
            text = re.sub(pattern, '', text, flags=re.MULTILINE | re.IGNORECASE)
        
        # Strategy 5: Normalize scene heading formats
        text = self.normalize_scene_headings(text)
        
        # Strategy 6: Fix common formatting issues
        text = re.sub(r'\r\n', '\n', text)  # Normalize line endings
        text = re.sub(r'\n\s*\n+', '\n\n', text)  # Remove excessive blank lines
        text = re.sub(r'[ \t]+', ' ', text)  # Normalize spaces
        
        return text.strip()
    
    def normalize_scene_headings(self, text):
        """Normalize all scene heading formats to standard INT./EXT."""
        
        # Map of variations to standard format
        heading_variations = {
            # INT variations
            r'^(INT\s+|INTERIOR\s+|INT\.?\s*)': 'INT.',
            r'^(I\.\s+|INT\.?\.\s*)': 'INT.',
            
            # EXT variations  
            r'^(EXT\s+|EXTERIOR\s+|EXT\.?\s*)': 'EXT.',
            r'^(E\.\s+|EXT\.?\.\s*)': 'EXT.',
            
            # INT/EXT combined
            r'^(INT/EXT\s+|INT\./EXT\.\s*)': 'INT./EXT.',
            r'^(INT\s+&?\s+EXT\s*)': 'INT./EXT.',
            
            # Scene numbers
            r'^(SCENE\s+\d+\s*[:-]?\s*)': 'INT.',
            r'^(SCENE\s*[:-]?\s*)': 'INT.',
        }
        
        lines = text.split('\n')
        normalized_lines = []
        
        for line in lines:
            original_line = line
            line_upper = line.upper().strip()
            
            # Check if this looks like a scene heading
            is_scene_heading = False
            
            # Pattern 1: Contains DAY/NIGHT/MORNING/EVENING/AFTERNOON at the end
            time_pattern = r'(DAY|NIGHT|MORNING|EVENING|AFTERNOON|DAWN|DUSK|LATER|CONTINUOUS)\s*$'
            if re.search(time_pattern, line_upper):
                is_scene_heading = True
            
            # Pattern 2: Contains common location markers
            location_markers = ['HOUSE', 'ROOM', 'OFFICE', 'STREET', 'PARK', 'CAR', 'BUILDING', 'RESTAURANT']
            if any(marker in line_upper for marker in location_markers):
                is_scene_heading = True
            
            # Pattern 3: Has - separator (common in scene headings)
            if ' - ' in line and len(line.split(' - ')) == 2:
                is_scene_heading = True
            
            # If it's a scene heading, normalize it
            if is_scene_heading:
                # Apply normalization patterns
                for pattern, replacement in heading_variations.items():
                    if re.match(pattern, line_upper, re.IGNORECASE):
                        line = re.sub(pattern, replacement, line, flags=re.IGNORECASE)
                        break
                
                # Ensure it starts with INT. or EXT.
                if not re.match(r'^(INT\.|EXT\.|INT\./EXT\.)', line.upper()):
                    # Try to infer from content
                    if any(word in line_upper for word in ['INSIDE', 'INTERIOR', 'ROOM', 'HOUSE', 'OFFICE']):
                        line = 'INT. ' + line
                    elif any(word in line_upper for word in ['OUTSIDE', 'EXTERIOR', 'STREET', 'PARK', 'BEACH']):
                        line = 'EXT. ' + line
                    else:
                        line = 'INT. ' + line  # Default to interior
            
            normalized_lines.append(line)
        
        return '\n'.join(normalized_lines)
    
    def detect_scenes_intelligent(self, text):
        """
        Intelligent scene detection with multiple strategies
        Returns: list of scene dictionaries
        """
        logger.debug("Starting intelligent scene detection")
        
        scenes = []
        
        # STRATEGY 1: Standard INT./EXT. detection
        standard_matches = list(re.finditer(
            r'^(INT\.|EXT\.|INT\./EXT\.)[^\n]*',
            text,
            re.MULTILINE | re.IGNORECASE
        ))
        
        if standard_matches and len(standard_matches) >= 3:  # At least 3 scenes
            logger.debug(f"Strategy 1 found {len(standard_matches)} scenes")
            scenes = self.extract_scenes_from_matches(text, standard_matches)
            return scenes
        
        # STRATEGY 2: Look for scene headings with time indicators
        time_pattern = r'^.*?(?:INT|EXT|SCENE)?.*? - (?:DAY|NIGHT|MORNING|EVENING|AFTERNOON|DAWN|DUSK|LATER|CONTINUOUS)[^\n]*'
        time_matches = list(re.finditer(time_pattern, text, re.MULTILINE | re.IGNORECASE))
        
        if time_matches and len(time_matches) >= 3:
            logger.debug(f"Strategy 2 found {len(time_matches)} scenes")
            scenes = self.extract_scenes_from_matches(text, time_matches, infer_type=True)
            return scenes
        
        # STRATEGY 3: Look for all caps lines (common in screenplays)
        allcaps_matches = list(re.finditer(
            r'^\s*[A-Z][A-Z\s\.\-]+\s*(?:-|–|—)\s*(?:DAY|NIGHT|MORNING|EVENING)[^\n]*',
            text,
            re.MULTILINE
        ))
        
        if allcaps_matches and len(allcaps_matches) >= 3:
            logger.debug(f"Strategy 3 found {len(allcaps_matches)} scenes")
            scenes = self.extract_scenes_from_matches(text, allcaps_matches, infer_type=True)
            return scenes
        
        # STRATEGY 4: Look for pattern: [SOMETHING] DAY/NIGHT
        bracket_matches = list(re.finditer(
            r'^\[.*?\](?:\s+(?:DAY|NIGHT|MORNING|EVENING))?[^\n]*',
            text,
            re.MULTILINE
        ))
        
        if bracket_matches and len(bracket_matches) >= 3:
            logger.debug(f"Strategy 4 found {len(bracket_matches)} scenes")
            scenes = self.extract_scenes_from_matches(text, bracket_matches)
            return scenes
        
        # STRATEGY 5: Paragraph-based detection (fallback)
        # Split by double newlines and look for screenplay-like paragraphs
        logger.debug("Using Strategy 5: Paragraph-based detection")
        paragraphs = re.split(r'\n\s*\n+', text)
        scenes = self.detect_scenes_from_paragraphs(paragraphs)
        
        return scenes
    
    def extract_scenes_from_matches(self, text, matches, infer_type=False):
        """Extract scenes from regex matches"""
        scenes = []
        
        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            
            scene_text = text[start:end].strip()
            lines = scene_text.split('\n')
            
            if not lines:
                continue
                
            heading = lines[0].strip()
            content = '\n'.join(lines[1:]).strip()
            
            # Determine location type
            location_type = self.infer_location_type(heading) if infer_type else self.get_location_type(heading)
            
            scene = self.create_scene_dict(
                scene_id=len(scenes) + 1,
                heading=heading,
                location_type=location_type,
                content=content
            )
            
            scenes.append(scene)
        
        return scenes
    
    def detect_scenes_from_paragraphs(self, paragraphs):
        """Detect scenes from paragraphs (fallback method)"""
        scenes = []
        current_scene = None
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            lines = para.split('\n')
            first_line = lines[0].strip()
            
            # Check if this paragraph starts a new scene
            is_new_scene = self.is_likely_scene_heading(first_line)
            
            if is_new_scene or current_scene is None:
                # Start new scene
                if current_scene is not None:
                    scenes.append(current_scene)
                
                location_type = self.infer_location_type(first_line)
                current_scene = self.create_scene_dict(
                    scene_id=len(scenes) + 1,
                    heading=first_line,
                    location_type=location_type,
                    content='\n'.join(lines[1:]) if len(lines) > 1 else ''
                )
            else:
                # Continue current scene
                if current_scene['content']:
                    current_scene['content'] += '\n\n' + para
                else:
                    current_scene['content'] = para
                
                # Update word/line counts
                current_scene['word_count'] = len(current_scene['content'].split())
                current_scene['line_count'] = len(current_scene['content'].split('\n'))
        
        # Add the last scene
        if current_scene is not None:
            scenes.append(current_scene)
        
        return scenes
    
    def is_likely_scene_heading(self, line):
        """Determine if a line is likely a scene heading"""
        line_upper = line.upper()
        
        # Check for scene heading indicators
        indicators = [
            # Starts with INT/EXT variations
            r'^(INT\.|EXT\.|INT\./EXT\.|INT|EXT|INTERIOR|EXTERIOR)\b',
            # Contains time of day
            r'(DAY|NIGHT|MORNING|EVENING|AFTERNOON|DAWN|DUSK)\s*$',
            # Has scene formatting
            r'^.* - (?:DAY|NIGHT|MORNING|EVENING)',
            r'^SCENE\s+\d+',
            # All caps with specific patterns
            r'^[A-Z][A-Z\s\.\-\']+ (?:DAY|NIGHT)',
        ]
        
        for pattern in indicators:
            if re.search(pattern, line_upper):
                return True
        
        # Check if it's short and all caps (common for scene headings)
        if len(line) < 100 and line_upper == line and len(line.split()) <= 10:
            return True
        
        return False
    
    def get_location_type(self, heading):
        """Get location type from heading"""
        heading_upper = heading.upper()
        
        if heading_upper.startswith('INT'):
            return 'INT'
        elif heading_upper.startswith('EXT'):
            return 'EXT'
        elif 'INT./EXT.' in heading_upper or 'INT/EXT' in heading_upper:
            return 'BOTH'
        else:
            return 'UNKNOWN'
    
    def infer_location_type(self, heading):
        """Infer location type from heading content"""
        heading_upper = heading.upper()
        
        interior_keywords = [
            'INSIDE', 'INTERIOR', 'ROOM', 'HOUSE', 'APARTMENT', 'OFFICE',
            'BUILDING', 'HALL', 'CORRIDOR', 'KITCHEN', 'BEDROOM', 'BATHROOM',
            'CAR', 'VEHICLE', 'TRAIN', 'PLANE', 'BUS', 'ELEVATOR', 'BASEMENT',
            'ATTIC', 'GARAGE', 'CLASSROOM', 'HOSPITAL', 'PRISON', 'CELL'
        ]
        
        exterior_keywords = [
            'OUTSIDE', 'EXTERIOR', 'STREET', 'ROAD', 'PARK', 'BEACH', 'FOREST',
            'MOUNTAIN', 'FIELD', 'YARD', 'GARDEN', 'PARKING LOT', 'BRIDGE',
            'RIVER', 'LAKE', 'OCEAN', 'DESERT', 'JUNGLE', 'CITY', 'TOWN',
            'VILLAGE', 'COUNTRYSIDE'
        ]
        
        for keyword in interior_keywords:
            if keyword in heading_upper:
                return 'INT'
        
        for keyword in exterior_keywords:
            if keyword in heading_upper:
                return 'EXT'
        
        # Default to INT if we can't determine
        return 'INT'
    
    def create_scene_dict(self, scene_id, heading, location_type, content):
        """Create standardized scene dictionary"""
        lines = content.split('\n')
        word_count = len(content.split())
        line_count = len(lines)
        
        return {
            "scene_id": scene_id,
            "heading": heading,
            "location_type": location_type,
            "content": content,
            "word_count": word_count,
            "line_count": line_count,
            "approx_duration": self.estimate_scene_duration(word_count)  # In minutes
        }
    
    def estimate_scene_duration(self, word_count):
        """Estimate scene duration in minutes (rough estimate)"""
        # Approximately 1 minute per 150 words for screenplay dialogue/action
        return round(word_count / 150, 1)
    
    def analyze_script_structure(self, scenes):
        """Analyze script structure and quality"""
        if not scenes:
            return {
                "status": "EMPTY",
                "confidence": 0.0
            }
        
        total_scenes = len(scenes)
        int_scenes = sum(1 for s in scenes if s['location_type'] == 'INT')
        ext_scenes = sum(1 for s in scenes if s['location_type'] == 'EXT')
        unknown_scenes = sum(1 for s in scenes if s['location_type'] == 'UNKNOWN')
        
        # Calculate confidence score
        confidence_factors = []
        
        # Factor 1: Number of scenes (more scenes = higher confidence)
        if total_scenes >= 10:
            confidence_factors.append(1.0)
        elif total_scenes >= 5:
            confidence_factors.append(0.7)
        elif total_scenes >= 3:
            confidence_factors.append(0.4)
        else:
            confidence_factors.append(0.1)
        
        # Factor 2: Ratio of known location types
        known_ratio = (int_scenes + ext_scenes) / total_scenes if total_scenes > 0 else 0
        confidence_factors.append(known_ratio)
        
        # Factor 3: Average scene length consistency
        scene_lengths = [s['line_count'] for s in scenes]
        avg_length = sum(scene_lengths) / total_scenes if total_scenes > 0 else 0
        
        # Scenes between 5-50 lines are typical
        if 5 <= avg_length <= 50:
            confidence_factors.append(0.9)
        elif 2 <= avg_length <= 100:
            confidence_factors.append(0.6)
        else:
            confidence_factors.append(0.3)
        
        # Calculate overall confidence
        confidence = sum(confidence_factors) / len(confidence_factors)
        
        return {
            "status": "VALID" if confidence >= 0.5 else "QUESTIONABLE",
            "confidence": round(confidence, 2),
            "total_scenes": total_scenes,
            "int_scenes": int_scenes,
            "ext_scenes": ext_scenes,
            "unknown_scenes": unknown_scenes,
            "avg_scene_lines": round(avg_length, 1),
            "total_words": sum(s['word_count'] for s in scenes),
            "total_lines": sum(scene_lengths),
            "estimated_duration": round(sum(s['approx_duration'] for s in scenes), 1)
        }
    
    def process_script(self, script_path):
        """Process a single script with all fallbacks"""
        script_name = script_path.stem
        logger.info(f"Processing: {script_name}")
        
        try:
            # Read script
            with open(script_path, 'r', encoding='utf-8', errors='ignore') as f:
                raw_text = f.read()
            
            if len(raw_text) < 1000:
                logger.warning(f"  Script too short ({len(raw_text)} chars)")
                return None
            
            # Save raw text for debugging
            debug_path = self.dirs['debug'] / f"{script_name}_raw.txt"
            with open(debug_path, 'w', encoding='utf-8') as f:
                f.write(raw_text)
            
            # Apply universal cleaning
            cleaned_text = self.universal_clean(raw_text)
            
            # Save cleaned version
            cleaned_path = self.dirs['cleaned'] / f"{script_name}_cleaned.txt"
            with open(cleaned_path, 'w', encoding='utf-8') as f:
                f.write(cleaned_text)
            
            # Detect scenes with intelligent algorithm
            scenes = self.detect_scenes_intelligent(cleaned_text)
            
            # Analyze structure
            structure = self.analyze_script_structure(scenes)
            
            # Create metadata
            metadata = {
                "title": script_name,
                "source_file": script_path.name,
                "processed_date": datetime.now().isoformat(),
                "original_size": len(raw_text),
                "cleaned_size": len(cleaned_text),
                "processing_confidence": structure['confidence'],
                "processing_status": structure['status'],
                "structure_analysis": structure
            }
            
            # Create full script data
            script_data = {
                "metadata": metadata,
                "scenes": scenes
            }
            
            # Save JSON
            json_path = self.dirs['json'] / f"{script_name}.json"
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(script_data, f, indent=2, ensure_ascii=False)
            
            # Generate report
            self.generate_report(script_data, script_name)
            
            # FIXED: Use ASCII instead of Unicode symbol
            logger.info(f"  [SUCCESS] {len(scenes)} scenes (confidence: {structure['confidence']})")
            return script_data
            
        except Exception as e:
            logger.error(f"  [FAILED] {e}")
            # Save failed script for debugging
            failed_path = self.dirs['failed'] / f"{script_name}_failed.txt"
            with open(script_path, 'r', encoding='utf-8', errors='ignore') as src:
                with open(failed_path, 'w', encoding='utf-8') as dst:
                    dst.write(src.read()[:5000])  # Save first 5000 chars
            return None
    
    def generate_report(self, script_data, script_name):
        """Generate comprehensive report"""
        report_path = self.dirs['reports'] / f"{script_name}_report.txt"
        
        metadata = script_data['metadata']
        scenes = script_data['scenes']
        structure = metadata['structure_analysis']
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("UNIVERSAL SCREENPLAY PROCESSOR - ANALYSIS REPORT\n")
            f.write("="*70 + "\n\n")
            
            f.write(f"SCRIPT: {metadata['title']}\n")
            f.write(f"PROCESSED: {metadata['processed_date']}\n")
            f.write(f"STATUS: {metadata['processing_status']} ")
            f.write(f"(Confidence: {metadata['processing_confidence']:.2f})\n")
            f.write("-"*70 + "\n\n")
            
            f.write("STRUCTURAL ANALYSIS:\n")
            f.write(f"  * Total Scenes: {structure['total_scenes']}\n")
            f.write(f"  * Interior (INT): {structure['int_scenes']}\n")
            f.write(f"  * Exterior (EXT): {structure['ext_scenes']}\n")
            f.write(f"  * Unknown: {structure['unknown_scenes']}\n")
            f.write(f"  * Total Words: {structure['total_words']:,}\n")
            f.write(f"  * Total Lines: {structure['total_lines']:,}\n")
            f.write(f"  * Avg Scene Length: {structure['avg_scene_lines']:.1f} lines\n")
            f.write(f"  * Estimated Duration: {structure['estimated_duration']} min\n\n")
            
            f.write("SCENE BREAKDOWN:\n")
            f.write("-"*70 + "\n")
            
            for i, scene in enumerate(scenes[:10], 1):  # First 10 scenes
                f.write(f"\nScene {scene['scene_id']}: {scene['heading']}\n")
                f.write(f"  Type: {scene['location_type']} | ")
                f.write(f"Lines: {scene['line_count']:3d} | ")
                f.write(f"Words: {scene['word_count']:4d} | ")
                f.write(f"Est: {scene['approx_duration']} min\n")
                
                # Show first few lines of content
                lines = scene['content'].split('\n')[:3]
                for line in lines:
                    if line.strip():
                        f.write(f"  > {line[:80]}{'...' if len(line) > 80 else ''}\n")
            
            if len(scenes) > 10:
                f.write(f"\n... and {len(scenes) - 10} more scenes\n")
            
            f.write("\n" + "="*70 + "\n")
            f.write("PROCESSING NOTES:\n")
            f.write("-"*70 + "\n")
            
            if structure['confidence'] >= 0.8:
                f.write("* High confidence processing\n")
                f.write("* Standard screenplay format detected\n")
            elif structure['confidence'] >= 0.5:
                f.write("* Moderate confidence processing\n")
                f.write("* Some format deviations detected\n")
            else:
                f.write("* Low confidence processing\n")
                f.write("* Manual review recommended\n")
                f.write("* Possible format issues detected\n")
    
    def run_batch(self):
        """Process all scripts in batch"""
        logger.info("="*70)
        logger.info("UNIVERSAL SCREENPLAY PROCESSOR - BATCH MODE")
        logger.info("="*70)
        
        script_files = self.get_script_files()
        logger.info(f"Found {len(script_files)} script files")
        
        results = {
            'successful': [],
            'failed': [],
            'stats': {
                'total': len(script_files),
                'processed': 0,
                'high_confidence': 0,
                'moderate_confidence': 0,
                'low_confidence': 0
            }
        }
        
        for script_file in script_files:
            result = self.process_script(script_file)
            
            if result:
                results['successful'].append({
                    'file': script_file.name,
                    'scenes': len(result['scenes']),
                    'confidence': result['metadata']['processing_confidence']
                })
                
                confidence = result['metadata']['processing_confidence']
                if confidence >= 0.8:
                    results['stats']['high_confidence'] += 1
                elif confidence >= 0.5:
                    results['stats']['moderate_confidence'] += 1
                else:
                    results['stats']['low_confidence'] += 1
                
                results['stats']['processed'] += 1
            else:
                results['failed'].append(script_file.name)
        
        # Generate batch summary
        self.generate_batch_summary(results)
        
        return results
    
    def generate_batch_summary(self, results):
        """Generate batch processing summary"""
        summary_path = self.output_dir / "batch_summary.txt"
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("BATCH PROCESSING SUMMARY\n")
            f.write("="*70 + "\n\n")
            
            stats = results['stats']
            f.write(f"TOTAL SCRIPTS: {stats['total']}\n")
            f.write(f"SUCCESSFULLY PROCESSED: {stats['processed']}\n")
            f.write(f"FAILED: {len(results['failed'])}\n\n")
            
            f.write("CONFIDENCE DISTRIBUTION:\n")
            f.write(f"  * High (>=0.8): {stats['high_confidence']}\n")
            f.write(f"  * Moderate (0.5-0.8): {stats['moderate_confidence']}\n")
            f.write(f"  * Low (<0.5): {stats['low_confidence']}\n\n")
            
            if results['successful']:
                f.write("SUCCESSFUL PROCESSING:\n")
                f.write("-"*70 + "\n")
                for item in results['successful']:
                    f.write(f"  {item['file']}: {item['scenes']} scenes ")
                    f.write(f"(confidence: {item['confidence']:.2f})\n")
            
            if results['failed']:
                f.write("\nFAILED SCRIPTS:\n")
                f.write("-"*70 + "\n")
                for failed in results['failed']:
                    f.write(f"  {failed}\n")
            
            f.write("\n" + "="*70 + "\n")
            f.write("OUTPUT LOCATIONS:\n")
            f.write("-"*70 + "\n")
            f.write(f"  * JSON files: {self.dirs['json']}\n")
            f.write(f"  * Reports: {self.dirs['reports']}\n")
            f.write(f"  * Cleaned scripts: {self.dirs['cleaned']}\n")
            f.write(f"  * Debug files: {self.dirs['debug']}\n")
            f.write(f"  * Failed scripts: {self.dirs['failed']}\n")
        
        logger.info(f"\nBatch summary saved to: {summary_path}")
        
        # Print summary to console (ASCII only)
        print("\n" + "="*70)
        print("BATCH PROCESSING COMPLETE")
        print("="*70)
        print(f"Total scripts: {stats['total']}")
        print(f"Successfully processed: {stats['processed']}")
        print(f"Failed: {len(results['failed'])}")
        print(f"\nOutput directory: {self.output_dir}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Universal Screenplay Processor")
    parser.add_argument("--input", default="data/downloaded_scripts", help="Input directory")
    parser.add_argument("--output", default="outputs/universal", help="Output directory")
    parser.add_argument("--single", help="Process single file")
    parser.add_argument("--test", action="store_true", help="Test mode with sample script")
    
    args = parser.parse_args()
    
    processor = UniversalScriptProcessor(args.input, args.output)
    
    if args.test:
        # Create a test script with various formats
        test_script = """INT. HOUSE - DAY

This is a standard scene.

EXTERIOR STREET - NIGHT

Another scene in a different format.

SCENE 3 - MORNING

Yet another format.

[PRISON CELL] DAY

Bracket format.

LIVING ROOM - AFTERNOON

No INT/EXT specified.

EXT. PARK - CONTINUOUS

Standard format again."""
        
        test_path = Path("test_script.txt")
        with open(test_path, 'w') as f:
            f.write(test_script)
        
        result = processor.process_script(test_path)
        test_path.unlink()  # Clean up
        
        if result:
            print("\n[SUCCESS] Test successful!")
            print(f"Detected {len(result['scenes'])} scenes")
            for scene in result['scenes']:
                print(f"  Scene {scene['scene_id']}: {scene['heading']} ({scene['location_type']})")
    
    elif args.single:
        processor.process_script(Path(args.single))
    
    else:
        processor.run_batch()

if __name__ == "__main__":
    main()