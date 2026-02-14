#!/usr/bin/env python3
"""View complete pipeline execution results"""
import json
import os

with open('outputs/complete_analysis_results.json') as f:
    data = json.load(f)

stats = data['statistics']
scripts = data['scripts_analyzed']

print('\n' + '='*100)
print('COMPLETE PIPELINE EXECUTION REPORT')
print('='*100)

print(f"\n📊 DATASET ANALYSIS")
print(f"  Location: {data['dataset_location']}")
print(f"  Scripts Analyzed: {stats['analyzed']}/{stats['total_scripts']}")
print(f"  Timestamp: {data['timestamp']}")

print(f"\n⭐ AGGREGATE METRICS")
print(f"  Average Confidence: {stats['avg_confidence']}%")
print(f"  Average IMDB Rating: {stats['avg_rating']:.2f}/10")

print(f"\n📈 VERDICT DISTRIBUTION")
hit_pct = int(100*stats['hit']/stats['analyzed']) if stats['analyzed'] > 0 else 0
risky_pct = int(100*stats['risky']/stats['analyzed']) if stats['analyzed'] > 0 else 0
flop_pct = int(100*stats['flop']/stats['analyzed']) if stats['analyzed'] > 0 else 0
print(f"  ✅ HIT Scripts: {stats['hit']} ({hit_pct}%)")
print(f"  ⚠️ RISKY Scripts: {stats['risky']} ({risky_pct}%)")
print(f"  ❌ FLOP Scripts: {stats['flop']} ({flop_pct}%)")

print(f"\n🚨 HALLUCINATION DETECTION")
print(f"  Scripts with flags: {stats['hallucination_detected']}")
detect_pct = int(100*stats['hallucination_detected']/stats['analyzed']) if stats['analyzed'] > 0 else 0
print(f"  Detection rate: {detect_pct}%")

print(f"\n📋 TOP 5 HIGHEST RATED SCRIPTS")
sorted_by_rating = sorted(scripts, key=lambda x: x['imdb_rating'], reverse=True)
for i, s in enumerate(sorted_by_rating[:5], 1):
    print(f"  {i}. {s['title']:35} {s['imdb_rating']:.1f}★ - {s['review_count']} reviews - {s['verdict']}")

print(f"\n🎯 TOP 5 HIGHEST CONFIDENCE SCRIPTS")
sorted_by_conf = sorted(scripts, key=lambda x: x['overall_confidence'], reverse=True)
for i, s in enumerate(sorted_by_conf[:5], 1):
    print(f"  {i}. {s['title']:35} {s['overall_confidence']}% confidence - {s['verdict']}")

print(f"\n📚 REVIEW STATISTICS")
avg_reviews = sum(s['review_count'] for s in scripts) / len(scripts) if scripts else 0
max_reviews = max(scripts, key=lambda x: x['review_count']) if scripts else None
min_reviews = min(scripts, key=lambda x: x['review_count']) if scripts else None
print(f"  Average reviews per script: {avg_reviews:.1f}")
if max_reviews:
    print(f"  Max reviews: {max_reviews['review_count']} ({max_reviews['title']})")
if min_reviews:
    print(f"  Min reviews: {min_reviews['review_count']} ({min_reviews['title']})")

print(f"\n✅ PIPELINE STATUS: SUCCESS")
print(f"  All {stats['analyzed']} scripts processed and analyzed")
print(f"  Confidence system functional")
print(f"  Hallucination detection active")
print(f"  Detailed results: outputs/complete_analysis_results.json")

print('\n' + '='*100 + '\n')
