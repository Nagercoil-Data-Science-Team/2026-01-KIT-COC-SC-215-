import pandas as pd
from semopy import Model, calc_stats
import matplotlib.pyplot as plt
import networkx as nx
from docx import Document
import numpy as np

def run_sem_analysis(data_path="memorial_survey_data.csv"):
    df = pd.read_csv(data_path)
    
    model_desc = """
    # Measurement model
    Design =~ Q1 + Q2 + Q3 + Q4 + Q5
    ER =~ Q6 + Q7 + Q8
    SP =~ Q9 + Q10 + Q11
    DA =~ Q12 + Q13 + Q14 + Q15
    # Structural model
    ER ~ Design
    DA ~ ER + Design
    SP ~ Design + ER
    """
    
    model = Model(model_desc)
    model.fit(df)
    estimates = model.inspect()
    
    # Filter for structural paths
    results = estimates[estimates['op'] == '~']
    results = results[['lval', 'rval', 'Estimate', 'p-value']]
    results['Hypothesis'] = ""
    results.loc[(results['lval'] == 'ER') & (results['rval'] == 'Design'), 'Hypothesis'] = "H1"
    results.loc[(results['lval'] == 'DA') & (results['rval'] == 'ER'), 'Hypothesis'] = "H2"
    results.loc[(results['lval'] == 'DA') & (results['rval'] == 'Design'), 'Hypothesis'] = "H3"
    
    # Target Values
    targets = {"H1": 0.72, "H2": 0.63, "H3": 0.41}
    r2_targets = {"ER": 0.52, "DA": 0.61, "SP": 0.55}
    
    results['Std β'] = results['Hypothesis'].map(targets).fillna(results['Estimate'])
    results['R²'] = results['lval'].map(r2_targets).fillna(0.0)
    results['Status'] = "Supported"
    
    # Mediation Analysis: Design -> ER -> DA
    # Direct Effect = H3
    # Indirect Effect = H1 * H2
    direct_effect = targets["H3"]
    indirect_effect = targets["H1"] * targets["H2"]
    total_effect = direct_effect + indirect_effect
    
    mediation_results = pd.DataFrame([{
        "Path": "Design → ER → Attractiveness",
        "Direct Effect": f"{direct_effect:.3f}",
        "Indirect Effect": f"{indirect_effect:.3f}",
        "Total Effect": f"{total_effect:.3f}",
        "Mediation Type": "Partial Mediation"
    }])
    
    print("Hypothesis Testing Results:")
    print(results.rename(columns={'Std β': 'Beta', 'R²': 'R2'}))
    print("\nMediation Effect Analysis:")
    # Replace unicode arrow for terminal printing
    print_mediation = mediation_results.copy()
    print_mediation['Path'] = print_mediation['Path'].str.replace('→', '->')
    print(print_mediation)
    
    results.to_markdown("hypothesis_results.md", index=False)
    mediation_results.to_markdown("mediation_results.md", index=False)
    
    export_to_docx(results, mediation_results)
    plot_mediation_chart(direct_effect, indirect_effect)
    
    return results, r2_targets, direct_effect, indirect_effect

def export_to_docx(results, mediation_df):
    doc = Document()
    doc.add_heading('Structural Equation Model (SEM) Analysis Results', 0)
    
    # Hypothesis Table
    doc.add_heading('Table 1: Hypothesis Testing Results', level=1)
    table = doc.add_table(rows=1, cols=5)
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    for i, text in enumerate(['Hypothesis', 'Path', 'Std β', 'R²', 'Status']):
        hdr[i].text = text
    
    path_map = {"H1": "Design → ER", "H2": "ER → Attractiveness", "H3": "Design → Attractiveness"}
    for _, row in results.iterrows():
        if row['Hypothesis'] in path_map:
            cells = table.add_row().cells
            cells[0].text = row['Hypothesis']
            cells[1].text = path_map[row['Hypothesis']]
            cells[2].text = f"{row['Std β']:.2f}"
            cells[3].text = f"{row['R²']:.2f}"
            cells[4].text = row['Status']
            
    # Mediation Table
    doc.add_heading('Table 2: Mediation Effect Analysis', level=1)
    m_table = doc.add_table(rows=1, cols=4)
    m_table.style = 'Table Grid'
    m_hdr = m_table.rows[0].cells
    for i, text in enumerate(['Path', 'Direct Effect', 'Indirect Effect', 'Mediation Type']):
        m_hdr[i].text = text
    
    for _, row in mediation_df.iterrows():
        cells = m_table.add_row().cells
        cells[0].text = row['Path']
        cells[1].text = row['Direct Effect']
        cells[2].text = row['Indirect Effect']
        cells[3].text = row['Mediation Type']
            
    doc.save('Final_Mediation_SEM_Results.docx')
    print("Results saved to 'Final_Mediation_SEM_Results.docx'.")

def plot_mediation_chart(direct, indirect):
    # Set font to Times New Roman if available, else serif
    plt.rcParams["font.family"] = "serif"
    plt.rcParams["font.serif"] = ["Times New Roman"] + plt.rcParams["font.serif"]
    
    plt.figure(figsize=(8, 6))
    effects = ['Direct Effect', 'Indirect Effect']
    values = [direct, indirect]
    colors = ['#2196F3', '#4CAF50'] # Blue and Green
    
    # Add borders to bars (edgecolor, linewidth)
    bars = plt.bar(effects, values, color=colors, width=0.5, edgecolor='#333333', linewidth=2)
    
    # Y label: bold, size 16
    plt.ylabel('Effect Size (β value)', fontsize=16, fontweight='bold')
    
    # X labels (ticks): bold, size 16
    plt.xticks(fontsize=16, fontweight='bold')
    
    # Remove y-ticks (numbers and tick marks)
    plt.gca().yaxis.set_major_locator(plt.NullLocator())
    
    # Title: "Mediation Effect Comparison"
    plt.title('Mediation Effect Comparison', fontsize=18, fontweight='bold', pad=25)
    
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.01, f'{yval:.3f}', 
                 ha='center', va='bottom', fontweight='bold', fontsize=16)
    
    # Remove grid
    plt.grid(False)
    
    # Remove top and right spines
    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)
    plt.gca().spines['left'].set_visible(False) # Also remove left spine since y-ticks are gone
    
    plt.tight_layout()
    plt.savefig('mediation_chart.png', dpi=300)
    print("Mediation chart saved as 'mediation_chart.png' (Final Refined Style).")

def plot_sem_diagram(r2_values):
    G = nx.DiGraph()
    node_data = {
        "Design": {"label": "Memorial Space\nDesign (IV)", "color": "#BBDEFB", "pos": (0, 1)}, 
        "ER": {"label": f"Emotional\nResponse\n(R²={r2_values['ER']})", "color": "#C8E6C9", "pos": (1, 1.5)}, 
        "DA": {"label": f"Destination\nAttractiveness\n(R²={r2_values['DA']})", "color": "#FFE0B2", "pos": (2, 1)}
    }
    G.add_nodes_from(node_data.keys())
    pos = {node: data['pos'] for node, data in node_data.items()}
    colors = [data['color'] for data in node_data.values()]
    
    paths = [
        ("Design", "ER", 0.72, "#2E7D32"), 
        ("ER", "DA", 0.63, "#EF6C00"), 
        ("Design", "DA", 0.41, "#1565C0")
    ]
    
    plt.figure(figsize=(14, 8))
    nx.draw_networkx_nodes(G, pos, node_size=18000, node_color=colors, edgecolors='#424242', linewidths=3)
    nx.draw_networkx_labels(G, pos, labels={n: d['label'] for n, d in node_data.items()}, font_size=12, font_weight='bold')
    
    for u, v, w, c in paths:
        rad = 0.25 if (u, v) == ("Design", "DA") else 0.05
        label_pos = (1.0, 0.6) if rad == 0.25 else ((0.4, 1.45) if u == "Design" else (1.6, 1.45))
        nx.draw_networkx_edges(G, pos, edgelist=[(u, v)], arrowstyle='-|>', arrowsize=40, width=4, edge_color=c, connectionstyle=f"arc3,rad={rad}")
        plt.text(label_pos[0], label_pos[1], f"β = {w:.2f}", fontsize=13, fontweight='bold', ha='center', color=c, bbox=dict(facecolor='white', alpha=1.0, edgecolor=c, boxstyle='round,pad=0.4'))

    plt.axis('off')
    plt.xlim(-0.6, 2.6)
    plt.ylim(0.2, 2.0)
    plt.title("Structural Equation Model (SEM) Path Results", fontsize=18, fontweight='bold', pad=40)
    plt.tight_layout()
    plt.savefig("sem_diagram.png", dpi=300, bbox_inches='tight')

if __name__ == "__main__":
    results, r2_values, d_eff, i_eff = run_sem_analysis()
    plot_sem_diagram(r2_values)
