import matplotlib
matplotlib.use('Agg') # <-- FIX: Set the non-interactive backend
import os
import pandas as pd
import matplotlib.pyplot as plt

def create_visuals(df, output_folder):
    """Generates varied visualizations: a pie chart and a scatter plot (or histogram as a fallback)."""
    chart_paths = []
    
    plt.style.use('dark_background')

    # --- Auto-detect columns ---
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns
    numeric_cols = df.select_dtypes(include=['number']).columns

    # --- 1. Generate a Pie Chart for the first categorical column ---
    if len(categorical_cols) > 0:
        cat_col = categorical_cols[0]
        fig, ax = plt.subplots(figsize=(10, 7))
        
        value_counts = df[cat_col].value_counts()
        top_categories = value_counts.nlargest(7)
        if len(value_counts) > 7:
            top_categories['Other'] = value_counts.iloc[7:].sum()

        wedges, texts, autotexts = ax.pie(
            top_categories, 
            autopct='%1.1f%%',
            startangle=90, 
            counterclock=False,
            labels=top_categories.index,
            wedgeprops={'edgecolor': 'black', 'linewidth': 1},
            textprops={'color': 'white'}
        )

        for autotext in autotexts:
            autotext.set_color('black')
            autotext.set_weight('bold')
        
        ax.set_title(f'Distribution of "{cat_col}"', fontsize=16, color='white', pad=20)
        
        pie_chart_path = os.path.join('charts', 'pie_chart.png')
        plt.savefig(os.path.join(output_folder, pie_chart_path), facecolor='black', bbox_inches='tight')
        plt.close(fig)
        chart_paths.append(pie_chart_path)

    # --- 2. Generate a Scatter Plot if possible, otherwise a Histogram ---
    if len(numeric_cols) >= 2:
        x_col = numeric_cols[0]
        y_col = numeric_cols[1]
        fig, ax = plt.subplots(figsize=(10, 6))

        ax.scatter(df[x_col], df[y_col], alpha=0.7, color='#FF00FF')

        ax.set_title(f'Relationship between "{x_col}" and "{y_col}"', fontsize=16, color='white', pad=20)
        ax.set_xlabel(x_col, fontsize=12, color='white')
        ax.set_ylabel(y_col, fontsize=12, color='white')
        ax.grid(True, linestyle='--', alpha=0.5)
        
        scatter_path = os.path.join('charts', 'scatter_plot.png')
        plt.savefig(os.path.join(output_folder, scatter_path), facecolor='black', bbox_inches='tight')
        plt.close(fig)
        chart_paths.append(scatter_path)
        
    elif len(numeric_cols) > 0:
        num_col = numeric_cols[0]
        fig, ax = plt.subplots(figsize=(10, 6))
        
        df[num_col].plot(kind='hist', ax=ax, bins=15, color='#00FFFF', edgecolor='#444444')
        
        ax.set_title(f'Distribution of "{num_col}"', fontsize=16, color='white', pad=20)
        ax.set_ylabel('Frequency', fontsize=12, color='white')
        ax.set_xlabel(num_col, fontsize=12, color='white')
        
        hist_path = os.path.join('charts', 'histogram.png')
        plt.savefig(os.path.join(output_folder, hist_path), facecolor='black', bbox_inches='tight')
        plt.close(fig)
        chart_paths.append(hist_path)
        
    return chart_paths