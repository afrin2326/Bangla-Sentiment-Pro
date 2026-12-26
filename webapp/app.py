
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import sys
import os
import hashlib
import tempfile
import traceback

# =========================================================
# 1. FFMPEG PATH CONFIGURATION
# =========================================================

ffmpeg_bin = (
    r"C:\Users\88017\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg.Shared_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build-shared\bin"
)

if os.path.isdir(ffmpeg_bin):
    os.environ["PATH"] = (
        ffmpeg_bin + os.pathsep + os.environ.get("PATH", "")
    )

import whisper


# =========================================================
# 2. PROJECT PATH CONFIGURATION
# =========================================================

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)

if parent_dir not in sys.path:
    sys.path.append(parent_dir)

try:
    from src.utils.helpers import get_analytics_data
except ImportError:
    get_analytics_data = None


# =========================================================
# 3. WHISPER SPEECH-TO-TEXT
# =========================================================

@st.cache_resource(show_spinner=False)
def load_whisper_model():
    return whisper.load_model("base")


def transcribe_bangla_audio(audio_bytes):

    if not audio_bytes:
        raise ValueError("Audio data is empty.")

    audio_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as temp_audio:

            temp_audio.write(audio_bytes)
            audio_path = temp_audio.name

        model = load_whisper_model()

        result = model.transcribe(
            audio_path,
            language="bn",
            task="transcribe",
            temperature=0,
            beam_size=5,
            condition_on_previous_text=False,
            fp16=False,
            verbose=False
        )

        recognized_text = result.get("text", "").strip()

        print("\n========== WHISPER RESULT ==========")
        print("Detected Language:", result.get("language"))
        print("Recognized Text:", recognized_text)
        print("====================================\n")

        return recognized_text

    finally:
        if audio_path and os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except OSError:
                pass


# =========================================================
# 4. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Bangla Sentiment Pro",
    page_icon="🇧🇩",
    layout="wide"
)


# =========================================================
# 5. PROFESSIONAL CUSTOM CSS
# =========================================================

st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background-color: #ffffff;
    border-right: 1px solid #e8ebf0;
}

.stTextArea textarea {
    border-radius: 12px;
    border: 1px solid #dce1e8;
}

.stTextInput input {
    border-radius: 10px;
}

.stButton > button {
    background: linear-gradient(45deg, #FF4B2B, #FF416C);
    color: white;
    border-radius: 12px;
    min-height: 45px;
    font-weight: 600;
    border: none;
    transition: 0.2s;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 15px rgba(255,75,43,0.18);
}

.stat-card {
    padding: 22px;
    border-radius: 14px;
    background: white;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
    text-align: center;
    margin-bottom: 12px;
    border: 1px solid #edf0f4;
    border-top: 4px solid #FF4B2B;
}

.assistant-header {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #e8ebf0;
    margin-bottom: 20px;
}

.assistant-description {
    color: #64748b;
    font-size: 14px;
}

.stChatMessage {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 6. SESSION STATE
# =========================================================

defaults = {
    "customer_chat_history": [],
    "owner_chat_history": [],
    "owner_authenticated": False,
    "owner_username": None,
    "owner_password": None,
    "active_view": "Customer Dashboard",
    "customer_last_audio_hash": None
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# Preserve old Customer chat history

if (
    not st.session_state.customer_chat_history
    and st.session_state.get("grocery_chat_history")
):

    st.session_state.customer_chat_history = (
        st.session_state.grocery_chat_history
    )


# =========================================================
# 7. API CONFIGURATION
# =========================================================

with st.sidebar:

    st.image(
        "https://img.icons8.com/clouds/200/analytics.png",
        width=110
    )

    st.title("Business Suite")

    st.caption("AI-Powered Business Intelligence")

    st.divider()

    api_url = st.text_input(
        "API Endpoint",
        value="http://localhost:8000/predict"
    )


api_base_url = api_url.rsplit("/", 1)[0]

customer_chat_api_url = api_base_url + "/chat"
customer_feedback_api_url = api_base_url + "/feedback"

owner_login_api_url = api_base_url + "/owner-login"
owner_chat_api_url = api_base_url + "/owner-chat"

owner_feedback_api_url = api_base_url + "/owner-feedback"

owner_feedback_analyze_api_url = (
    api_base_url + "/owner-feedback/analyze"
)


# =========================================================
# 8. DASHBOARD NAVIGATION
# =========================================================

if st.session_state.owner_authenticated:

    available_views = [
        "Customer Dashboard",
        "Owner Dashboard"
    ]

else:

    available_views = [
        "Customer Dashboard",
        "Owner Login"
    ]


if st.session_state.active_view not in available_views:

    st.session_state.active_view = "Customer Dashboard"


with st.sidebar:

    selected_view = st.radio(
        "SELECT DASHBOARD",
        available_views,
        index=available_views.index(
            st.session_state.active_view
        )
    )

    st.session_state.active_view = selected_view

    st.divider()

    if selected_view == "Customer Dashboard":

        st.caption(
            "Customer Support | RAG + ChromaDB + Qwen"
        )

        if st.button(
            "Clear Customer Chat",
            use_container_width=True
        ):

            st.session_state.customer_chat_history = []
            st.session_state.customer_last_audio_hash = None

            st.rerun()

    elif selected_view == "Owner Login":

        st.caption("Secure Owner Access")

    elif selected_view == "Owner Dashboard":

        st.success("Owner authenticated")

        if st.button(
            "Logout",
            use_container_width=True
        ):

            st.session_state.owner_authenticated = False
            st.session_state.owner_username = None
            st.session_state.owner_password = None
            st.session_state.owner_chat_history = []

            st.session_state.active_view = "Customer Dashboard"

            st.rerun()

        st.divider()

        st.caption("OWNER MODULES")

        owner_mode = st.selectbox(
            "Select Module",
            [
                "Real-time Analysis",
                "Bulk Upload (Excel)",
                "Customer Feedback Management",
                "Business Insights",
                "Owner AI Assistant"
            ]
        )

        if owner_mode == "Owner AI Assistant":

            if st.button(
                "Clear Owner Chat",
                use_container_width=True
            ):

                st.session_state.owner_chat_history = []

                st.rerun()


# =========================================================
# 9. MAIN APPLICATION HEADER
# =========================================================

st.title("🇧🇩 Bangla Sentiment Pro")

st.caption(
    "Intelligent Sentiment Analysis, Customer Support "
    "and Grocery Business Assistance"
)

st.markdown("---")


# =========================================================
# 10. OWNER LOGIN
# =========================================================

if st.session_state.active_view == "Owner Login":

    st.markdown("## 🔐 Owner Login")

    st.write(
        "Sign in to access your grocery business dashboard."
    )

    with st.form("owner_login_form"):

        username = st.text_input(
            "Username",
            placeholder="Enter your owner username"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password"
        )

        login_submitted = st.form_submit_button(
            "Login to Owner Dashboard",
            use_container_width=True
        )

    if login_submitted:

        if not username.strip() or not password:

            st.warning(
                "Please enter both username and password."
            )

        else:

            try:

                with st.spinner(
                    "Verifying owner credentials..."
                ):

                    response = requests.post(
                        owner_login_api_url,
                        auth=(username, password),
                        timeout=15
                    )

                if response.status_code == 200:

                    st.session_state.owner_authenticated = True
                    st.session_state.owner_username = username
                    st.session_state.owner_password = password

                    st.session_state.active_view = "Owner Dashboard"

                    st.success("Login successful!")

                    st.rerun()

                elif response.status_code == 401:

                    st.error(
                        "Invalid username or password."
                    )

                else:

                    st.error(
                        f"Login failed: HTTP {response.status_code}"
                    )

            except requests.exceptions.RequestException:

                st.error(
                    "Cannot connect to the backend. "
                    "Please make sure FastAPI is running."
                )


# =========================================================
# 11. CUSTOMER DASHBOARD
# =========================================================

elif st.session_state.active_view == "Customer Dashboard":

    st.markdown(
        """
        <div class="assistant-header">
            <h3>🛒 Customer AI Assistant</h3>
            <p class="assistant-description">
                Ask questions about grocery products, store policies,
                delivery, payment and other store information.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info(
        "Powered by Retrieval-Augmented Generation "
        "(RAG), ChromaDB and Qwen."
    )

    # -----------------------------------------------------
    # CUSTOMER VOICE INPUT
    # -----------------------------------------------------

    st.markdown("### 🎙️ Ask Using Your Voice")

    audio_file = st.audio_input(
        "Record your question in Bangla",
        sample_rate=16000,
        key="customer_voice_input"
    )

    if audio_file is not None:

        audio_bytes = audio_file.getvalue()

        audio_hash = hashlib.sha256(
            audio_bytes
        ).hexdigest()

        if audio_hash != st.session_state.customer_last_audio_hash:

            st.session_state.customer_last_audio_hash = audio_hash

            try:

                with st.spinner(
                    "🎧 Converting your voice to text..."
                ):

                    transcribed_text = transcribe_bangla_audio(
                        audio_bytes
                    )

                if not transcribed_text:

                    st.warning(
                        "কোনো কথা শনাক্ত করা যায়নি। "
                        "আবার চেষ্টা করুন।"
                    )

                else:

                    st.success(
                        "Voice transcription completed!"
                    )

                    st.info(
                        f"Recognized Text: {transcribed_text}"
                    )

                    st.session_state.customer_chat_history.append({
                        "role": "user",
                        "content": transcribed_text
                    })

                    with st.spinner(
                        "🤖 Searching grocery knowledge..."
                    ):

                        response = requests.post(
                            customer_chat_api_url,
                            json={"message": transcribed_text},
                            timeout=240
                        )

                        response.raise_for_status()

                        result = response.json()

                        answer = result.get(
                            "answer",
                            "Sorry, I could not generate an answer."
                        )

                        sources = result.get("sources", [])

                    st.session_state.customer_chat_history.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                    st.rerun()

            except requests.exceptions.RequestException as e:

                st.error(
                    f"Chat API error: {e}"
                )

            except Exception as e:

                print("\n========== VOICE PROCESSING ERROR ==========")
                traceback.print_exc()
                print("============================================\n")

                st.error(
                    f"Voice processing error: {e}"
                )


    st.divider()

    # -----------------------------------------------------
    # CUSTOMER CHAT HISTORY
    # -----------------------------------------------------

    for message in st.session_state.customer_chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                with st.expander("📚 Knowledge Sources"):

                    for source in message["sources"]:

                        st.write(
                            f"• {source.get('source', 'Unknown source')} | "
                            f"{source.get('section', 'Unknown section')}"
                        )


    # -----------------------------------------------------
    # CUSTOMER TEXT INPUT
    # -----------------------------------------------------

    user_message = st.chat_input(
        "Ask your grocery-related question...",
        key="customer_chat_input"
    )

    if user_message:

        st.session_state.customer_chat_history.append({
            "role": "user",
            "content": user_message
        })

        with st.chat_message("user"):

            st.markdown(user_message)

        with st.chat_message("assistant"):

            with st.spinner(
                "🤖 Searching grocery knowledge..."
            ):

                try:

                    response = requests.post(
                        customer_chat_api_url,
                        json={"message": user_message},
                        timeout=240
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result.get(
                        "answer",
                        "Sorry, I could not generate an answer."
                    )

                    sources = result.get("sources", [])

                    st.markdown(answer)

                    if sources:

                        with st.expander("📚 Knowledge Sources"):

                            for source in sources:

                                st.write(
                                    f"• {source.get('source', 'Unknown source')} | "
                                    f"{source.get('section', 'Unknown section')}"
                                )

                    st.session_state.customer_chat_history.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except requests.exceptions.Timeout:

                    error_message = (
                        "The AI assistant took too long to respond. "
                        "Please try again."
                    )

                    st.error(error_message)

                    st.session_state.customer_chat_history.append({
                        "role": "assistant",
                        "content": error_message
                    })

                except requests.exceptions.ConnectionError:

                    error_message = (
                        "Cannot connect to the backend. "
                        "Please make sure FastAPI is running."
                    )

                    st.error(error_message)

                    st.session_state.customer_chat_history.append({
                        "role": "assistant",
                        "content": error_message
                    })

                except requests.exceptions.RequestException as e:

                    error_message = f"API request failed: {e}"

                    st.error(error_message)

                    st.session_state.customer_chat_history.append({
                        "role": "assistant",
                        "content": error_message
                    })

                except Exception as e:

                    error_message = (
                        f"An unexpected error occurred: {e}"
                    )

                    st.error(error_message)

                    st.session_state.customer_chat_history.append({
                        "role": "assistant",
                        "content": error_message
                    })


    # -----------------------------------------------------
    # CUSTOMER FEEDBACK SUBMISSION
    # -----------------------------------------------------

    st.divider()

    st.markdown("### 💬 Share Your Feedback")

    st.write(
        "Please drop your comment here. Your feedback helps us "
        "improve our products and customer service."
    )

    with st.form(
        "customer_feedback_form",
        clear_on_submit=True
    ):

        customer_feedback = st.text_area(
            "Your comment / আপনার মতামত",
            height=130,
            placeholder=(
                "Share your experience with our grocery shop... "
                "/ আপনার অভিজ্ঞতা লিখুন..."
            ),
            max_chars=3000
        )

        feedback_submitted = st.form_submit_button(
            "Submit Feedback",
            use_container_width=True
        )

    if feedback_submitted:

        if (
            not customer_feedback
            or not customer_feedback.strip()
        ):

            st.warning(
                "Please write your feedback before submitting."
            )

        else:

            try:

                with st.spinner("Submitting your feedback..."):

                    feedback_response = requests.post(
                        customer_feedback_api_url,
                        json={
                            "feedback_text": customer_feedback.strip()
                        },
                        timeout=30
                    )

                feedback_response.raise_for_status()

                feedback_result = feedback_response.json()

                if feedback_result.get("success"):

                    st.success(
                        "Thank you! Your feedback has been submitted successfully. "
                        "ধন্যবাদ! আপনার মতামত সফলভাবে জমা হয়েছে।"
                    )

                else:

                    st.error(
                        feedback_result.get(
                            "message",
                            "Could not submit your feedback. Please try again."
                        )
                    )

            except requests.exceptions.Timeout:

                st.error(
                    "The server took too long to respond. Please try again."
                )

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to the backend. "
                    "Please make sure FastAPI is running."
                )

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Feedback submission failed: {error}"
                )

            except ValueError:

                st.error(
                    "The server returned an invalid response."
                )


# =========================================================
# 12. OWNER DASHBOARD
# =========================================================

elif st.session_state.active_view == "Owner Dashboard":

    if not st.session_state.owner_authenticated:

        st.error(
            "Please login to access the Owner Dashboard."
        )

        st.session_state.active_view = "Owner Login"

        st.stop()


    # -----------------------------------------------------
    # OWNER DASHBOARD HEADER
    # -----------------------------------------------------

    st.markdown("## 🏪 Owner Dashboard")

    st.caption(
        "Manage your grocery business with AI-powered insights."
    )

    st.markdown("---")


    # -----------------------------------------------------
    # FEATURE 1: REAL-TIME ANALYSIS
    # -----------------------------------------------------

    if owner_mode == "Real-time Analysis":

        col1, col2 = st.columns([1.5, 1])

        with col1:

            st.markdown("### 📝 Input Analysis")

            user_input = st.text_area(
                "Paste your Bengali text here:",
                height=200,
                placeholder="আপনার টেক্সট এখানে লিখুন..."
            )

            if st.button("RUN INTELLIGENCE"):

                if not user_input.strip():

                    st.warning(
                        "Please enter some text first!"
                    )

                else:

                    with st.spinner("AI is processing..."):

                        try:

                            response = requests.post(
                                api_url,
                                json={"text": user_input},
                                timeout=60
                            )

                            if response.status_code == 200:

                                data = response.json()

                                if "sentiment" not in data:

                                    st.error(
                                        data.get(
                                            "error",
                                            "Prediction failed."
                                        )
                                    )

                                else:

                                    st.markdown(
                                        "### 🎯 Prediction Results"
                                    )

                                    res_col1, res_col2 = st.columns(2)

                                    with res_col1:

                                        st.markdown(
                                            f"""
                                            <div class='stat-card'>
                                                <h4>Sentiment</h4>
                                                <h2 style='color:#FF4B2B'>
                                                    {data['sentiment']}
                                                </h2>
                                            </div>
                                            """,
                                            unsafe_allow_html=True
                                        )

                                    with res_col2:

                                        st.markdown(
                                            f"""
                                            <div class='stat-card'>
                                                <h4>Emotion</h4>
                                                <h2 style='color:#1D4ED8'>
                                                    {data['emotion']}
                                                </h2>
                                            </div>
                                            """,
                                            unsafe_allow_html=True
                                        )

                                    st.markdown(
                                        "### 📊 Confidence Analysis"
                                    )

                                    chart_data = pd.DataFrame({
                                        "Metric": [
                                            "Sentiment Score",
                                            "Emotion Score",
                                            "Text Clarity"
                                        ],
                                        "Value": [95, 88, 82]
                                    })

                                    fig = px.bar(
                                        chart_data,
                                        x="Metric",
                                        y="Value",
                                        color="Metric",
                                        range_y=[0, 100],
                                        template="plotly_white"
                                    )

                                    st.plotly_chart(
                                        fig,
                                        use_container_width=True
                                    )

                            else:

                                st.error(
                                    f"API Error: {response.status_code}"
                                )

                        except requests.exceptions.RequestException as e:

                            st.error(
                                f"Backend connection failed: {e}"
                            )

        with col2:

            st.markdown("### 📚 Key Insights")

            st.success("✅ BanglaBERT Core")
            st.success("✅ Dual-Head Intelligence")

            st.info(
                "This system analyzes Bangla expressions, "
                "sentiment and emotions."
            )

            st.image(
                "https://img.icons8.com/clouds/200/brainstormskilling.png"
            )


    # -----------------------------------------------------
    # FEATURE 2: BULK EXCEL PROCESSING
    # -----------------------------------------------------

    elif owner_mode == "Bulk Upload (Excel)":

        st.markdown(
            "### 📂 Grocery Customer Review Analysis"
        )

        st.write(
            "Upload an Excel file (.xlsx) containing customer reviews. "
            "Each valid review will be analyzed using BanglaBERT."
        )

        st.info(
            "Recommended Excel columns: Customer ID and Review. "
            "The Review column will be used for sentiment and emotion analysis."
        )

        uploaded_file = st.file_uploader(
            "Upload Customer Reviews (.xlsx)",
            type=["xlsx"],
            key="customer_reviews_upload"
        )

        if uploaded_file:

            try:

                df = pd.read_excel(uploaded_file)

                if df.empty:

                    st.warning(
                        "The uploaded Excel file is empty."
                    )

                else:

                    review_column = next(
                        (
                            column for column in df.columns
                            if str(column).strip().lower() == "review"
                        ),
                        None
                    )

                    if review_column is None and len(df.columns) == 1:

                        review_column = df.columns[0]

                    st.markdown("#### Excel Data Preview")

                    st.dataframe(
                        df.head(),
                        use_container_width=True
                    )

                    if review_column is None:

                        st.error(
                            "Could not find a 'Review' column. "
                            "Please add a column named Review to your Excel file."
                        )

                    else:

                        st.caption(
                            f"Review column selected: {review_column}"
                        )

                        if st.button(
                            "PROCESS ALL REVIEWS",
                            use_container_width=True
                        ):

                            results = []

                            total_rows = len(df)

                            successful = 0
                            skipped = 0
                            failed = 0

                            progress_bar = st.progress(0)
                            status_text = st.empty()

                            customer_id_column = next(
                                (
                                    column for column in df.columns
                                    if str(column).strip().lower()
                                    == "customer id"
                                ),
                                None
                            )

                            for row_number, (_, row) in enumerate(
                                df.iterrows(),
                                start=1
                            ):

                                raw_review = row[review_column]

                                if (
                                    pd.isna(raw_review)
                                    or not str(raw_review).strip()
                                ):

                                    skipped += 1

                                    result = {
                                        "Original Text": "",
                                        "Sentiment": "Skipped",
                                        "Emotion": "Skipped",
                                        "Status": "Empty review"
                                    }

                                else:

                                    review_text = str(
                                        raw_review
                                    ).strip()

                                    result = {
                                        "Original Text": review_text,
                                        "Sentiment": "Error",
                                        "Emotion": "Error",
                                        "Status": "Analysis failed"
                                    }

                                    if customer_id_column is not None:

                                        result["Customer ID"] = (
                                            row[customer_id_column]
                                        )

                                    try:

                                        response = requests.post(
                                            api_url,
                                            json={"text": review_text},
                                            timeout=60
                                        )

                                        response.raise_for_status()

                                        prediction = response.json()

                                        if (
                                            prediction.get("sentiment")
                                            and prediction.get("emotion")
                                        ):

                                            result.update({
                                                "Sentiment": prediction["sentiment"],
                                                "Emotion": prediction["emotion"],
                                                "Status": "Analyzed"
                                            })

                                            successful += 1

                                        else:

                                            result["Status"] = prediction.get(
                                                "error",
                                                "Prediction response was incomplete"
                                            )

                                            failed += 1

                                    except requests.exceptions.RequestException as error:

                                        result["Status"] = (
                                            f"API request failed: {error}"
                                        )

                                        failed += 1

                                    except ValueError:

                                        result["Status"] = (
                                            "Invalid API response"
                                        )

                                        failed += 1

                                results.append(result)

                                progress_bar.progress(
                                    row_number / total_rows
                                )

                                status_text.text(
                                    f"Processing: {row_number} / {total_rows}"
                                )

                            result_df = pd.DataFrame(results)

                            st.markdown(
                                "### ✅ Processing Complete"
                            )

                            metric1, metric2, metric3 = st.columns(3)

                            metric1.metric(
                                "Successfully Analyzed",
                                successful
                            )

                            metric2.metric(
                                "Skipped",
                                skipped
                            )

                            metric3.metric(
                                "Failed",
                                failed
                            )

                            st.dataframe(
                                result_df,
                                use_container_width=True
                            )

                            st.caption(
                                "Successful reviews were sent to the existing "
                                "/predict API. That API calls save_to_db() to "
                                "store predictions in the predictions table."
                            )

                            st.download_button(
                                label="📥 Download Results as CSV",
                                data=result_df.to_csv(
                                    index=False
                                ).encode("utf-8-sig"),
                                file_name="grocery_customer_review_results.csv",
                                mime="text/csv"
                            )

            except Exception as error:

                st.error(
                    f"Could not read the Excel file: {error}"
                )


    # -----------------------------------------------------
    # FEATURE 3: CUSTOMER FEEDBACK MANAGEMENT
    # -----------------------------------------------------

    elif owner_mode == "Customer Feedback Management":

        st.markdown("### 💬 Customer Feedback Management")

        st.write(
            "Monitor customer feedback and analyze customer "
            "sentiment and emotions using BanglaBERT."
        )

        st.divider()

        # ---------------------------------------------
        # LOAD FEEDBACK DATA
        # ---------------------------------------------

        def load_customer_feedback():

            try:

                response = requests.get(
                    owner_feedback_api_url,
                    timeout=30
                )

                response.raise_for_status()

                result = response.json()

                if result.get("success"):

                    return pd.DataFrame(
                        result.get("feedbacks", [])
                    )

                st.error(
                    result.get(
                        "message",
                        "Could not load customer feedback."
                    )
                )

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Failed to load feedback: {error}"
                )

            except ValueError:

                st.error(
                    "Invalid response received from the server."
                )

            return pd.DataFrame()


        # ---------------------------------------------
        # REFRESH AND ANALYZE BUTTONS
        # ---------------------------------------------

        button_col1, button_col2 = st.columns(2)

        with button_col1:

            analyze_clicked = st.button(
                "🤖 Analyze Feedback",
                use_container_width=True
            )

        with button_col2:

            refresh_clicked = st.button(
                "🔄 Refresh Feedback",
                use_container_width=True
            )


        # ---------------------------------------------
        # ANALYZE FEEDBACK
        # ---------------------------------------------

        if analyze_clicked:

            try:

                with st.spinner(
                    "BanglaBERT is analyzing customer feedback..."
                ):

                    response = requests.post(
                        owner_feedback_analyze_api_url,
                        timeout=180
                    )

                    response.raise_for_status()

                    result = response.json()

                if result.get("success"):

                    st.success(
                        result.get(
                            "message",
                            "Feedback analysis completed."
                        )
                    )

                    st.rerun()

                else:

                    st.error(
                        result.get(
                            "message",
                            "Feedback analysis failed."
                        )
                    )

            except requests.exceptions.Timeout:

                st.error(
                    "Analysis took too long. Please try again."
                )

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Analysis API error: {error}"
                )

            except ValueError:

                st.error(
                    "Invalid response received from the server."
                )


        # ---------------------------------------------
        # LOAD DATA
        # ---------------------------------------------

        feedback_df = load_customer_feedback()


        if not feedback_df.empty:

            # -----------------------------------------
            # CLEAN AND PREPARE DATA
            # -----------------------------------------

            feedback_df["sentiment"] = (
                feedback_df["sentiment"]
                .fillna("Pending")
                .astype(str)
                .str.strip()
            )

            feedback_df["emotion"] = (
                feedback_df["emotion"]
                .fillna("Pending")
                .astype(str)
                .str.strip()
            )

            sentiment_values = (
                feedback_df["sentiment"]
                .str.lower()
            )

            total_feedback = len(feedback_df)

            positive_count = (
                sentiment_values == "positive"
            ).sum()

            negative_count = (
                sentiment_values == "negative"
            ).sum()

            neutral_count = (
                sentiment_values == "neutral"
            ).sum()

            pending_count = (
                sentiment_values == "pending"
            ).sum()


            # -----------------------------------------
            # FEEDBACK STATISTICS
            # -----------------------------------------

            st.markdown("### 📊 Feedback Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Feedback",
                total_feedback
            )

            col2.metric(
                "Positive",
                positive_count
            )

            col3.metric(
                "Negative",
                negative_count
            )

            col4.metric(
                "Neutral",
                neutral_count
            )

            if pending_count > 0:

                st.warning(
                    f"{pending_count} feedback(s) are waiting "
                    "for sentiment analysis."
                )

            st.divider()


            # -----------------------------------------
            # SENTIMENT DISTRIBUTION
            # -----------------------------------------

            st.markdown("### 📈 Sentiment Distribution")

            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:

                sentiment_chart = (
                    feedback_df["sentiment"]
                    .value_counts()
                    .reset_index()
                )

                sentiment_chart.columns = [
                    "Sentiment",
                    "Count"
                ]

                fig = px.pie(
                    sentiment_chart,
                    names="Sentiment",
                    values="Count",
                    title="Customer Sentiment Overview",
                    hole=0.45,
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with chart_col2:

                emotion_chart = (
                    feedback_df["emotion"]
                    .value_counts()
                    .reset_index()
                )

                emotion_chart.columns = [
                    "Emotion",
                    "Count"
                ]

                fig = px.bar(
                    emotion_chart,
                    x="Emotion",
                    y="Count",
                    title="Customer Emotion Overview",
                    color="Emotion",
                    template="plotly_white"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


            st.divider()


            # -----------------------------------------
            # FEEDBACK TABLE
            # -----------------------------------------

            st.markdown("### 📋 Customer Feedback Records")

            display_columns = [
                "id",
                "feedback_text",
                "sentiment",
                "emotion",
                "created_at"
            ]

            available_columns = [
                column for column in display_columns
                if column in feedback_df.columns
            ]

            display_df = feedback_df[
                available_columns
            ].copy()

            display_df = display_df.rename(
                columns={
                    "id": "Feedback ID",
                    "feedback_text": "Customer Feedback",
                    "sentiment": "Sentiment",
                    "emotion": "Emotion",
                    "created_at": "Submitted At"
                }
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )


            # -----------------------------------------
            # DOWNLOAD FEEDBACK
            # -----------------------------------------

            st.download_button(
                label="📥 Download Feedback as CSV",
                data=display_df.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="customer_feedback_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        else:

            st.info(
                "No customer feedback found. "
                "Customer-submitted feedback will appear here."
            )


    # -----------------------------------------------------
    # FEATURE 4: BUSINESS INSIGHTS
    # -----------------------------------------------------

    elif owner_mode == "Business Insights":

        st.markdown(
            "### 📊 Enterprise Analytics Dashboard"
        )

        try:

            if get_analytics_data is None:

                raise ImportError(
                    "Could not import get_analytics_data."
                )

            df_db = get_analytics_data()

            if df_db is not None and not df_db.empty:

                total_data = len(df_db)

                st.metric(
                    "Total Analysis Operations",
                    total_data
                )

                c1, c2 = st.columns(2)

                with c1:

                    sentiment_summary = (
                        df_db["sentiment"]
                        .value_counts()
                        .reset_index()
                    )

                    fig1 = px.pie(
                        sentiment_summary,
                        values="count",
                        names="sentiment",
                        title="Global Sentiment Overview",
                        hole=0.4,
                        color_discrete_sequence=(
                            px.colors.qualitative.Pastel
                        )
                    )

                    st.plotly_chart(
                        fig1,
                        use_container_width=True
                    )

                with c2:

                    emotion_summary = (
                        df_db["emotion"]
                        .value_counts()
                        .reset_index()
                    )

                    fig2 = px.bar(
                        emotion_summary,
                        x="emotion",
                        y="count",
                        title="Top Customer Emotions",
                        color="emotion",
                        template="plotly_white"
                    )

                    st.plotly_chart(
                        fig2,
                        use_container_width=True
                    )

                st.markdown("#### 🕒 Latest Activity Log")

                st.table(df_db.tail(10))

            else:

                st.warning(
                    "The database is currently empty. "
                    "Start analyzing text to see insights here!"
                )

        except Exception as e:

            st.error(
                f"Database connection error: {e}"
            )


    # -----------------------------------------------------
    # FEATURE 5: OWNER AI ASSISTANT
    # -----------------------------------------------------

    elif owner_mode == "Owner AI Assistant":

        st.markdown(
            """
            <div class="assistant-header">
                <h3>🏪 Owner AI Assistant</h3>
                <p class="assistant-description">
                    Manage your grocery business information through
                    natural-language questions.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.success(
            "Connected to the grocery business database through MySQL."
        )

        st.markdown("#### What can you ask?")

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("""
            - 📦 Product list and prices
            - 📊 Current stock information
            """)

        with col2:

            st.markdown("""
            - ⚠️ Low-stock products
            - 💰 Total sales and revenue
            """)

        st.divider()

        for message in st.session_state.owner_chat_history:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        owner_message = st.chat_input(
            "Ask about your products, stock or sales...",
            key="owner_chat_input"
        )

        if owner_message:

            st.session_state.owner_chat_history.append({
                "role": "user",
                "content": owner_message
            })

            with st.chat_message("user"):

                st.markdown(owner_message)

            with st.chat_message("assistant"):

                with st.spinner(
                    "🤖 Checking business database..."
                ):

                    try:

                        response = requests.post(
                            owner_chat_api_url,
                            json={"message": owner_message},
                            auth=(
                                st.session_state.owner_username,
                                st.session_state.owner_password
                            ),
                            timeout=30
                        )

                        response.raise_for_status()

                        result = response.json()

                        answer = result.get(
                            "answer",
                            "Sorry, I could not generate an answer."
                        )

                        st.markdown(answer)

                        st.session_state.owner_chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except requests.exceptions.Timeout:

                        error_message = (
                            "The request took too long. "
                            "Please try again."
                        )

                        st.error(error_message)

                        st.session_state.owner_chat_history.append({
                            "role": "assistant",
                            "content": error_message
                        })

                    except requests.exceptions.ConnectionError:

                        error_message = (
                            "Cannot connect to the backend. "
                            "Please make sure FastAPI is running."
                        )

                        st.error(error_message)

                        st.session_state.owner_chat_history.append({
                            "role": "assistant",
                            "content": error_message
                        })

                    except requests.exceptions.HTTPError:

                        if response.status_code == 401:

                            st.session_state.owner_authenticated = False
                            st.session_state.owner_username = None
                            st.session_state.owner_password = None
                            st.session_state.owner_chat_history = []

                            st.session_state.active_view = "Customer Dashboard"

                            st.error(
                                "Owner authentication failed. "
                                "Please login again."
                            )

                            st.rerun()

                        else:

                            error_message = (
                                f"Owner API error: {response.status_code}"
                            )

                            st.error(error_message)

                            st.session_state.owner_chat_history.append({
                                "role": "assistant",
                                "content": error_message
                            })

                    except requests.exceptions.RequestException as e:

                        error_message = f"API request failed: {e}"

                        st.error(error_message)

                        st.session_state.owner_chat_history.append({
                            "role": "assistant",
                            "content": error_message
                        })

                    except Exception as e:

                        error_message = (
                            f"An unexpected error occurred: {e}"
                        )

                        st.error(error_message)

                        st.session_state.owner_chat_history.append({
                            "role": "assistant",
                            "content": error_message
                        })
