import streamlit as st
from datetime import datetime
import time

background_info = {
    "name": None,
    "age_index": None,
    "device_index": None,
    "country": None,
} # type: ignore

if "step" not in st.session_state:
    st.session_state.step = 1

if "info" not in st.session_state:
    st.session_state.info = {}

def go_to_step2():
    st.session_state.step = 2

def go_to_step3(name, age_index, device_index, country):
    if not all([name, age_index, device_index, country]):
        st.session_state.error_msg = "Please fill out all required fields before proceeding."
    elif age_index == 'Under 16':
        st.session_state.error_msg = "You must be at least 16 years old to participate in this survey."
    elif device_index == 'Other' and not device_other:
        st.session_state.error_msg = "Please specify your device."
    elif country == 'Other' and not country_other:
        st.session_state.error_msg = "Please specify your country."
    elif age_index == '65+' and not age_value:
        st.session_state.error_msg = "Please specify your age."
    else:
        st.session_state.name = name
        st.session_state.age_index = age_index
        #st.session_state.age_value = age_value
        st.session_state.device_index = device_index
        #st.session_state.device_other = device_other
        st.session_state.country = country
        #st.session_state.country_other = country_other
        st.session_state.step = 3

def go_to_step():
    st.session_state.step += 1

if st.session_state.step == 1:
    st.header("Welcome to the survey home page")
    st.caption("When you press the button below, you'll be presented with two images and tasked with selecting which one you believe to not be AI-generated.")
    st.button("Next", on_click=go_to_step2)

if st.session_state.step == 2:
    st.header("Background Information")
    st.caption("Before you move on to the survey, we want to know a little bit about you.")

    name = st.text_input("Write your name below:", value = st.session_state.info.get("name", ""))
    age_index = st.selectbox("Select your age range:", ['Under 16', '16-24', '25-34', '35-44', '45-54', '55-64', '65+'], index=st.session_state.info.get("age_index", 0))
    if age_index == 'Under 16':
        st.warning("You must be at least 16 years old to participate in this survey.")
    if age_index == '65+':
        age_value = st.number_input("Please specify your age:", min_value=65, value = st.session_state.info.get("age_value", 65))
    device_index = st.selectbox("What device are you taking this survey on?", ['Phone', 'Laptop/Desktop', 'Tablet', 'Other'], index=st.session_state.info.get("device_index", 0))
    if device_index == 'Other':
        device_other = st.text_input("Please specify your device:", value = st.session_state.info.get("device_other", ""))
    country = st.selectbox("What country are you currently residing in?", ['United States', 'Canada', 'Other'], index=st.session_state.info.get("country_index", 0))
    if country == 'Other':
        country_other = st.text_input("Please specify your country:", value = st.session_state.info.get("country_other", ""))
    st.button("Next", key='background_info', on_click=go_to_step3, args=(name, age_index, device_index, country))
    if st.session_state.get("error_msg"):
        st.error(st.session_state.error_msg)
if st.session_state.step == 3:
    st.header("Survey")
    st.subheader("Question 1/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Image 1")
        st.image('https://images.unsplash.com/photo-1793758297619-b6020f26835c?q=80&w=687&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D')
    with col2:
        st.subheader("Image 2")
        st.image('https://images.unsplash.com/photo-1793758297619-b6020f26835c?q=80&w=687&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=NHwxMjA3fDA%3D')
    question = st.radio("Which image do you believe is AI-generated?",['Image 1', 'Image 2'], key='question_1_selection')
    slider = st.select_slider("On a scale from 1 to 5, how confident are you in your answer?", options=[1, 2, 3, 4, 5], key='confidence_1')
    next_button_2 = st.button("Next question", key='question_1_next', on_click=go_to_step)