"""PlasticWise AI - 'search bar' style image input.

One bar where the user can:
  * paste an image link (URL) and press Enter
  * press Ctrl+V to paste a copied image, then press Enter
  * drag & drop a photo from the desktop (or click the attach button)
Camera is available as a second option.
"""
import io
import ipaddress
import socket
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
import streamlit as st
from PIL import Image

MAX_BYTES = 8 * 1024 * 1024          # 8 MB limit for images from links
BAR_CSS = """
<style>
div[data-testid="stChatInput"] { border-radius: 999px; box-shadow: 0 0 22px rgba(34,197,94,.28); transition: box-shadow .25s; }
div[data-testid="stChatInput"]:focus-within { box-shadow: 0 0 34px rgba(34,197,94,.55); }
div[data-testid="stChatInput"] > div { border: 2px solid #22c55e !important; border-radius: 999px !important; }
</style>
"""


class NamedBytesIO(io.BytesIO):
    """A file-like object with a name, so it works like an uploaded file."""
    def __init__(self, data, name):
        super().__init__(data)
        self.name = name


def _is_public_host(host):
    """Block links that point to private/internal addresses (safety for a public app)."""
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise ValueError("Could not find this website. Please check the link.")
    return all(ipaddress.ip_address(i[4][0]).is_global for i in infos)


def fetch_image(url):
    """Download an image from a link. Returns (bytes, name). Raises ValueError with a friendly message."""
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        if " " not in url and "." in url:
            url = "https://" + url
        else:
            raise ValueError("Please paste a full image link (it starts with http:// or https://).")
    try:
        for _ in range(4):                                  # follow a few redirects, checking each one
            p = urlparse(url)
            if p.scheme not in ("http", "https") or not p.hostname:
                raise ValueError("This link is not valid.")
            if not _is_public_host(p.hostname):
                raise ValueError("This link is not allowed.")
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 PlasticWiseAI"},
                             timeout=8, stream=True, allow_redirects=False)
            if r.status_code in (301, 302, 303, 307, 308):
                url = urljoin(url, r.headers.get("Location", ""))
                r.close()
                continue
            break
        else:
            raise ValueError("This link redirects too many times.")
        if r.status_code != 200:
            raise ValueError(f"The website did not give the image (error {r.status_code}).")
        data = bytearray()
        for chunk in r.iter_content(65536):
            data += chunk
            if len(data) > MAX_BYTES:
                raise ValueError("This image is too large (limit is 8 MB).")
    except requests.exceptions.RequestException:
        raise ValueError("Could not download from this link. Please check it and try again.")
    try:
        Image.open(io.BytesIO(bytes(data))).verify()
    except Exception:
        raise ValueError("This link is a web page, not a direct image. Right-click the image and choose "
                         "'Copy image address', then paste that link here.")
    return bytes(data), (Path(p.path).name or "image_from_link")


def _clear():
    st.session_state.pop("sb_img", None)


def get_image_input():
    """Shows the input widgets and returns a file-like image (or None)."""
    st.markdown(BAR_CSS, unsafe_allow_html=True)
    mode = st.radio("Photo source", ["Search bar", "Use camera"], horizontal=True, key="source")
    if mode == "Use camera":
        return st.camera_input("Take a photo")

    with st.container():
        m = st.chat_input("Paste an image link, press Ctrl+V to paste an image, or drop a photo here...",
                          accept_file=True, file_type=["jpg", "jpeg", "png"], key="searchbar")
    st.caption("Tip: after pasting a link or an image, press Enter. You can also drag a photo from your desktop onto the bar.")

    if m:
        st.session_state.pop("sb_img", None)
        try:
            if m.files:
                f = m.files[0]
                st.session_state["sb_img"] = (f.getvalue(), f.name)
            elif (m.text or "").strip():
                with st.spinner("Downloading image..."):
                    st.session_state["sb_img"] = fetch_image(m.text)
            else:
                st.warning("Please paste a link or an image first.")
        except ValueError as err:
            st.warning(str(err))

    if "sb_img" in st.session_state:
        st.button("Clear and try another photo", on_click=_clear)
        data, name = st.session_state["sb_img"]
        return NamedBytesIO(data, name)      # new object each run, so reading it again always works
    return None
