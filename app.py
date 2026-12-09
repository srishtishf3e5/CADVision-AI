import streamlit as st
import pandas as pd
from pathlib import Path
from PIL import Image

st.set_page_config(page_title="CADVision AI", page_icon="🔍", layout="wide")

BASE = Path(__file__).parent
OUT = BASE / "outputs"

st.title("🔍 CADVision AI")
st.subheader("Intelligent CAD-to-Real Component Inspection System")
st.caption("CAD component inventory • Visual inspection • Reviewable reports")

cases = {
    "Case 1": "case1",
    "Case 2": "case2"
}
selected = st.sidebar.selectbox("Select inspection case", list(cases))
case = cases[selected]

csv_path = OUT / f"{case}_inspection.csv"
map_path = OUT / f"{case}_component_map.jpg"
real_path = OUT / f"{case}_real_reference.jpg"

if not csv_path.exists():
    st.error(f"Inspection report not found: {csv_path}")
    st.stop()

df = pd.read_csv(csv_path)
df["manual_status"] = df["manual_status"] if "manual_status" in df.columns else "Unreviewed"
df["review_notes"] = df["review_notes"] if "review_notes" in df.columns else ""

total = len(df)
visible = int((df["cad_reference"] == "VISIBLE").sum())
unverified = int((df["real_image_status"] == "UNVERIFIED").sum())

c1, c2, c3 = st.columns(3)
c1.metric("Components in JSON", total)
c2.metric("Components visible in CAD mask", visible)
c3.metric("Real-image status unverified", unverified)

st.divider()
st.header("Visual inspection")
left, right = st.columns(2)

with left:
    st.markdown("**CAD component map**")
    if map_path.exists():
        st.image(Image.open(map_path), use_container_width=True)
    else:
        st.warning("CAD component map not found.")

with right:
    st.markdown("**Real assembly photograph**")
    if real_path.exists():
        st.image(Image.open(real_path), use_container_width=True)
    else:
        st.warning("Real reference photograph not found.")

st.divider()
st.header("Component inspection report")
st.info("UNVERIFIED means automated CAD-to-real matching has not confirmed presence or absence. Do not interpret it as MISSING.")

st.dataframe(df, use_container_width=True, hide_index=True)

st.divider()
st.header("Manual component verification")
st.caption("Review the real assembly photograph and record your assessment. These are human-reviewed results, not automatic AI predictions.")

component_options = df["component"].astype(str).tolist()
component = st.selectbox("Choose a component", component_options)
row_index = df.index[df["component"].astype(str) == component][0]

statuses = ["Unreviewed", "Present", "Missing", "Uncertain"]
current_status = df.loc[row_index, "manual_status"]
default_index = statuses.index(current_status) if current_status in statuses else 0

new_status = st.selectbox("Your verification", statuses, index=default_index)
notes = st.text_input(
    "Review notes (optional)",
    value=str(df.loc[row_index, "review_notes"])
)

if st.button("Save component review", type="primary"):
    df.loc[row_index, "manual_status"] = new_status
    df.loc[row_index, "review_notes"] = notes
    df.to_csv(csv_path, index=False)
    st.success(f"Review saved for {component}.")
    st.rerun()

st.divider()
st.header("Reviewed inspection report")

reviewed = int((df["manual_status"] != "Unreviewed").sum())
st.progress(reviewed / total if total else 0)
st.write(f"Reviewed: **{reviewed}/{total}** components")

st.download_button(
    "⬇️ Download reviewed CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name=f"{case}_reviewed_inspection.csv",
    mime="text/csv"
)

st.divider()
st.header("System capabilities")
st.markdown("""
- Reads component names and stencil values from JSON metadata.
- Uses segmentation masks to identify CAD-reference components.
- Generates a color-coded component map.
- Produces a component-wise CSV inspection report.
- Supports manual verification and reviewed report export.
- Keeps uncertain real-image detections explicitly unverified.
""")

st.caption("CADVision AI | Prototype inspection dashboard")
