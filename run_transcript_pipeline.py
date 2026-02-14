import json
from pipeline.transcript_collector import TranscriptCollector
from pipeline.transcript_chunker import TranscriptChunker

def run_transcript_pipeline():
    print("\n🎬 STEP 1: Downloading Expert Transcripts...\n")

    collector = TranscriptCollector()

    with open("data_collection/expert_videos.json", encoding="utf-8") as f:
        videos = json.load(f)

    for v in videos:
        collector.save_transcript(
            title=v["title"],
            video_id=v["video_id"],
            category=v["category"]
        )

    print("\n📌 STEP 2: Chunking Transcripts for RAG...\n")

    chunker = TranscriptChunker()
    chunker.process_all()

    print("\n✅ Transcript Knowledge Base Ready!")

if __name__ == "__main__":
    run_transcript_pipeline()
