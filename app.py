"""PlasticWise AI - Streamlit app.  Run:  streamlit run app.py"""
import hashlib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

import ui
from predict_utils import load_assets, prepare_image, predict
from smart_input import get_image_input

HISTORY = Path(__file__).parent / "history.csv"
THRESHOLD = 0.60
COLS = ["timestamp", "filename", "predicted_class", "confidence", "status"]
PAGES = ["Home", "Classify", "History", "About"]

st.set_page_config(page_title="PlasticWise AI", page_icon="♻️", layout="wide", initial_sidebar_state="collapsed")
ui.inject_css()


@st.cache_resource(show_spinner="Loading model...")
def get_assets():
    return load_assets()


try:
    model, class_names, guide = get_assets()
except Exception as err:
    st.error(f"Could not load the model files. {err}")
    st.stop()


def log_prediction(name, cls, conf, status):
    row = pd.DataFrame([[datetime.now().strftime("%Y-%m-%d %H:%M:%S"), name, cls, round(conf, 4), status]], columns=COLS)
    row.to_csv(HISTORY, mode="a", header=not HISTORY.exists(), index=False)


def go_classify():
    st.session_state["page"] = "Classify"


# ------------------------------------------------------------ top bar
left, right = st.columns([1.1, 3])
left.markdown('<div class="brand">♻️ Plastic<span>Wise</span> AI</div>', unsafe_allow_html=True)
page = right.radio("Menu", PAGES, horizontal=True, label_visibility="collapsed", key="page")

# ------------------------------------------------------------ Home
if page == "Home":
    st.markdown(ui.hero(), unsafe_allow_html=True)
    st.button("Try it now  →", on_click=go_classify)
    st.markdown(ui.stats([("90.4%", "Accuracy on unseen test images"), ("12,259", "Images in the dataset"),
                          ("10", "Waste classes"), ("1,839", "Images used for final testing")]), unsafe_allow_html=True)
    st.markdown('<div class="sec">How it works</div>' + ui.steps(), unsafe_allow_html=True)
    st.markdown('<div class="sec">What it can recognise</div>' + ui.chips(class_names), unsafe_allow_html=True)

# ------------------------------------------------------------ Classify
elif page == "Classify":
    st.markdown('<div class="sec" style="margin-top:14px">Classify a photo</div>', unsafe_allow_html=True)
    file = get_image_input()

    if file is None:
        st.markdown(ui.card("Tip", "<p style='margin:0'>For the best result, keep the item in the centre of the photo, "
                            "in good light, with a plain background.</p>"), unsafe_allow_html=True)
    else:
        try:
            data = file.getvalue()
            img = prepare_image(file)
        except Exception:
            st.error("This file could not be read as an image. Please try another JPG or PNG photo.")
            st.stop()

        with st.spinner("Analysing your photo..."):
            probs = predict(model, img)
        order = np.argsort(-probs)[:3]
        top, conf = class_names[order[0]], float(probs[order[0]])
        sure = conf >= THRESHOLD

        col_img, col_res = st.columns([1, 1.25], gap="large")
        with col_img:
            st.image(img, caption=getattr(file, "name", "camera photo"), width="stretch")
        with col_res:
            if not sure:
                st.markdown(ui.result_card("warn", top, conf, "Not sure - try a clearer photo"), unsafe_allow_html=True)
                st.caption(f"Best guess: {top}")
            elif top == "plastic":
                st.markdown(ui.result_card("plastic", top, conf, "Plastic detected"), unsafe_allow_html=True)
                st.markdown(ui.tips_card(guide[top]), unsafe_allow_html=True)
            else:
                st.markdown(ui.result_card("other", top, conf, top.capitalize()), unsafe_allow_html=True)
                st.markdown(ui.tips_card(guide[top]), unsafe_allow_html=True)

        st.markdown('<div class="sec">Top-3 predictions</div>', unsafe_allow_html=True)
        st.markdown(ui.top3([(class_names[i], float(probs[i]) * 100) for i in order]), unsafe_allow_html=True)

        # save each photo only once, even if the page reruns
        key = hashlib.md5(data).hexdigest()
        if key not in st.session_state.setdefault("logged", set()):
            st.session_state["logged"].add(key)
            log_prediction(getattr(file, "name", "camera"), top, conf, "sure" if sure else "not sure")

# ------------------------------------------------------------ History
elif page == "History":
    st.markdown('<div class="sec" style="margin-top:14px">History & Stats</div>', unsafe_allow_html=True)
    if not HISTORY.exists():
        st.info("No predictions yet. Classify a photo first.")
    else:
        df = pd.read_csv(HISTORY)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total predictions", len(df))
        c2.metric("Plastic detected", int((df["predicted_class"] == "plastic").sum()))
        c3.metric("Not sure", int((df["status"] == "not sure").sum()))
        c4.metric("Average confidence", f"{df['confidence'].mean() * 100:.1f}%")
        st.markdown('<div class="sec">Predictions per class</div>', unsafe_allow_html=True)
        st.bar_chart(df["predicted_class"].value_counts(), color="#16a34a")
        st.markdown('<div class="sec">All predictions</div>', unsafe_allow_html=True)
        st.dataframe(df.iloc[::-1], width="stretch", hide_index=True)
        st.download_button("Download history (CSV)", df.to_csv(index=False), "history.csv", "text/csv")

# ------------------------------------------------------------ About
else:
    st.markdown('<div class="sec" style="margin-top:14px">About the project</div>', unsafe_allow_html=True)
    a, b = st.columns(2, gap="large")
    a.markdown(ui.card("The model", "<p>MobileNetV2, pretrained on ImageNet and fine-tuned on the Garbage Classification "
                       "dataset (12,259 images, 10 classes).</p>"), unsafe_allow_html=True)
    b.markdown(ui.card("Test results", "<p>On 1,839 unseen images: accuracy 90.4%, macro-F1 0.897. "
                       "For the plastic class: precision 0.867 and recall 0.812.</p>"), unsafe_allow_html=True)
    st.markdown('<div class="sec">Limitations</div>' + ui.card("Please keep in mind", "<div class='tips'><ul>"
        "<li>The app cannot tell plastic types (PET, HDPE, PP). The dataset has only one plastic class.</li>"
        "<li>Plastic is sometimes confused with glass and metal, especially transparent bottles.</li>"
        "<li>It may give a wrong answer for things that are not in the 10 classes, such as a person.</li>"
        "<li>Recycling tips are general. Rules are different in every city.</li></ul></div>"), unsafe_allow_html=True)

st.markdown(ui.footer(), unsafe_allow_html=True)
