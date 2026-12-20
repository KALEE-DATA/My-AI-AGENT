🤖 Personal AI Agent

====================



A personal AI agent for my Windows laptop. I type a command in plain English, and the agent decides which tool to use and runs it on my computer.



Built with Python and the Gemini API. It has a terminal mode and a Streamlit chat page.

![Chat page demo](chat-demo.png)



What it can do

\--------------



\- Open websites and apps (Chrome, Edge, VS Code, Notepad, Calculator, Paint, File Explorer)

\- Search YouTube and Google

\- Tell the time and battery level

\- Take screenshots

\- Save and show notes

\- Remember facts about me between sessions (long-term memory)



Example commands:



\- "Open YouTube"

\- "Search Python tutorials for beginners on YouTube"

\- "What is the battery level?"

\- "Save a note: submit assignment on Friday"

\- "My name is ... Remember this."



How it works

\------------



1\. I send a message to the LLM.

2\. The LLM decides whether to call a tool (a normal Python function).

3\. Python runs the tool on my laptop and sends the result back.

4\. The LLM writes the final reply.



Long-term memory is a text file that is loaded into the agent's instructions each time it starts.



Tech stack

\----------



\- Python 3

\- Google Gemini API (google-genai)

\- Streamlit (chat page)

\- Pillow (screenshots)

\- python-dotenv (secret key handling)



Setup (Windows)

\---------------



1\. Clone this repository and open the folder.

2\. Create and activate a virtual environment:



&#x20;       python -m venv venv

&#x20;       venv\\Scripts\\activate



3\. Install the libraries:



&#x20;       python -m pip install -r requirements.txt



4\. Get a free API key from Google AI Studio and create a file named .env with this line:



&#x20;       GEMINI\_API\_KEY=your-key-here



5\. Run the agent in the terminal:



&#x20;       python agent.py



6\. Or start the chat page:



&#x20;       python -m streamlit run app.py



Notes

\-----



\- The free Gemini tier has daily request limits, so heavy use may hit a quota error.

\- The agent can only open apps from a fixed list in agent.py. This is a safety choice.

\- Never upload your .env file. It holds your secret key.



What I learned

\--------------



\- How AI agents use tools (function calling)

\- How to add long-term memory to an LLM app

\- Handling API errors, such as busy servers and quota limits

\- Building a simple chat interface with Streamlit

