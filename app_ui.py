import streamlit as st
from PIL import Image

st.subheader("Hitamo uburyo bwo gushyiramo ifoto y'amazi")

uburyo = st.radio(
    "Uburyo bw'ifoto:",
    ["Gufotora ako kanya (Camera)", "Gukura ifoto muri file (Upload)"],
    horizontal=True,
)

ifoto_yatoranyijwe = None

if uburyo == "Gufotora ako kanya (Camera)":
    ifoto_yatoranyijwe = st.camera_input("Fata ifoto y'amazi")
else:
    ifoto_yatoranyijwe = st.file_uploader(
        "Hitamo ifoto y'amazi muri file yawe",
        type=["jpg", "jpeg", "png"],
    )

if ifoto_yatoranyijwe is not None:
    ifoto_pil = Image.open(ifoto_yatoranyijwe).convert("RGB")
    st.image(ifoto_pil, caption="Ifoto y'amazi yatoranyijwe", use_container_width=True)

    # Hano ukomereza ku isesengura ryawe risanzwe (ingano y'amazi, udukoko/imyanda, filtration)
