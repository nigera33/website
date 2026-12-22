TRACE // Python + Discord session demo

REQUIREMENTS
- Python 3.10+
- A Discord application/bot you control, invited to your server with permission to view and send messages in the chosen channel.

SETUP (Windows)
1. Extract the ZIP.
2. Open Command Prompt in this folder.
3. Run: py -m venv .venv
4. Run: .venv\\Scripts\\activate
5. Run: pip install -r requirements.txt
6. Copy .env.example to a file named .env.
7. Put your bot token and target channel ID in .env. Keep the token private; never upload .env to GitHub.
8. Run: python app.py
9. Open http://127.0.0.1:5000 in your browser.

HOW IT WORKS
- Loading the page automatically creates a random temporary session ID.
- The backend sends STARTED and ENDED notices to the configured Discord channel.
- Closing or navigating away from the page attempts to end the session using the browser pagehide event.
- Session records are stored in memory and removed when ended or when the server stops.

IMPORTANT LIMITATIONS
- A browser cannot guarantee a close notification (for example, if the device loses power or the browser crashes).
- This demo intentionally does not collect IP addresses, router names, personal identity, precise location, or device fingerprints.
- The Flask development server is for local testing only. For public hosting, use a production WSGI server and HTTPS.
- Never expose your Discord bot token in frontend JavaScript.
