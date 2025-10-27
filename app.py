from fastapi import FastAPI, Request, Response
from pydantic import BaseModel
import uvicorn
import os
from inventory_bot import process_message

# --- Configuration ---
# In a real deployment, these would be loaded from environment variables
VERIFY_TOKEN = os.environ.get("WHATSAPP_VERIFY_TOKEN", "MY_VERY_SECRET_TOKEN")
WHATSAPP_PHONE_ID = os.environ.get("WHATSAPP_PHONE_ID", "YOUR_PHONE_ID")
WHATSAPP_ACCESS_TOKEN = os.environ.get("WHATSAPP_ACCESS_TOKEN", "YOUR_ACCESS_TOKEN")
WHATSAPP_API_URL = "https://graph.facebook.com/v19.0"

app = FastAPI()

# --- WhatsApp API Client (Simplified for Sandbox) ---
# In the sandbox, we cannot make external network calls, so this function is a placeholder.
# In a real deployment, this would use the requests library to send a message back to WhatsApp.
def send_whatsapp_message(recipient_number: str, message_body: str):
    """
    Sends a message back to the user via the WhatsApp Cloud API.
    NOTE: This is a placeholder and will not execute in the sandbox.
    """
    print(f"\n--- ATTEMPTING TO SEND WHATSAPP MESSAGE ---")
    print(f"Recipient: {recipient_number}")
    print(f"Message: {message_body}")
    print("------------------------------------------\n")
    
    # Real implementation would look like this:
    # import requests
    # headers = {
    #     "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
    #     "Content-Type": "application/json",
    # }
    # payload = {
    #     "messaging_product": "whatsapp",
    #     "to": recipient_number,
    #     "type": "text",
    #     "text": {"body": message_body},
    # }
    # try:
    #     response = requests.post(
    #         f"{WHATSAPP_API_URL}/{WHATSAPP_PHONE_ID}/messages",
    #         headers=headers,
    #         json=payload,
    #     )
    #     response.raise_for_status()
    #     print("WhatsApp message sent successfully.")
    # except requests.exceptions.RequestException as e:
    #     print(f"Error sending WhatsApp message: {e}")


# --- Webhook Endpoints ---

@app.get("/webhook")
async def verify_webhook(request: Request):
    """
    Endpoint for WhatsApp to verify the webhook URL.
    """
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode and token:
        if mode == "subscribe" and token == VERIFY_TOKEN:
            print("WEBHOOK_VERIFIED")
            return Response(content=challenge, media_type="text/plain")
        else:
            return Response(content="Verification token mismatch", status_code=403)
    
    return Response(content="Missing parameters", status_code=400)


@app.post("/webhook")
async def handle_webhook(request: Request):
    """
    Endpoint for receiving messages from WhatsApp.
    """
    try:
        data = await request.json()
        print("Received WhatsApp message data:", json.dumps(data, indent=2))

        # Check if the message is from a user
        if "entry" in data and data["entry"][0]["changes"][0]["value"].get("messages"):
            message_data = data["entry"][0]["changes"][0]["value"]["messages"][0]
            
            # Extract sender's number and message text
            from_number = message_data["from"]
            message_type = message_data["type"]
            
            if message_type == "text":
                user_message = message_data["text"]["body"]
                print(f"Message from {from_number}: {user_message}")

                # Process the message using the inventory bot logic
                bot_response = process_message(user_message)

                # Send the response back to the user
                send_whatsapp_message(from_number, bot_response)

            else:
                # Handle other message types (e.g., images, location) if necessary
                send_whatsapp_message(from_number, "Sorry, I can only process text messages right now! Try a command like 'check inventory'.")

        return {"status": "ok"}
    
    except Exception as e:
        print(f"Error processing webhook: {e}")
        return {"status": "error", "message": str(e)}, 500

# --- Sandbox Execution ---

if __name__ == "__main__":
    # To run this in the sandbox, we need to install dependencies and expose a port.
    # The actual execution will be done in the next phase.
    pass

