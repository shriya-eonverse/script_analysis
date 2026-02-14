# dashboard.py
import streamlit as st
import pandas as pd
import json
from pathlib import Path

st.title("Automated Screenplay Pipeline Dashboard")

# Load metadata
metadata_path = "data/automated_scripts/metadata.json"
if Path(metadata_path).exists():
    with open(metadata_path, 'r') as f:
        data = json.load(f)
    
    df = pd.DataFrame(data['scripts'])
    
    st.metric("Total Scripts", len(df))
    st.metric("Processed", df['processed'].sum())
    st.metric("AI Analyzed", df.get('ai_analyzed', pd.Series([False])).sum())
    
    # Show latest scripts
    st.subheader("Recently Processed Scripts")
    st.dataframe(df[['title', 'processed', 'ai_analyzed', 'scene_count']].tail(10))