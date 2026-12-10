import streamlit as st
from datetime import datetime
import time
from streamlit_image_select import image_select
import random
import gspread

def send_to_google_sheets():
    if st.session_state.get("submitted", False):
        return

    answers = st.session_state.answers
    missing_answers = [
        f"question_{question_number}"
        for question_number in range(1, 21)
        if f"question_{question_number}" not in answers
    ]
    if missing_answers:
        raise ValueError(
            "Cannot submit the survey: missing answers for "
            + ", ".join(missing_answers)
        )

    credentials = dict(st.secrets["gcp_service_account"])
    client = gspread.service_account_from_dict(credentials)
    worksheet = client.open_by_url(
        st.secrets["google_sheets"]["spreadsheet_url"]
    ).sheet1

    row = [
        datetime.now().isoformat(),
        st.session_state.get("name", ""),
        st.session_state.get("age_index", ""),
        st.session_state.get("device_index", ""),
        st.session_state.get("country", ""),
    ]
    headers = ["Timestamp", "Name", "Age range", "Device", "Country"]
    for question_number in range(1, 21):
        question_key = f"question_{question_number}"
        answer = answers[question_key]
        selected_index = answer.get("selected_index")
        selected_option = (
            f"Option {selected_index + 1}" if selected_index is not None else ""
        )
        row.extend(
            [
                selected_option,
                answer.get("confidence", ""),
                answer.get("is_correct", ""),
            ]
        )
        headers.extend(
            [
                f"Q{question_number} choice",
                f"Q{question_number} confidence",
                f"Q{question_number} correct",
            ]
        )

    existing_headers = worksheet.row_values(1)
    if not existing_headers:
        worksheet.append_row(headers)
    elif existing_headers[:len(headers)] != headers:
        raise ValueError(
            "The Google Sheet's first row must contain the expected headers "
            "for respondent details and all 20 questions."
        )

    worksheet.append_row(row)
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

def go_to_previous_step():
    st.session_state.step -= 1

def save_question_answer(question, selected_index, confidence):
    st.session_state.answers[question] = {
        "selected_index": selected_index,
        "is_correct": selected_index == 1,
        "confidence": confidence,
    }
    st.session_state.step += 1

images = [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ec/Oregon_City_School-L1001434.jpg/1920px-Oregon_City_School-L1001434.jpg?utm_source=commons.wikimedia.org&utm_campaign=imageinfo&utm_content=thumbnail',
    'https://upload.wikimedia.org/wikipedia/commons/3/3a/Airport_hall_75p4.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/e/e6/2016_Prowincja_Krabi%2C_Ko_Ngai_%2812%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/4/49/Gro%C3%9Fweikersdorf_H%C3%B6llgraben_9.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/1/1a/Dubbeltjes-ijs_in_de_poel._Locatie%2C_Natuurterrein_De_Famberhorst_03.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/c/c6/Pescadores_en_el_r%C3%ADo_Saig%C3%B3n%2C_Ciudad_Ho_Chi_Minh%2C_Vietnam%2C_2013-08-14%2C_DD_06.JPG?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/7/7b/Brown_Hare444.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/f/f5/WerderHavel_04-2016_img03.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/7/76/GreatEgret_DSC0199.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original',
    'https://upload.wikimedia.org/wikipedia/commons/9/92/Prambanan_temple%2C_Central_Java%2C_Indonesia%2C_20220818_1259_9072.jpg?utm_source=commons.wikimedia.org&utm_campaign=index&utm_content=original'
]

def randomize(list):
    shuffled = random.shuffle(list)
    return list[0]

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
    st.header("Survey")
    st.subheader("Question 1/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{randomize(images)}",
            f"{randomize(images)}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_1_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_1')
    next_button_2 = st.button(
        "Next question",
        key='question_1_next',
        on_click=save_question_answer,
        args=("question_1", img, slider),
    )
if st.session_state.step == 4:
    st.header("Survey")
    st.subheader("Question 2/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
         images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_2_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_2')
    next_button_2 = st.button(
        "Next question",
        key='question_2_next',
        on_click=save_question_answer,
        args=("question_2", img, slider),
    )
if st.session_state.step == 5:
    st.header("Survey")
    st.subheader("Question 3/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
         images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_3_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_3')
    next_button_3 = st.button(
        "Next question",
        key='question_3_next',
        on_click=save_question_answer,
        args=("question_3", img, slider),
    )
if st.session_state.step == 6:
    st.header("Survey")
    st.subheader("Question 4/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_4_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_4')
    next_button_4 = st.button(
        "Next question",
        key='question_4_next',
        on_click=save_question_answer,
        args=("question_4", img, slider),
    )
if st.session_state.step == 7:
    st.header("Survey")
    st.subheader("Question 5/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_5_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_5')
    next_button_5 = st.button(
        "Next question",
        key='question_5_next',
        on_click=save_question_answer,
        args=("question_5", img, slider),
    )
if st.session_state.step == 8:
    st.header("Survey")
    st.subheader("Question 6/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_6_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_6')
    next_button_6 = st.button(
        "Next question",
        key='question_6_next',
        on_click=save_question_answer,
        args=("question_6", img, slider),
    )
if st.session_state.step == 9:
    st.header("Survey")
    st.subheader("Question 7/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_7_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_7')
    next_button_7 = st.button(
        "Next question",
        key='question_7_next',
        on_click=save_question_answer,
        args=("question_7", img, slider),
    )
if st.session_state.step == 10:
    st.header("Survey")
    st.subheader("Question 8/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_8_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_8')
    next_button_8 = st.button(
        "Next question",
        key='question_8_next',
        on_click=save_question_answer,
        args=("question_8", img, slider),
    )
if st.session_state.step == 11:
    st.header("Survey")
    st.subheader("Question 9/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_9_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_9')
    next_button_9 = st.button(
        "Next question",
        key='question_9_next',
        on_click=save_question_answer,
        args=("question_9", img, slider),
    )
if st.session_state.step == 12:
    st.header("Survey")
    st.subheader("Question 10/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_10_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_10')
    next_button_10 = st.button(
        "Next question",
        key='question_10_next',
        on_click=save_question_answer,
        args=("question_10", img, slider),
    )
if st.session_state.step == 13:
    st.header("Survey")
    st.subheader("Question 11/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_11_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_11')
    next_button_11 = st.button(
        "Next question",
        key='question_11_next',
        on_click=save_question_answer,
        args=("question_11", img, slider),
    )
if st.session_state.step == 14:
    st.header("Survey")
    st.subheader("Question 12/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_12_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_12')
    next_button_12 = st.button(
        "Next question",
        key='question_12_next',
        on_click=save_question_answer,
        args=("question_12", img, slider),
    )
if st.session_state.step == 15:
    st.header("Survey")
    st.subheader("Question 13/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_13_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_13')
    next_button_13 = st.button(
        "Next question",
        key='question_13_next',
        on_click=save_question_answer,
        args=("question_13", img, slider),
    )
if st.session_state.step == 16:
    st.header("Survey")
    st.subheader("Question 14/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_14_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_14')
    next_button_14 = st.button(
        "Next question",
        key='question_14_next',
        on_click=save_question_answer,
        args=("question_14", img, slider),
    )
if st.session_state.step == 17:
    st.header("Survey")
    st.subheader("Question 15/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_15_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_15')
    next_button_15 = st.button(
        "Next question",
        key='question_15_next',
        on_click=save_question_answer,
        args=("question_15", img, slider),
    )
if st.session_state.step == 18:
    st.header("Survey")
    st.subheader("Question 16/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_16_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_16')
    next_button_16 = st.button(
        "Next question",
        key='question_16_next',
        on_click=save_question_answer,
        args=("question_16", img, slider),
    )
if st.session_state.step == 19:
    st.header("Survey")
    st.subheader("Question 17/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_17_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_17')
    next_button_17 = st.button(
        "Next question",
        key='question_17_next',
        on_click=save_question_answer,
        args=("question_17", img, slider),
    )
if st.session_state.step == 20:
    st.header("Survey")
    st.subheader("Question 18/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_18_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_18')
    next_button_18 = st.button(
        "Next question",
        key='question_18_next',
        on_click=save_question_answer,
        args=("question_18", img, slider),
    )
if st.session_state.step == 21:
    st.header("Survey")
    st.subheader("Question 19/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_19_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_19')
    next_button_19 = st.button(
        "Next question",
        key='question_19_next',
        on_click=save_question_answer,
        args=("question_19", img, slider),
    )
if st.session_state.step == 22:
    st.header("Survey")
    st.subheader("Question 20/20")
    st.caption("You are presented with two images. Please select which one you believe is AI-generated.")
    img = image_select(
        label="Select an image",
        images=[
            f"{random.sample(images, 2)[0]}",
            f"{random.sample(images, 2)[1]}"
        ],
        captions=["Option 1", "Option 2"],
        return_value="index",
        key="question_20_image",
    )
    slider = st.select_slider("How confident are you in your answer?", options=["Not confident", "Somewhat not confident", "Neutral", "Somewhat confident", "Very confident"], key='confidence_20')
    next_button_20 = st.button(
        "Next question",
        key='question_20_next',
        on_click=save_question_answer,
        args=("question_20", img, slider),
    )
if st.session_state.step == 23:
    st.header("Submit your response")

    if st.session_state.get("submitted", False):
        st.success("Your response was saved.")
    elif st.button("Send response to Google Sheets"):
        send_to_google_sheets()
        st.success("Your response was saved.")