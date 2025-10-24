from flask import Flask, render_template, request, jsonify
from google import genai
import os

# NOTE: While using a string variable is better than a NameError,
# it is still highly recommended to load this from a secure environment variable (.env file).
GOOGLE_API_KEY = "AIzaSyC_gQ5nWfJtLQT0VJP3I797NKWAS5yQdfg"

# FIX 1: Pass the API key using the keyword argument 'api_key=...'.
# The 'TypeError: Client.__init__() takes 1 positional argument but 2 were given' 
# is fixed by using the keyword.
try:
    client = genai.Client(api_key=GOOGLE_API_KEY)
except Exception as e:
    # Handle client initialization failure gracefully
    print(f"Error initializing Gemini Client: {e}")
    client = None 

# The previous call to generate_content was likely just for testing/debugging
# and is removed to keep the main code clean.
# response = client.models.generate_content(
#     model="gemini-2.5-flash", contents="Explain how AI works in a few words"
# )
# print(response.text)

MODEL_NAME = "gemini-2.5-flash"

# Initialize the chat session using the correct method: client.chats.create().
# This needs to happen after the client is successfully initialized.
if client:
    chat = client.chats.create(model=MODEL_NAME, history=[])
else:
    chat = None

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat_response():
    # Provide a service unavailable response if the client failed to initialize
    if not chat:
        return jsonify({"error": "Chat service is not initialized. Check API Key configuration."}), 503

    user_input = request.json.get('message')
    if not user_input:
        return jsonify({"error": "No message provided"}), 400
    
    try:
        # Send the message to the chat session
        response_object = chat.send_message(user_input)
        
        # Properly extract the text from the response object.
        response_text = response_object.text
        
        print(f"User: {user_input}")
        print(f"Gemini: {response_text}")
        
        return jsonify({"response": response_text})
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

if __name__ == '__main__':
    app.run()
