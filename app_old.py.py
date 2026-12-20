"""PlasticWise AI - Streamlit app.  Run:  streamlit run app.py"""
import hashlib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from predict_utils import load_assets, prepare_image, predict

HISTORY = Path(__file__).parent / "history.csv"
THRESHOLD = 0.60
COLS = ["timestamp", "filename", "predicted_class", "confidence", "status"]

st.set_page_config(page_title="PlasticWise AI", page_icon="♻️", layout="centered")


@st.cache_resource(show_spinner="Loading model...")
def get_assets():
    return load_assets()


try:
    model, class_names, guide = get_assets()
except Exception as e:
    st.error(f"Could not load the model files. {e}")
    st.stop()


def log_prediction(name, cls, conf, status):
    row = pd.DataFrame([[datetime.now().strftime("%Y-%m-%d %H:%M:%S"), name, cls, round(conf, 4), status]], columns=COLS)
    row.to_csv(HISTORY, mode="a", header=not HISTORY.exists(), index=False)


def show_guide(cls):
    g = guide[cls]
    st.markdown(f"**{g['title']}** | _{g['group']}_")
    for t in g["tips"]:
        st.markdown(f"- {t}")


page = st.sidebar.radio("Menu", ["Home", "Classify", "History & Stats", "About"])
st.sidebar.caption("Educational prototype. Not a certified recycling or material-testing tool.")

# ---------------------------------------------------------------- Home
if page == "Home":
    st.title("♻️ PlasticWise AI")
    st.write("Take or upload a photo of a waste item. The app tells you what type of waste it is "
             "and gives a short recycling tip. It is mainly built to find **plastic** waste.")
    st.write("It can recognise these 10 classes:")
    st.write(", ".join(c.capitalize() for c in class_names))
    st.info("Go to **Classify** in the menu to start.")

# ---------------------------------------------------------------- Classify
elif page == "Classify":
    st.title("Classify a photo")
    source = st.radio("Photo source", ["Upload a photo", "Use camera"], horizontal=True)
    file = (st.file_uploader("Choose a JPG or PNG image", type=["jpg", "jpeg", "png"])
            if source == "Upload a photo" else st.camera_input("Take a photo"))

    if file is not None:
        try:
            data = file.getvalue()
            img = prepare_image(file)
        except Exception:
            st.error("This file could not be read as an image. Please try another JPG or PNG photo.")
            st.stop()

        st.image(img, caption=getattr(file, "name", "camera photo"), width="stretch")
        with st.spinner("Predicting..."):
            probs = predict(model, img)

        order = np.argsort(-probs)[:3]
        top, conf = class_names[order[0]], float(probs[order[0]])
        sure = conf >= THRESHOLD

        if not sure:
            st.warning(f"Not sure - try a clearer photo. (Best guess: {top}, {conf*100:.1f}%)")
        elif top == "plastic":
            st.success(f"♻️ Plastic detected ({conf*100:.1f}% confidence)")
            show_guide(top)
        else:
            st.info(f"Predicted: **{top}** ({conf*100:.1f}% confidence)")
            show_guide(top)

        st.subheader("Top-3 predictions")
        st.bar_chart(pd.DataFrame({"Confidence (%)": [round(float(probs[i]) * 100, 1) for i in order]},
                                  index=[class_names[i] for i in order]))

        # save each photo only once, even if the page reruns
        key = hashlib.md5(data).hexdigest()
        if key not in st.session_state.setdefault("logged", set()):
            st.session_state["logged"].add(key)
            log_prediction(getattr(file, "name", "camera"), top, conf, "sure" if sure else "not sure")

# ---------------------------------------------------------------- History & Stats
elif page == "History & Stats":
    st.title("History & Stats")
    if not HISTORY.exists():
        st.info("No predictions yet. Classify a photo first.")
    else:
        df = pd.read_csv(HISTORY)
        st.write(f"Total predictions: **{len(df)}**")
        st.dataframe(df.iloc[::-1], width="stretch", hide_index=True)
        st.subheader("Predictions per class")
        st.bar_chart(df["predicted_class"].value_counts())
        st.download_button("Download history (CSV)", df.to_csv(index=False), "history.csv", "text/csv")

# ---------------------------------------------------------------- About
else:
    st.title("About")
    st.write("**Model:** MobileNetV2 (pretrained on ImageNet), fine-tuned on the Garbage Classification dataset "
             "(12,259 images, 10 classes).")
    st.write("**Test results (1,839 unseen images):** accuracy 90.4%, macro-F1 0.897. "
             "For the plastic class: precision 0.867, recall 0.812.")
    st.subheader("Limitations")
    st.markdown("- The app cannot tell plastic types (PET, HDPE, PP). The dataset has only one plastic class.\n"
                "- Plastic is sometimes confused with glass and metal, especially transparent bottles.\n"
                "- It may give a wrong answer for items that are not in the 10 classes (for example a person).\n"
                "- Recycling tips are general. Rules are different in every city.")
