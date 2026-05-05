import pandas as pd
import os
import glob
import numpy as np

def analyze_article_advanced(csv_path):
    try:
        df = pd.read_csv(csv_path)
        if df.empty: return None
        article_name = os.path.basename(csv_path).replace("_views.csv", "")
        category = df['category'].iloc[0] if 'category' in df.columns else "Unknown"
        
        df['timestamp'] = pd.to_datetime(df['timestamp'], format='%Y%m%d%H', errors='coerce')
        df = df.dropna(subset=['timestamp']).sort_values('timestamp')
        
        if df.empty or len(df) < 60: return None # Need enough data for baselines
            
        peak_idx_int = df['views'].idxmax()
        peak_date = df.loc[peak_idx_int, 'timestamp']
        peak_views = df.loc[peak_idx_int, 'views']
        
        # 1. Peak Magnification (How explosive?)
        pre_event_baseline = df['views'].head(14).median()
        if pre_event_baseline == 0: pre_event_baseline = 1
        magnification = peak_views / pre_event_baseline
        
        # 2. Baseline Stickiness (Did interest stay after the event?)
        post_event_baseline = df['views'].tail(14).median()
        stickiness = post_event_baseline / pre_event_baseline
        
        # 3. Attention Velocity (Speed to Peak)
        days_to_peak = (peak_date - df['timestamp'].iloc[0]).days
        velocity = peak_views / (days_to_peak + 1)
        
        # 4. Attention Half-Life (Existing)
        after_peak = df.loc[peak_idx_int:].copy()
        half_peak = peak_views / 2
        half_life_row = after_peak[after_peak['views'] <= half_peak]
        half_life = (half_life_row.iloc[0]['timestamp'] - peak_date).days if not half_life_row.empty else 180 # Assume max if never reached
        
        return {
            "name": article_name,
            "category": category,
            "half_life": half_life,
            "magnification": magnification,
            "stickiness": stickiness,
            "velocity": velocity,
            "peak_views": peak_views
        }
    except Exception as e:
        return None

if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    csv_files = glob.glob(os.path.join(data_dir, "*_views.csv"))
    results = []
    
    for f in csv_files:
        res = analyze_article_advanced(f)
        if res: results.append(res)
    
    df_all = pd.DataFrame(results)
    
    # 1. AGGREGATE TABLE
    print("\n" + "="*80)
    print("ADVANCED NUMERICAL ANALYSIS BY CATEGORY")
    print("="*80)
    stats = df_all.groupby('category').agg({
        'half_life': ['mean', 'std'],
        'magnification': 'mean',
        'stickiness': 'mean',
        'velocity': 'mean'
    }).round(2)
    print(stats)
    
    # 2. OUTLIER IDENTIFICATION
    print("\n" + "="*80)
    print("TECHNICAL OUTLIERS (KEY EVENT CASE STUDIES)")
    print("="*80)
    
    print("\n[TOP 3: MOST EXPLOSIVE (HIGHEST MAGNIFICATION)]")
    print(df_all.sort_values('magnification', ascending=False)[['name', 'category', 'magnification']].head(3))
    
    print("\n[TOP 3: MOST STICKY (HIGHEST BASELINE SHIFT)]")
    print(df_all.sort_values('stickiness', ascending=False)[['name', 'category', 'stickiness']].head(3))
    
    print("\n[TOP 3: HIGHEST VELOCITY (FASTEST GROWTH)]")
    print(df_all.sort_values('velocity', ascending=False)[['name', 'category', 'velocity']].head(3))

    print("\n[LEAST PERSISTENT (FASTEST FORGOTTEN)]")
    print(df_all.sort_values('half_life', ascending=True)[['name', 'category', 'half_life']].head(3))
