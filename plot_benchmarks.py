import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_context("poster")

def generate_presentation_graphic(csv_filename='search_benchmarks.csv', output_img='benchmark_results.png'):
    try:
        df = pd.read_csv(csv_filename)
    except FileNotFoundError:
        print(f"Erro: Não foi possível encontrar {csv_filename}. Corre os benchmarks primeiro.")
        return
    
    success_counts = df[df['Status'] == 'SUCCESS'].groupby('Algorithm').size()
    total_counts = df.groupby('Algorithm').size()
    success_rate = (success_counts / total_counts * 100).fillna(0)

    success_df = df[df['Status'] == 'SUCCESS'].copy()
    
    avg_stats = success_df.groupby('Algorithm').agg({
        'Time (ms)': 'mean',
        'Nodes Expanded': 'mean',
        'Peak Memory (MB)': 'mean'
    }).reindex(total_counts.index)

    fig, axes = plt.subplots(2, 2, figsize=(22, 14)) 

    colors = sns.color_palette("viridis", len(total_counts))

    def format_axis(ax, title, ylabel):
        ax.set_title(title, fontweight='bold', pad=20)
        ax.set_ylabel(ylabel)
        ax.set_xlabel("Algoritmo")
        ax.tick_params(axis='x', rotation=45)
        for tick in ax.get_xticklabels():
            tick.set_horizontalalignment('right')

    ax = axes[0, 0]
    success_rate.sort_values(ascending=False).plot(kind='bar', ax=ax, color=colors)
    format_axis(ax, 'Taxa de Sucesso (%)', '% de Níveis Resolvidos')
    ax.set_ylim(0, 110)

    ax = axes[0, 1]
    avg_stats['Time (ms)'].sort_values().plot(kind='bar', ax=ax, color=colors)
    format_axis(ax, 'Tempo Médio de Execução', 'Tempo (ms)')

    ax = axes[1, 0]
    avg_stats['Nodes Expanded'].sort_values().plot(kind='bar', ax=ax, color=colors)
    format_axis(ax, 'Média de Nós Expandidos', 'Nós')

    ax = axes[1, 1]
    avg_stats['Peak Memory (MB)'].sort_values().plot(kind='bar', ax=ax, color=colors)
    format_axis(ax, 'Pico de Uso de Memória', 'Megabytes (MB)')

    plt.tight_layout()
    plt.savefig(output_img, dpi=300, bbox_inches='tight')
    print(f"Gráfico principal guardado como {output_img}\n")

    print("=" * 60)
    print(" TABELAS PARA A APRESENTAÇÃO")
    print("=" * 60)

    print("\n[TABELA 1: Cenários Fácil vs Difícil - Média de Nós Expandidos]")
    pivot_diff = success_df.pivot_table(values='Nodes Expanded', index='Algorithm', columns='Difficulty', aggfunc='mean')
    print(pivot_diff.dropna().round(0).to_string())

    print("\n[TABELA 2: Comparação de Heurísticas]")
    heuristics_df = success_df[success_df['Algorithm'].isin(['A* (Basic)', 'A* (Multi)'])]
    if not heuristics_df.empty:
        h_table = heuristics_df.groupby('Algorithm').agg({'Nodes Expanded': 'mean', 'Time (ms)': 'mean'}).round(2)
        print(h_table.to_string())

    print("\n[TABELA 3: Parametrização (Weighted A*)]")
    param_df = success_df[success_df['Algorithm'].isin(['A* (Multi)', 'WA* (W=1.5)', 'WA* (W=2.0)'])]
    if not param_df.empty:
        p_table = param_df.groupby('Algorithm').agg({'Nodes Expanded': 'mean', 'Path Length': 'mean'}).round(2)
        print(p_table.to_string())
    
    print("\n" + "=" * 60)
    plt.show()

if __name__ == "__main__":
    generate_presentation_graphic()