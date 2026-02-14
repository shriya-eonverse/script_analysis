#!/usr/bin/env python3
"""
Setup RAG System with Real 24-Script Dataset

This script:
1. Loads the 24 real scripts from data/scripts_1000_dataset
2. Extracts scenes, metadata, and analytics
3. Builds FAISS indexes for RAG retrieval
4. Makes the system ready for analyzing NEW scripts
"""
import json
import sys
from pathlib import Path

# Add rag directory to path
RAG_DIR = Path(__file__).parent / "rag"
sys.path.insert(0, str(RAG_DIR))

from indexes.builder import IndexBuilder
from loaders.data_loader import AnalyticsLoader
from utils.embedding_pipeline import get_embedding_pipeline
from utils.faiss_store import FAISSVectorStore
from chunking.chunker import AnalyticsChunker
from config.settings import FAISS_INDEXES, FAISS_METADATA, CHUNK_SIZE_ANALYTICS, CHUNK_OVERLAP_ANALYTICS


def extract_metadata_from_dataset():
    """Extract metadata from our 24-script dataset"""
    dataset_dir = Path(__file__).parent / "data" / "scripts_1000_dataset"
    metadata_dir = dataset_dir / "metadata"
    
    if not metadata_dir.exists():
        print(f"❌ Metadata directory not found: {metadata_dir}")
        return []
    
    all_movies = []
    for json_file in sorted(metadata_dir.glob("*.json")):
        try:
            with open(json_file) as f:
                data = json.load(f)
                all_movies.append(data)
        except Exception as e:
            print(f"⚠️ Error loading {json_file}: {e}")
    
    print(f"✅ Loaded metadata for {len(all_movies)} movies")
    return all_movies


def build_analytics_index_from_dataset(movies: list):
    """Build analytics index from our movie dataset"""
    print("\n📚 Building Analytics Index from Dataset...")
    
    # Create analytics chunks from movie metadata
    analytics_chunks = []
    
    for i, movie in enumerate(movies, 1):
        title = movie.get("title", "Unknown")
        rating = movie.get("imdb_rating", 0)
        reviews = movie.get("reviews", [])
        review_count = len(reviews)
        votes = movie.get("imdb_votes", 0)
        
        # Create a comprehensive analytics chunk
        chunk = {
            "movie_id": i,
            "title": title,
            "imdb_rating": rating,
            "imdb_votes": votes,
            "review_count": review_count,
            "reviews_summary": " ".join(reviews[:3]) if reviews else "No reviews",  # First 3 reviews
            "verdict": "HIT" if rating >= 8.0 else ("RISKY" if rating >= 7.0 else "FLOP"),
            "metadata": {
                "source": "IMSDB Real Dataset",
                "script_available": True
            }
        }
        analytics_chunks.append(chunk)
    
    # Initialize embedding pipeline and vector store
    embedder = get_embedding_pipeline()
    store = FAISSVectorStore(FAISS_INDEXES["analytics"], FAISS_METADATA["analytics"])
    
    # Embed and add to index
    for i, chunk in enumerate(analytics_chunks, 1):
        # Create text representation for embedding
        text = f"{chunk['title']}. Rating: {chunk['imdb_rating']}/10. {chunk['reviews_summary']}"
        
        # Get embedding
        embedding = embedder.embed_text(text)
        
        # Add to vector store with metadata
        store.add_vector(
            embedding,
            {
                "movie_title": chunk["title"],
                "rating": chunk["imdb_rating"],
                "verdict": chunk["verdict"],
                "text": text,
                "review_count": chunk["review_count"]
            }
        )
        
        if i % 5 == 0:
            print(f"  ✓ Processed {i}/{len(analytics_chunks)} movies")
    
    print(f"  ✅ Added {len(analytics_chunks)} movies to analytics index")
    return len(analytics_chunks)


def main():
    print("\n" + "="*70)
    print("SETTING UP RAG SYSTEM WITH 24-SCRIPT DATASET")
    print("="*70)
    
    # Step 1: Extract metadata
    print("\n📖 Step 1: Extracting metadata from 24-script dataset...")
    movies = extract_metadata_from_dataset()
    
    if not movies:
        print("❌ No movies found in dataset. Exiting.")
        sys.exit(1)
    
    # Step 2: Build analytics index from our dataset
    print("\n🔨 Step 2: Building analytics index...")
    count = build_analytics_index_from_dataset(movies)
    
    # Step 3: Summary
    print("\n" + "="*70)
    print("✅ RAG SYSTEM READY FOR ANALYSIS")
    print("="*70)
    print(f"\n✓ {len(movies)} movies indexed")
    print(f"✓ Analytics index built with {count} entries")
    print(f"✓ FAISS vectors ready for similarity search")
    print(f"\nNext: Use analyze_new_script.py to analyze new screenplays!")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
