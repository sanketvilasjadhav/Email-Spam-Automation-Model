import gradio as gr
from transformers import pipeline

# --- 1. Load the Spam Detection Model ---
# We use a model specifically fine-tuned for Email Spam (not just SMS)
print("Loading Spam Detection Model... (This takes a moment)")
spam_classifier = pipeline("text-classification", model="dima806/email-spam-detection-distilbert")

# --- 2. Define the Logic ---
def detect_spam(email_text):
    """
    Analyzes email text and predicts if it is SPAM or HAM (Safe).
    """
    if not email_text or not email_text.strip():
        return "⚠️ Please paste an email body to check."

    try:
        # Run the model
        # The model returns labels like 'Spam' or 'Ham' (or LABEL_1/LABEL_0)
        result = spam_classifier(email_text)[0]
        
        label = result['label']
        score = result['score'] * 100  # Convert to percentage
        
        # Mapping labels just in case the model returns RAW IDs (LABEL_1 = Spam usually)
        # Note: This specific model usually returns 'Spam' or 'Ham' directly, 
        # but we add a check to be safe.
        is_spam = False
        if label == "Spam" or label == "LABEL_1":
            is_spam = True
            
        # --- Create a Professional Report ---
        if is_spam:
            return (
                f"🚨 **SPAM DETECTED**\n"
                f"Confidence: {score:.2f}%\n\n"
                f"Recommendation: Do not click any links. Move to Junk folder."
            )
        else:
            return (
                f"✅ **SAFE EMAIL (Ham)**\n"
                f"Confidence: {score:.2f}%\n\n"
                f"This looks like a legitimate message."
            )
            
    except Exception as e:
        return f"Error: {str(e)}"

# --- 3. Build the UI ---
with gr.Blocks(theme=gr.themes.Monochrome()) as app:
    gr.Markdown("# 🛡️ AI Email Spam Guard")
    gr.Markdown("Automated Spam & Phishing Detection using **DistilBERT**.")
    
    with gr.Row():
        with gr.Column():
            input_email = gr.Textbox(
                lines=8, 
                placeholder="Paste the suspicious email content here...", 
                label="Incoming Email Content"
            )
            check_btn = gr.Button("🔍 Scan Email", variant="primary")
        
        with gr.Column():
            output_result = gr.Markdown(label="Scan Report")
    
    # Click Event
    check_btn.click(fn=detect_spam, inputs=input_email, outputs=output_result)
    
    gr.Markdown("---")
    gr.Markdown("### 🧪 Test Examples:")
    gr.Examples(
        examples=[
            ["Congratulations! You have won a $1,000 Walmart Gift Card. Click here to claim your prize now!"],
            ["Hi Sanket, could you please send me the report for the algorithm project by tomorrow? Thanks."],
            ["URGENT: Your bank account has been compromised. Verify your identity immediately or your account will be locked."]
        ],
        inputs=input_email
    )

# --- 4. Launch ---
if __name__ == "__main__":
    app.launch()