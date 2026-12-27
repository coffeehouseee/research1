import streamlit as st
from datetime import datetime
import time
import random
import requests
from pathlib import Path

QUESTION_COUNT = 20
FORMSPREE_ENDPOINT = "https://formspree.io/f/xbgyqqza"

def send_to_formspree():
    if st.session_state.get("submitted", False):
        return

    answers = st.session_state.answers
    missing_answers = [
        f"question_{question_number}"
        for question_number in range(1, QUESTION_COUNT + 1)
        if f"question_{question_number}" not in answers
    ]
    if missing_answers:
        raise ValueError(
            "Cannot submit the survey: missing answers for "
            + ", ".join(missing_answers)
        )

    payload = {
        "_subject": "New survey response",
        "timestamp": datetime.now().isoformat(),
        "name": st.session_state.get("name", ""),
        "age_range": st.session_state.get("age_index", ""),
        "device": st.session_state.get("device_index", ""),
        "country": st.session_state.get("country", ""),
    }
    for question_number in range(1, QUESTION_COUNT + 1):
        question_key = f"question_{question_number}"
        answer = answers[question_key]
        selected_index = answer.get("selected_index")
        selected_option = (
            f"Option {selected_index + 1}" if selected_index is not None else ""
        )
        payload[f"q{question_number}_choice"] = selected_option
        payload[f"q{question_number}_confidence"] = answer.get("confidence", "")
        payload[f"q{question_number}_correct"] = answer.get("is_correct", "")

    response = requests.post(
        FORMSPREE_ENDPOINT,
        json=payload,
        headers={"Accept": "application/json"},
        timeout=30,
    )
    response.raise_for_status()
    st.session_state.submitted = True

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

if "answers" not in st.session_state:
    st.session_state.answers = {}

def go_to_step2():
    st.session_state.step = 2

def initialize_question_order():
    st.session_state.question_order = list(range(1, QUESTION_COUNT + 1))
    random.shuffle(st.session_state.question_order)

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
        initialize_question_order()
        st.session_state.step = 3

def go_to_step():
    st.session_state.step += 1

def go_to_previous_step():
    st.session_state.step -= 1

if st.session_state.step >= 3 and "question_order" not in st.session_state:
    initialize_question_order()

def save_question_answer(question):
    image_key = f"{question}_image"
    confidence_key = f"confidence_{question.removeprefix('question_')}"
    selected_option = st.session_state.get(image_key)
    selected_index = (
        int(selected_option.removeprefix("Option ")) - 1
        if selected_option in ("Option 1", "Option 2")
        else None
    )
    confidence = st.session_state.get(confidence_key)
    options = st.session_state.get(f"{question}_options", [])
    selected_url = (
        options[selected_index]
        if selected_index is not None and 0 <= selected_index < len(options)
        else None
    )

    question_number = int(question.removeprefix("question_"))
    correct_url = QUESTION_PAIRS[question_number - 1][0]

    st.session_state.answers[question] = {
        "selected_index": selected_index,
        "is_correct": selected_url == correct_url,
        "confidence": confidence,
    }
    if len(st.session_state.answers) >= QUESTION_COUNT:
        st.session_state.step = 23
    else:
        st.session_state.step += 1

real_images = [
    'https://upload.wikimedia.org/wikipedia/commons/4/44/Official_portrait_of_Fred_Thomas_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/8/8d/Official_portrait_of_Emma_Hardy_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/3/37/Official_portrait_of_Graham_Leadbitter_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/d/d7/Official_portrait_of_Hamish_Falconer_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/b/b5/Official_portrait_of_Hannah_Spencer_MP_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/2/27/Official_portrait_of_John_Slinger_MP_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/9/9b/Official_portrait_of_Jonathan_Hinder_MP_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/8/8a/Official_portrait_of_Kenneth_Stevenson_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/3/32/Official_portrait_of_Kirsty_McNeill_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/2/27/Official_portrait_of_Lara_Bird_MP_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/6/66/Official_portrait_of_Lauren_Edwards_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/2/2d/Official_portrait_of_Lilian_Greenwood_MP%2C_2026_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/e/e0/Official_portrait_of_Lord_Altrincham_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/f/f2/Official_portrait_of_Lord_Babudu_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/f/fc/Official_portrait_of_Lord_Barber_of_Chittlehampton_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/0/0a/Official_portrait_of_Lord_Barrow_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/2/2c/Official_portrait_of_Lord_Blackwater_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/4/45/Official_portrait_of_Lord_Borwick_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/9/94/Official_portrait_of_Lord_Callanan_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/7/73/Official_portrait_of_Lord_Case_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/2/2d/Official_portrait_of_Lord_Collins_of_Highbury_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/b/b0/Official_portrait_of_Lord_Dixon_of_Jericho_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/2/2a/Official_portrait_of_Lord_Docherty_of_Milngavie_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/9/93/Official_portrait_of_Lord_Doyle_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/3/39/Official_portrait_of_Lord_Duvall_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/4/4f/Official_portrait_of_Lord_Forbes_of_Newcastle_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/5/51/Official_portrait_of_Lord_Goddard_of_Stockport_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/a/a5/Official_portrait_of_Lord_Harries_of_Pentregarth_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/6/66/Official_portrait_of_Lord_Harrington_of_Watford_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/8/8c/Official_portrait_of_Lord_Harris_of_Haringey_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/0/00/Official_portrait_of_Lord_John_of_Southwark_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/d/d1/Official_portrait_of_Lord_Jordan_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/f/fa/Official_portrait_of_Lord_Khan_of_Tooting_crop_2_%28cropped%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/c/cb/Official_portrait_of_Lord_Leveson_of_Liverpool_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/a/a6/Official_portrait_of_Lord_Macintosh_of_Eastwood_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/5/52/Official_portrait_of_Lord_Marks_of_Hale_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/2/2b/Official_portrait_of_Lord_McCobb_crop_2.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/1/15/Official_portrait_of_Lord_McDonald_of_Salford_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/5/54/Official_portrait_of_Lord_Morrow_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=1',
    'https://upload.wikimedia.org/wikipedia/commons/3/30/Official_portrait_of_Lord_Mountevans_crop_2%2C_2026.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=1'
]

AI_IMAGES_DIR = Path(__file__).resolve().parent / "ai-images"
ai_images = [
    str(AI_IMAGES_DIR / "1. Fred Thomas.png"),
    str(AI_IMAGES_DIR / "2. Emma Hardy.png"),
    str(AI_IMAGES_DIR / "3. Graham Leadbitter.png"),
    str(AI_IMAGES_DIR / "4. Hamish Falconer.png"),
    str(AI_IMAGES_DIR / "5. Hannah Spencer.png"),
    str(AI_IMAGES_DIR / "6. Jonathan Hinder.png"),
    str(AI_IMAGES_DIR / "7. Kenneth Stevenson.png"),
    str(AI_IMAGES_DIR / "8. Kristy McNeill.png"),
    str(AI_IMAGES_DIR / "9. Lara Bird.png"),
    str(AI_IMAGES_DIR / "10. Lauren Edwards.png"),
    str(AI_IMAGES_DIR / "11. Lilian Greenwood.png"),
    str(AI_IMAGES_DIR / "12. Lord Altrincham.png"),
    str(AI_IMAGES_DIR / "13. Lord Babudu.png"),
    str(AI_IMAGES_DIR / "14. Lord Barber of Chittlehampton.png"),
    str(AI_IMAGES_DIR / "15. Lord Barrow.png"),
    str(AI_IMAGES_DIR / "16. Lord Blackwater.png"),
    str(AI_IMAGES_DIR / "17. Lord Borwick.png"),
    str(AI_IMAGES_DIR / "18. Lord Callanan.png"),
    str(AI_IMAGES_DIR / "19. Lord Case.png"),
    str(AI_IMAGES_DIR / "20. Lord Collins of Highbury.png"),
]

REAL_IMAGE_INDICES = [0, 1, 2, 3, 4, 6, 7, 8, 9, 10,
                      11, 12, 13, 14, 15, 16, 17, 18, 19, 20]

QUESTION_PAIRS = [
    (real_images[real_index], ai_images[ai_index])
    for ai_index, real_index in enumerate(REAL_IMAGE_INDICES)
]

def get_question_options(question):
    state_key = f"{question}_options"
    if state_key not in st.session_state:
        question_number = int(question.removeprefix("question_"))
        options = list(QUESTION_PAIRS[question_number - 1])
        random.shuffle(options)
        st.session_state[state_key] = options
    return st.session_state[state_key]

def render_question_images(question):
    options = get_question_options(question)
    left_column, right_column = st.columns(2)

    with left_column:
        st.image(
            options[0],
            caption="Option 1",
            alt="Option 1 image",
            width="stretch",
        )

    with right_column:
        st.image(
            options[1],
            caption="Option 2",
            alt="Option 2 image",
            width="stretch",
        )

    st.pills(
        "Which image is AI-generated?",
        options=["Option 1", "Option 2"],
        selection_mode="single",
        key=f"{question}_image",
    )

if st.session_state.step == 1:
    st.header("Welcome to the survey home page")
    st.caption("This survey was created with the intention to gather information regarding whether certain demographics' skills at detecting AI-generated media are inflated or deflated based on age, device, quality of the model, or other factors. Your data will not be used in any other context.")
    st.caption("When you press the button below, you will be redirected to a page that requires you to list some information about yourself. Anyone under the age of 16 will not be permitted to take this survey. Afterwards, you will be redirected to the main survey of this website, where you will be tasked with identifying the AI-generated media among the two images presented.")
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
    question_number = st.session_state.question_order[0]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 1/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_2 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 4:
    question_number = st.session_state.question_order[1]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 2/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_2 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 5:
    question_number = st.session_state.question_order[2]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 3/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_3 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 6:
    question_number = st.session_state.question_order[3]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 4/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_4 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 7:
    question_number = st.session_state.question_order[4]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 5/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_5 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 8:
    question_number = st.session_state.question_order[5]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 6/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_6 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 9:
    question_number = st.session_state.question_order[6]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 7/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_7 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 10:
    question_number = st.session_state.question_order[7]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 8/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_8 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 11:
    question_number = st.session_state.question_order[8]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 9/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_9 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 12:
    question_number = st.session_state.question_order[9]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 10/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_10 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 13:
    question_number = st.session_state.question_order[10]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 11/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_11 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 14:
    question_number = st.session_state.question_order[11]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 12/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_12 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 15:
    question_number = st.session_state.question_order[12]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 13/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_13 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 16:
    question_number = st.session_state.question_order[13]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 14/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_14 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 17:
    question_number = st.session_state.question_order[14]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 15/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_15 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 18:
    question_number = st.session_state.question_order[15]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 16/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_16 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 19:
    question_number = st.session_state.question_order[16]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 17/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_17 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 20:
    question_number = st.session_state.question_order[17]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 18/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_18 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 21:
    question_number = st.session_state.question_order[18]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 19/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_19 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 22:
    question_number = st.session_state.question_order[19]
    question = f"question_{question_number}"
    st.header("Survey")
    st.subheader("Question 20/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    render_question_images(question)
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key=f"confidence_{question_number}")
    next_button_20 = st.button(
        "Next question",
        key=f"{question}_next",
        on_click=save_question_answer,
        args=(question,),
    )
if st.session_state.step == 23:
    st.header("Submit your response")

    if st.session_state.get("submitted", False):
        st.success("Your response was saved.")
    elif st.button("Submit response"):
        send_to_formspree()
        st.success("Your response was saved.")