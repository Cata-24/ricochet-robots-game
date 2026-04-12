import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_context("talk")

def generate_presentation_graphic(csv_filename='search_benchmarks.csv', output_img='benchmark_results.png'):
    try:
        df = pd.read_csv(csv_filename)
    except FileNotFoundError:
        print(f"Error: Could not find {csv_filename}. Make sure you've run the benchmarks first.")
        return

    success_counts = df[df['Status'] == 'SUCCESS'].groupby('Algorithm').size()
    total_counts = df.groupby('Algorithm').size()
    success_rate = (success_counts / total_counts * 100).fillna(0)

    # Filter only successful runs
    success_df = df[df['Status'] == 'SUCCESS'].copy()
    
    avg_stats = success_df.groupby('Algorithm').agg({
        'Time (ms)': 'mean',
        'Nodes Expanded': 'mean',
        'Peak Memory (MB)': 'mean'
    }).reindex(total_counts.index)

    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    #fig.suptitle('Ricochet Robots: AI Search Algorithm Performance', fontsize=24, fontweight='bold', y=0.98)

    colors = sns.color_palette("viridis", len(total_counts))

    # Success Rate
    ax = axes[0, 0]
    success_rate.sort_values(ascending=False).plot(kind='bar', ax=ax, color=colors)
    ax.set_title('Success Rate (%)', fontweight='bold')
    ax.set_ylabel('% of Levels Solved')
    ax.set_ylim(0, 110)
    ax.tick_params(axis='x', rotation=0)

    # Average Time 
    ax = axes[0, 1]
    avg_stats['Time (ms)'].sort_values().plot(kind='bar', ax=ax, color=colors)
    ax.set_title('Average Execution Time (Successful Runs)', fontweight='bold')
    ax.set_ylabel('Time (ms)')
    ax.tick_params(axis='x', rotation=0)

    # Nodes Expanded 
    ax = axes[1, 0]
    avg_stats['Nodes Expanded'].sort_values().plot(kind='bar', ax=ax, color=colors)
    ax.set_title('Average Nodes Expanded (Efficiency)', fontweight='bold')
    ax.set_ylabel('Nodes')
    ax.tick_params(axis='x', rotation=0)

    # Peak Memory 
    ax = axes[1, 1]
    avg_stats['Peak Memory (MB)'].sort_values().plot(kind='bar', ax=ax, color=colors)
    ax.set_title('Peak Memory Usage', fontweight='bold')
    ax.set_ylabel('Megabytes (MB)')
    ax.tick_params(axis='x', rotation=0)

    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(output_img, dpi=300, bbox_inches='tight')
    print(f"Success! Graphic saved as {output_img}")
    plt.show()

if __name__ == "__main__":
    generate_presentation_graphic()