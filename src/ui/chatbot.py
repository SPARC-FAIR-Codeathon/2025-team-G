import json
import re

import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(layout="wide")

# --- Session State Setup ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# CSS to make chat area scrollable
st.markdown("""
    <style>
    .chat-container {
        height: 500px;
        overflow-y: auto;
        border: 1px solid #ccc;
        padding: 10px;
        background-color: #f9f9f9;
        border-radius: 10px;
    }
    .user-msg {
        text-align: right;
        background-color: #dcf8c6;
        padding: 10px;
        border-radius: 10px;
        margin: 5px 0;
    }
    .bot-msg {
        text-align: left;
        background-color: #f1f0f0;
        padding: 10px;
        border-radius: 10px;
        margin: 5px 0;
    }
    </style>
""", unsafe_allow_html=True)

if "pending_bot_reply" not in st.session_state:
    st.session_state.pending_bot_reply = False


st.markdown("### 🤖 Qwen-style Chatbot")

# Display Chat History
with st.container():
    # st.markdown("<div class='chat-container'>", unsafe_allow_html=True)

    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            # st.markdown(f"<div class='user-msg'>{msg['content']}</div>", unsafe_allow_html=True)
            st.markdown(f"<div style='text-align: right; background-color: #dcf8c6; padding: 10px; border-radius: 10px; margin: 5px 0;'>{msg['content']}</div>", unsafe_allow_html=True)
        else:
            if msg["type"] == "table":
                data_table = msg['content']
                df = pd.DataFrame(data_table["rows"], columns=data_table["columns"])
                # st.dataframe(df, use_container_width=True)
                # Convert DataFrame to HTML and make links clickable
                # html = df.to_html(escape=False, index=False)  # escape=False allows HTML rendering
                # st.markdown(f"**{table_title}**", unsafe_allow_html=True)
                # st.markdown(html, unsafe_allow_html=True)  # Render HTML table
                # Custom CSS for styling links
                st.markdown(
                    """
                    <style>
                    .custom-link {
                        color: blue; /* Link color */
                        text-decoration: underline; /* Add underline */
                    }
                    </style>
                    """,
                    unsafe_allow_html=True
                )

                # Process each element to check for URLs
                for index, row in df.iterrows():
                    for col in df.columns:
                        if re.match(r'https?://', str(row[col])):  # Check if the element is a URL
                            df.at[
                                index, col] = f'<a class="custom-link" href="{row[col]}" target="_blank">{row[col]}</a>'

                # Render the table with HTML links
                st.markdown(df.to_html(escape=False, index=False), unsafe_allow_html=True)
            elif msg["type"] == "image":
                img_url = msg['content']
                st.markdown(
                    f"""
                    <div style='text-align: left;'>
                        <img src="{img_url}" style="max-width: 100%; height: auto;">
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(f"<div style='text-align: left; background-color: #f1f0f0; padding: 10px; border-radius: 10px; margin: 5px 0;'>{msg['content']}</div>", unsafe_allow_html=True)

    if st.session_state.pending_bot_reply:
        st.markdown("<div style='text-align: left; color: gray; font-style: italic; margin: 5px 0;'>🤖 Qwen is typing...</div>", unsafe_allow_html=True)

    # st.markdown("</div>", unsafe_allow_html=True)

with st.form(key="chat_form", clear_on_submit=True):
    user_input = st.text_area("Your message", height=100, label_visibility="collapsed")
    submitted = st.form_submit_button("Send")

if submitted and user_input.strip() != "":
    # Append user message and trigger bot reply
    st.session_state.chat_history.append({"role": "user", "type": "text", "content": user_input})
    st.session_state.pending_bot_reply = True
    st.rerun()

# --- Handle Bot Reply After Rerun ---
if st.session_state.pending_bot_reply:
    last_user_input = next((msg["content"] for msg in reversed(st.session_state.chat_history) if msg["role"] == "user"), "")

    payload = {
        "input": last_user_input,
        "session_id": "user123_session456"
    }

    try:
        response = requests.post("http://localhost:7777/chat", json=payload)
        print(f"response.status_code = {response.status_code}")
        if response.status_code == 200:
            result = response.json()

            result = """{
              "generated_text": "The table below summarizes recent gene expression levels across multiple cell types.",

              "table_structure_data": {
                "table_title": "Gene Expression Summary",
                "columns": ["Gene", "Cell Type", "Expression Level", "P-Value"],
                "rows": [
                  ["TP53", "Neuron", "High", "0.002"],
                  ["EGFR", "Astrocyte", "Moderate", "0.034"],
                  ["BRCA1", "https://www.google.com", "Low", "0.215"],
                  ["MYC", "Oligodendrocyte", "Very High", "0.001"]
                ]
              },

              "flatmap_metadata": "http://images.cocodataset.org/val2017/000000039769.jpg"
            }
            """

            try:
                result = json.loads(result)
                print("Converted JSON:", result)
            except json.JSONDecodeError as e:
                print("Invalid JSON string:", e)

            generated_text = result.get("generated_text", "")
            table_data = result.get("table_structure_data", None)
            print("parsed data JSON:", table_data)
            flatmap_metadata = result.get("flatmap_metadata", "")

            bot_message = generated_text
            st.session_state.chat_history.append({"role": "bot", "type": "text", "content": bot_message})
            st.session_state.chat_history.append({
                    "role": "bot",
                    "type": "table",
                    "content": table_data
                })
            st.session_state.chat_history.append({
                "role": "bot",
                "type": "image",
                "content": flatmap_metadata
            })

            # if flatmap_metadata:
            #     with right:
            #         st.markdown("#### 🧠 Flatmap Metadata")
            #         st.info(flatmap_metadata)

        else:
            error_msg = f"❌ Server Error {response.status_code}: {response.text}"
            st.session_state.chat_history.append({"role": "bot", "type": "text", "content": error_msg})

    except Exception as e:
        st.session_state.chat_history.append({"role": "bot", "type": "text", "content": f"Error: {e}"})

    st.session_state.pending_bot_reply = False
    st.rerun()

