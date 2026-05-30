# Python Chatbot with Streamlit Frontend

This project is a simple chatbot application with a Streamlit-based frontend. It leverages the LangChain library for conversational AI and provides a web interface for interactive chat.

## Features
- Streamlit-powered chat UI
- Maintains chat history in session state
- Integrates with a backend chatbot (LangChain)
- Supports streaming responses from the assistant

## Project Structure
- `chatbot.py`: Backend chatbot logic
- `frontend_stream.py`: Streamlit frontend for chat
- `frontend.py`: (Optional/alternative frontend)
- `requirements.txt`: Python dependencies

## Getting Started

### 1. Clone the Repository
```
git clone <your-repo-url>
cd <repo-folder>
```

### 2. Create and Activate a Virtual Environment (Recommended)
```
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```
pip install -r requirements.txt
```

### 4. Run the Streamlit Frontend
```
streamlit run frontend_stream.py
```

This will launch the chat interface in your browser. Type your message and interact with the chatbot!

## Notes
- Ensure all required packages in `requirements.txt` are installed.
- The backend chatbot logic should be implemented in `chatbot.py`.
- You can customize the chat UI and logic in `frontend_stream.py`.

## License
MIT License
