import pandas as pd
from docx import Document

# ===============================
# Load dataset
# ===============================
df = pd.read_csv("Memorial_Space_Synthetic_Dataset_200.csv")

# ===============================
# Compute construct-level scores
# ===============================
df["Memorial_Space_Design"] = df[
    ["MSD1_Visual_Appeal",
     "MSD2_Easy_Navigation",
     "MSD3_Reflective_Feeling",
     "MSD4_Meaningful_Elements",
     "MSD5_Comfortable_Environment"]
].mean(axis=1)

df["Emotional_Response"] = df[
    ["ER6_Emotional_Connection",
     "ER7_Thoughtful_Reflective",
     "ER8_Respect_Admiration"]
].mean(axis=1)

df["Sense_of_Place"] = df[
    ["SP9_Sense_of_Place",
     "SP10_Unique_Special",
     "SP11_Emotional_Attachment"]
].mean(axis=1)

df["Destination_Attractiveness"] = df[
    ["DA12_Recommend",
     "DA13_Cultural_Tourism_Interest",
     "DA14_Overall_Attractive",
     "DA15_Revisit_Intention"]
].mean(axis=1)

construct_df = df[
    ["Memorial_Space_Design",
     "Emotional_Response",
     "Sense_of_Place",
     "Destination_Attractiveness"]
]

# ===============================
# Descriptive statistics
# ===============================
desc = pd.DataFrame({
    "Mean": construct_df.mean(),
    "Std. Deviation": construct_df.std(),
    "Minimum": construct_df.min(),
    "Maximum": construct_df.max()
}).round(3)

# ===============================
# Create Word document
# ===============================
doc = Document()
doc.add_heading(
    "Table X. Descriptive Statistics of Study Variables (N = 200)",
    level=1
)

table = doc.add_table(rows=1, cols=5)
table.style = "Table Grid"

hdr_cells = table.rows[0].cells
hdr_cells[0].text = "Variable"
hdr_cells[1].text = "Mean"
hdr_cells[2].text = "Std. Deviation"
hdr_cells[3].text = "Minimum"
hdr_cells[4].text = "Maximum"

# ===============================
# Fill table rows
# ===============================
for variable, row in desc.iterrows():
    cells = table.add_row().cells
    cells[0].text = variable.replace("_", " ")
    cells[1].text = str(row["Mean"])
    cells[2].text = str(row["Std. Deviation"])
    cells[3].text = str(row["Minimum"])
    cells[4].text = str(row["Maximum"])

# ===============================
# Save Word file
# ===============================
doc.save("Construct_Level_Descriptive_Statistics.docx")

print("Word document saved successfully!")
