from pipeline.loader import load_script
from pipeline.cleaner import clean_script
from pipeline.scene_splitter import split_scenes, validate_scenes_detailed

print("STARTING PIPELINE...")

raw_text = load_script("data/cleaned_scripts/sample_script.txt")
print("RAW SCRIPT LOADED ✔")

cleaned_text = clean_script(raw_text)

with open("data/cleaned_scripts/sample_script_cleaned.txt", "w", encoding="utf-8") as f:
    f.write(cleaned_text)

print("CLEANED SCRIPT SAVED ✔")

scenes = split_scenes(cleaned_text)
validate_scenes_detailed(scenes)
