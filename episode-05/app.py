"""Épisode 5 : l'interface Streamlit.

Lancer : streamlit run app.py
"""
import streamlit as st

from agent_data import agent

st.title("Posez une question à vos données")
question = st.text_input("Votre question")
if question:
    with st.spinner("L'agent cherche…"):
        st.markdown(agent(question))
