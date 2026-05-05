import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import os
import glob
import numpy as np
import sys

def analyze_article(csv_path):
    try:
        df = pd.read_csv(csv_path)
        if df.empty: return None
        article_name = os.path.basename(csv_path).replace("_views.csv", "")
        category = df['category'].iloc[0] if 'category' in df.columns else "Unknown"
        
        df['timestamp'] = pd.to_datetime(df['timestamp'], format='%Y%m%d%H', errors='coerce')
        df = df.dropna(subset=['timestamp']).sort_values('timestamp')
        
        if df.empty: return None
            
        peak_idx = df['views'].idxmax()
        peak_date = df.loc[peak_idx, 'timestamp']
        peak_views = df.loc[peak_idx, 'views']
        
        after_peak = df.iloc[peak_idx:].copy()
        half_peak = peak_views / 2
        half_life_row = after_peak[after_peak['views'] <= half_peak]
        
        half_life_days = (half_life_row.iloc[0]['timestamp'] - peak_date).days if not half_life_row.empty else None
        
        df['days_from_peak'] = (df['timestamp'] - peak_date).dt.days
        df['relative_views'] = df['views'] / peak_views
        
        return df, article_name, category, peak_date, half_life_days
    except Exception:
        return None

def get_shades(base_color, n):
    rgb = mcolors.to_rgb(base_color)
    hsv = mcolors.rgb_to_hsv(rgb)
    return [mcolors.hsv_to_rgb((hsv[0], max(0.2, hsv[1] - (i/n)*0.5), max(0.4, hsv[2] - (i/n)*0.4))) for i in range(n)]

def plot_attention_eight_panels(results):
    categories = [
        "Unexpected Death", "Planned Transition", "Cultural Milestone",
        "Crisis & Disaster", "Scientific Breakthrough", "Public Scandal",
        "Ephemeral Fad", "Legal Ruling"
    ]
    
    # ADJUST THIS: figsize=(width, height)
    # Increased width from 20 to 30
    fig, axes = plt.subplots(4, 2, figsize=(30, 24), sharex=True)
    axes = axes.flatten()
    
    base_colors = {
        "Unexpected Death": "#E74C3C", "Planned Transition": "#3498DB", "Cultural Milestone": "#27AE60",
        "Crisis & Disaster": "#8E44AD", "Scientific Breakthrough": "#F39C12", "Public Scandal": "#D35400",
        "Ephemeral Fad": "#16A085", "Legal Ruling": "#2C3E50"
    }
    
    for i, cat in enumerate(categories):
        ax = axes[i]
        cat_results = [r for r in results if r[2] == cat]
        
        for idx, (df, name, category, peak_date, half_life) in enumerate(cat_results):
            # Each line is now a solid base color with alpha for overlap visibility
            ax.plot(df['days_from_peak'], df['relative_views'], 
                    color=base_colors.get(cat, "#7F8C8D"), 
                    alpha=0.4, linewidth=1.5,
                    label=f"{name} ({half_life if half_life is not None else '>N'}d)")
        
        ax.set_title(cat, fontsize=18, fontweight='bold', color=base_colors.get(cat, "black"))
        ax.axhline(0.5, color='black', linestyle='--', alpha=0.2)
        ax.set_ylabel("Relative Views")
        ax.set_xlim(-5, 45)
        ax.set_ylim(0, 1.1)
        ax.grid(True, alpha=0.1)
        # ax.legend(bbox_to_anchor=(1.01, 1), loc='upper left', fontsize=8)

    plt.xlabel("Days from Peak Event", fontsize=14)
    plt.suptitle("Eight-Panel Comparative Analysis of Collective Attention Span", fontsize=26, y=0.99)
    plt.tight_layout(rect=[0, 0.03, 0.85, 0.97])
    
    output_path = os.path.join(os.path.dirname(__file__), "output/eight_panel_attention.png")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300)
    print(f"\nSaved eight-panel visualization to {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(__file__)
    data_dir = os.path.join(base_dir, "data")
    csv_files = glob.glob(os.path.join(data_dir, "*_views.csv"))
    
    all_results = []
    for f in csv_files:
        res = analyze_article(f)
        if res: all_results.append(res)
    
    if all_results:
        try:
            plot_attention_eight_panels(all_results)
            
            # Print aggregate stats
            print("\n" + "="*50)
            print("AGGREGATE STATISTICS BY CATEGORY (80 TOKENS)")
            print("="*50)
            df_stats = pd.DataFrame([{ "Name": r[1], "Category": r[2], "HalfLife": r[4]} for r in all_results])
            stats = df_stats.groupby('Category')['HalfLife'].agg(['mean', 'std', 'count']).sort_values('mean')
            print(stats)
            
        except Exception as e:
            print(f"Visualization failed: {e}")
