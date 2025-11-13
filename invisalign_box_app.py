import os
import base64
import io
from datetime import datetime
import streamlit as st
import pandas as pd
from anthropic import Anthropic

st.set_page_config(page_title="Invisalign Box Label Processor", layout="wide")

def encode_image(image_file):
    """Encode image to base64 for Claude API"""
    return base64.standard_b64encode(image_file.read()).decode('utf-8')

def extract_patient_name(image_file, api_key):
    """
    Use Claude Vision API to extract patient name from Invisalign box label
    """
    # Reset file pointer
    image_file.seek(0)

    # Determine media type
    file_type = image_file.type
    if file_type not in ["image/jpeg", "image/png", "image/gif", "image/webp"]:
        st.error(f"Unsupported image type: {file_type}")
        return None

    # Encode image
    image_data = encode_image(image_file)

    # Create Anthropic client
    client = Anthropic(api_key=api_key)

    # Call Claude with vision
    try:
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": file_type,
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": """This is a label from an Invisalign box. Please extract the patient name from the label.

The label may be hard to read or partially obscured. Use context clues and common sense to interpret unclear text.

Please respond with ONLY the patient's full name in this exact format:
PATIENT_NAME: [First Name] [Last Name]

If you cannot find a patient name, respond with:
PATIENT_NAME: NOT_FOUND

Do not include any other text or explanation."""
                        }
                    ],
                }
            ],
        )

        # Extract the response
        response_text = message.content[0].text.strip()

        # Parse the patient name
        if "PATIENT_NAME:" in response_text:
            name = response_text.split("PATIENT_NAME:")[1].strip()
            if name == "NOT_FOUND":
                return None
            return name
        else:
            return None

    except Exception as e:
        st.error(f"Error calling Claude API: {str(e)}")
        return None

def main():
    st.title("📦 Invisalign Box Label Processor")
    st.write("Upload images of Invisalign box labels to automatically extract patient names")

    # Initialize session state
    if 'processed_data' not in st.session_state:
        st.session_state.processed_data = []

    # API Key input
    st.sidebar.title("⚙️ Configuration")
    api_key = st.sidebar.text_input(
        "Anthropic API Key",
        type="password",
        help="Enter your Anthropic API key. Get one at https://console.anthropic.com/"
    )

    if not api_key:
        st.warning("⚠️ Please enter your Anthropic API key in the sidebar to continue")
        st.info("Don't have an API key? Get one at https://console.anthropic.com/")
        return

    # Main content area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📸 Upload Box Images")
        uploaded_files = st.file_uploader(
            "Choose image files",
            type=["png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True,
            help="You can upload multiple images at once"
        )

        if uploaded_files:
            st.write(f"**{len(uploaded_files)} image(s) uploaded**")

            if st.button("🔍 Process All Images", type="primary"):
                progress_bar = st.progress(0)
                status_text = st.empty()

                for idx, uploaded_file in enumerate(uploaded_files):
                    status_text.text(f"Processing image {idx + 1} of {len(uploaded_files)}: {uploaded_file.name}")

                    # Show the image
                    with st.expander(f"Preview: {uploaded_file.name}"):
                        st.image(uploaded_file, use_container_width=True)

                    # Extract patient name
                    uploaded_file.seek(0)  # Reset file pointer
                    patient_name = extract_patient_name(uploaded_file, api_key)

                    # Add to processed data
                    st.session_state.processed_data.append({
                        "Image File": uploaded_file.name,
                        "Patient Name": patient_name if patient_name else "NOT FOUND",
                        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Status": "✅ Success" if patient_name else "⚠️ Manual Review Needed"
                    })

                    progress_bar.progress((idx + 1) / len(uploaded_files))

                status_text.text("✅ Processing complete!")
                st.success(f"Processed {len(uploaded_files)} images")
                st.rerun()

    with col2:
        st.subheader("📊 Results")
        if st.session_state.processed_data:
            st.metric("Total Processed", len(st.session_state.processed_data))

            successful = len([d for d in st.session_state.processed_data if d["Patient Name"] != "NOT FOUND"])
            st.metric("Successfully Extracted", successful)

            if st.button("🗑️ Clear All Data"):
                st.session_state.processed_data = []
                st.rerun()

    # Display and edit results
    if st.session_state.processed_data:
        st.divider()
        st.subheader("📋 Extracted Data")
        st.write("Review and edit the extracted patient names below:")

        # Convert to dataframe
        df = pd.DataFrame(st.session_state.processed_data)

        # Create editable table
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            num_rows="dynamic",
            column_config={
                "Image File": st.column_config.TextColumn("Image File", disabled=True),
                "Patient Name": st.column_config.TextColumn("Patient Name", required=True),
                "Timestamp": st.column_config.TextColumn("Timestamp", disabled=True),
                "Status": st.column_config.TextColumn("Status", disabled=True),
            }
        )

        # Update session state with edited data
        st.session_state.processed_data = edited_df.to_dict('records')

        # Export options
        st.divider()
        col_export1, col_export2 = st.columns(2)

        with col_export1:
            # Download as CSV
            csv = edited_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download as CSV",
                data=csv,
                file_name=f"invisalign_boxes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                type="primary"
            )

        with col_export2:
            # Download as Excel (optional, requires openpyxl)
            try:
                import openpyxl
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    edited_df.to_excel(writer, index=False, sheet_name='Invisalign Boxes')
                excel_data = output.getvalue()

                st.download_button(
                    label="📥 Download as Excel",
                    data=excel_data,
                    file_name=f"invisalign_boxes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            except ImportError:
                pass  # Excel export not available without openpyxl

    else:
        st.info("👆 Upload images above to get started")

if __name__ == "__main__":
    main()
