import json
import re

import streamlit as st
import requests
import pandas as pd
import time

st.set_page_config(layout="centered")

# --- Session State Setup ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "pending_bot_reply" not in st.session_state:
    st.session_state.pending_bot_reply = False


st.markdown("### 🤖 Ask Q-SPARC, Know More.")

# Display Chat History
with st.container():

    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"<div style='text-align: right; background-color: #dcf8c6; padding: 10px; border-radius: 10px; margin: 5px 0;'>{msg['content']}</div>", unsafe_allow_html=True)
        else:
            if msg["type"] == "table":
                data_table = msg['content']
                df = pd.DataFrame(data_table["rows"], columns=data_table["head"])
                # Custom CSS for styling links
                st.markdown(
                    """
                    <style>
                    .custom-link {
                        color: blue; /* Link color */
                        text-decoration: underline; /* Add underline */
                    }
                    .custom-table {
                        width: 100%;
                        max-width: 100%;
                        overflow-x: auto;
                        display: block;
                    }
                    .custom-table th, .custom-table td {
                        white-space: nowrap;
                        text-align: center;
                    }
                    </style>
                    """,
                    unsafe_allow_html=True
                )

                # Process each element to check for URLs
                for index, row in df.iterrows():
                    for col in df.columns:
                        if re.match(r'https?://', str(row[col])):  # Check if the element is a URL
                            last_part = row[col].split("/")[-1]
                            print(last_part)  # 输出: neuron-type-keast-3
                            df.at[index, col] = f'<a class="custom-link" href="{row[col]}" target="_blank">{last_part}</a>'

                # Set index to start from 1
                df.index = df.index + 1
                # Render the table with HTML links
                st.markdown(df.to_html(classes='custom-table', escape=False, index=True), unsafe_allow_html=True)
            elif msg["type"] == "image":
                img_url = msg['content']
                st.markdown(
                    f"""
                    <div style='text-align: left;'>
                        <img src="{img_url}" style="max-width: 300px; height: auto;">
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(f"<div style='text-align: left; background-color: #f1f0f0; padding: 10px; border-radius: 10px; margin: 5px 0;'>{msg['content']}</div>", unsafe_allow_html=True)

    if st.session_state.pending_bot_reply:
        st.markdown("<div style='text-align: left; color: gray; font-style: italic; margin: 5px 0;'>🤖 Qwen is typing...</div>", unsafe_allow_html=True)

with st.form(key="chat_form", clear_on_submit=True):
    user_input = st.text_area("Your message", height=100, label_visibility="collapsed")
    submitted = st.form_submit_button("Send")

# user_input = st.chat_input("How can I help you today?")
#
# if user_input:
#     st.session_state.chat_history.append({"role": "user", "type": "text", "content": user_input})
#     st.session_state.pending_bot_reply = True
#     st.rerun()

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
            print(f"response.result = {result}")

            result = """{
            "flatmap_metadata":"http://images.cocodataset.org/val2017/000000039769.jpg",
    "generated_text": "The table below summarizes recent gene expression levels across multiple cell types.",
    "table_data": {
        "head": [
            "Neuron_ID",
            "A_L1_ID",
            "A_L1",
            "A_L2_ID",
            "A_L2",
            "A_L3_ID",
            "A_L3",
            "A_ID",
            "A",
            "C_ID",
            "C",
            "C_Type",
            "B_ID",
            "B",
            "Target_Organ_IRI",
            "Target_Organ"
        ],
        "rows": [
            [
                "http://uri.interlex.org/tgbugs/uris/readable/neuron-type-keast-3",
                "http://purl.obolibrary.org/obo/UBERON_0000045",
                "ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0003964",
                "prevertebral ganglion",
                "N/A",
                "N/A",
                "http://purl.obolibrary.org/obo/UBERON_0005453",
                "inferior mesenteric ganglion",
                "http://uri.interlex.org/base/ilx_0793559",
                "bladder nerve",
                "nerve",
                "http://purl.obolibrary.org/obo/UBERON_0001258",
                "neck of urinary bladder",
                "http://purl.obolibrary.org/obo/UBERON_0001556",
                "lower urinary tract"
            ],
            [
                "http://uri.interlex.org/tgbugs/uris/readable/neuron-type-keast-3",
                "http://purl.obolibrary.org/obo/UBERON_0000045",
                "ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0003964",
                "prevertebral ganglion",
                "N/A",
                "N/A",
                "http://purl.obolibrary.org/obo/UBERON_0005453",
                "inferior mesenteric ganglion",
                "http://uri.interlex.org/base/ilx_0793559",
                "bladder nerve",
                "nerve",
                "http://uri.interlex.org/base/ilx_0738433",
                "Dome of the Bladder",
                "http://purl.obolibrary.org/obo/UBERON_0001556",
                "lower urinary tract"
            ],
            [
                "http://uri.interlex.org/tgbugs/uris/readable/neuron-type-keast-3",
                "http://purl.obolibrary.org/obo/UBERON_0000045",
                "ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0003964",
                "prevertebral ganglion",
                "N/A",
                "N/A",
                "http://purl.obolibrary.org/obo/UBERON_0005453",
                "inferior mesenteric ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0005303",
                "hypogastric nerve",
                "nerve plexus",
                "http://purl.obolibrary.org/obo/UBERON_0001258",
                "neck of urinary bladder",
                "http://purl.obolibrary.org/obo/UBERON_0001556",
                "lower urinary tract"
            ],
            [
                "http://uri.interlex.org/tgbugs/uris/readable/neuron-type-keast-3",
                "http://purl.obolibrary.org/obo/UBERON_0000045",
                "ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0003964",
                "prevertebral ganglion",
                "N/A",
                "N/A",
                "http://purl.obolibrary.org/obo/UBERON_0005453",
                "inferior mesenteric ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0005303",
                "hypogastric nerve",
                "nerve plexus",
                "http://uri.interlex.org/base/ilx_0738433",
                "Dome of the Bladder",
                "http://purl.obolibrary.org/obo/UBERON_0001556",
                "lower urinary tract"
            ],
            [
                "http://uri.interlex.org/tgbugs/uris/readable/neuron-type-keast-3",
                "http://purl.obolibrary.org/obo/UBERON_0000045",
                "ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0003964",
                "prevertebral ganglion",
                "N/A",
                "N/A",
                "http://purl.obolibrary.org/obo/UBERON_0005453",
                "inferior mesenteric ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0016508",
                "pelvic ganglion",
                "ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0001258",
                "neck of urinary bladder",
                "http://purl.obolibrary.org/obo/UBERON_0001556",
                "lower urinary tract"
            ],
            [
                "http://uri.interlex.org/tgbugs/uris/readable/neuron-type-keast-3",
                "http://purl.obolibrary.org/obo/UBERON_0000045",
                "ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0003964",
                "prevertebral ganglion",
                "N/A",
                "N/A",
                "http://purl.obolibrary.org/obo/UBERON_0005453",
                "inferior mesenteric ganglion",
                "http://purl.obolibrary.org/obo/UBERON_0016508",
                "pelvic ganglion",
                "ganglion",
                "http://uri.interlex.org/base/ilx_0738433",
                "Dome of the Bladder",
                "http://purl.obolibrary.org/obo/UBERON_0001556",
                "lower urinary tract"
            ]
        ]
    }
}"""

            try:
                result = json.loads(result)
                print("Converted JSON:", result)
            except json.JSONDecodeError as e:
                print("Invalid JSON string:", e)

            generated_text = result.get("generated_text", "")
            table_data = result.get("table_data", None)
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

        else:
            error_msg = f"❌ Server Error {response.status_code}: {response.text}"
            st.session_state.chat_history.append({"role": "bot", "type": "text", "content": error_msg})

    except Exception as e:
        st.session_state.chat_history.append({"role": "bot", "type": "text", "content": f"Error: {e}"})

    st.session_state.pending_bot_reply = False
    st.rerun()

