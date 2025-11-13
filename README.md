# Invisalign Box Label Processor

Automate the extraction of patient names from Invisalign box labels using AI-powered vision technology.

## Features

- 📸 **Batch Image Processing**: Upload multiple box label images at once
- 🤖 **AI-Powered OCR**: Uses Claude 3.5 Sonnet with vision capabilities to read hard-to-read text
- ✏️ **Review & Edit**: Interactive table to review and correct extracted data
- 📊 **CSV Export**: Download results as CSV for easy import to spreadsheets
- 📈 **Excel Export**: Optional Excel file export (requires openpyxl)

## Getting Started

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get an Anthropic API Key

1. Go to [https://console.anthropic.com/](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key
5. Copy the key (you'll need it when running the app)

### 3. Run the Application

```bash
streamlit run invisalign_box_app.py
```

The app will open in your browser at `http://localhost:8501`

## How to Use

1. **Enter API Key**: In the sidebar, paste your Anthropic API key
2. **Upload Images**: Click "Browse files" and select one or more images of Invisalign box labels
3. **Process**: Click "Process All Images" to extract patient names using AI
4. **Review**: Check the extracted data in the table and make any necessary corrections
5. **Export**: Download the results as CSV or Excel

## What's Extracted (Currently)

- ✅ Patient Name

## Future Enhancements (Planned)

- Case Number
- Aligner Number/Step
- Manufacturing Date
- Doctor Name
- Practice Information
- Google Sheets Integration
- Video Processing
- Batch Processing from Folders

## Troubleshooting

### "Unsupported image type"
Make sure your images are in PNG, JPG, JPEG, or WebP format.

### "Error calling Claude API"
- Check that your API key is correct
- Ensure you have API credits available
- Check your internet connection

### Image not processing correctly
- Ensure the label is clearly visible in the image
- Try adjusting lighting or angle
- Make sure the image is in focus

## Cost Considerations

The app uses Claude 3.5 Sonnet API which has the following pricing (as of 2024):
- Input: $3 per million tokens
- Output: $15 per million tokens

Images typically use ~1,500 tokens per image, so processing costs are approximately $0.005-0.01 per image.

## Support

For issues or questions, please contact your development team.
