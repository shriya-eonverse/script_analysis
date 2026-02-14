import json
import subprocess
import argparse
from youtube_transcript_api import YouTubeTranscriptApi


# ✅ Topics to search (high-quality Paruchuri screenplay categories)
SEARCH_TOPICS = [
    ("Interval Bang", "interval bang Paruchuri Brothers screenplay lesson"),
    ("Story Structure", "Paruchuri Brothers story structure screenplay"),
    ("Character Intro", "Paruchuri Brothers character introduction writing"),
    ("Conflict", "Paruchuri Brothers conflict in screenplay"),
    ("Emotion", "Paruchuri Brothers emotional scenes screenplay"),
    ("Dialogues", "Paruchuri Brothers dialogue writing tips"),
    ("Commercial Cinema", "Paruchuri Brothers commercial movie screenplay rules")
]


def search_youtube(query, limit=5):
    """
    Search YouTube videos using yt-dlp (no API key).
    Returns list of video IDs.
    """
    cmd = [
        "python",
        "-m",
        "yt_dlp",
        f"ytsearch{limit}:{query}",
        "--get-id"
    ]


    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip().split("\n")


def transcript_available(video_id):
    """
    Check if transcript exists in Telugu or English.
    """
    api = YouTubeTranscriptApi()
    try:
        api.fetch(video_id, languages=["te", "en"])
        return True
    except:
        return False


def build_expert_video_list(target_count=15):
    """
    Build expert_videos.json automatically.
    """
    collected = []
    seen = set()

    print("\n🎬 Building Expert Video List Automatically...\n")

    for category, topic_query in SEARCH_TOPICS:

        print(f"\n🔍 Searching Topic: {category}")
        video_ids = search_youtube(topic_query, limit=30)

        for vid in video_ids:

            if vid in seen:
                continue
            seen.add(vid)

            if transcript_available(vid):
                print(f"✅ Transcript Found: {vid}")

                collected.append({
                    "title": f"Paruchuri Lesson - {category}",
                    "video_id": vid,
                    "category": category.lower()
                })

            else:
                print(f"❌ No Transcript: {vid}")

            if len(collected) >= target_count:
                return collected

    return collected


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=15,
                        help="Number of expert transcript videos to collect")

    args = parser.parse_args()

    videos = build_expert_video_list(args.count)

    output_path = "data_collection/expert_videos.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(videos, f, indent=4, ensure_ascii=False)

    print("\n✅ Saved Expert Video List!")
    print("📌 File:", output_path)
    print("🎥 Total Videos Collected:", len(videos))
