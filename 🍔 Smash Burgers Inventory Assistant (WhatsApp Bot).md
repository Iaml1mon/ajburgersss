# 🍔 Smash Burgers Inventory Assistant (WhatsApp Bot)

This project provides a simple, friendly, and effective inventory management system for a food truck team, accessible directly through WhatsApp. It is built using Python and FastAPI, designed to be easily integrated with the WhatsApp Cloud API.

## ✨ Features

The Smash Burgers Inventory Bot offers the following capabilities:

| Feature | User Command Examples | Description |
| :--- | :--- | :--- |
| **Inventory Check** | `check inventory`, `what's left today` | Shows a full list of current stock levels for all items. |
| **Stock Update** | `add 10 buns`, `used 5 patties` | Updates the stock count. Always confirms the change. |
| **Low Stock Alerts** | Automatic after update, or via `order list` | Triggers a warning if an item drops below its set threshold. |
| **Daily Report** | `daily report` | Provides a summary of all stock and lists all low-stock items. |
| **Reset Inventory** | `reset inventory` | Resets all current stock levels back to their initial, starting values. |
| **Menu Check** | `menu stock check` | Calculates the maximum number of full burgers that can be made with the current stock. |
| **Supplier Contact** | `supplier contact` | Shows the contact information for key suppliers. |

## ⚙️ Project Structure

| File | Description |
| :--- | :--- |
| `inventory_schema.json` | **The Inventory Database.** Stores all item names, current stock, initial stock, units, low-stock thresholds, supplier contacts, and the burger recipe. **This file is automatically updated by the bot.** |
| `inventory_bot.py` | **The Core Logic.** Contains all the functions for command parsing, inventory management (add/subtract, reset), low-stock checks, and report generation. |
| `app.py` | **The Webhook Backend.** A FastAPI application that handles incoming messages from the WhatsApp Cloud API and sends responses back. |

## 🚀 Deployment Guide (Connecting to WhatsApp)

This bot is designed to run as a secure web service that communicates with Meta's **WhatsApp Cloud API**.

### Prerequisites

1.  A **Meta Developer Account** and a **Meta App** with the WhatsApp product configured.
2.  A **WhatsApp Business Account** and a registered phone number.
3.  The exposed public URL for your running application (e.g., `https://8000-your-unique-url.computer`).

### Step 1: Set Environment Variables

In your deployment environment (e.g., server, hosting platform), you must set the following environment variables. The values below are placeholders and must be replaced with your actual credentials from the Meta Developer Dashboard.

| Variable Name | Description | Example Value |
| :--- | :--- | :--- |
| `WHATSAPP_VERIFY_TOKEN` | A secret string you choose for webhook verification. | `MY_VERY_SECRET_TOKEN` |
| `WHATSAPP_PHONE_ID` | The ID of the phone number registered with the WhatsApp Business Account. | `100123456789012` |
| `WHATSAPP_ACCESS_TOKEN` | A temporary or permanent access token for the WhatsApp Cloud API. | `EAA...` |

### Step 2: Run the Application

The application is a standard Python FastAPI service.

1.  **Install Dependencies:**
    \`\`\`bash
    pip3 install fastapi uvicorn requests
    \`\`\`
2.  **Start the Server:**
    \`\`\`bash
    uvicorn app:app --host 0.0.0.0 --port 8000
    \`\`\`
    *Note: Ensure port 8000 is publicly accessible and forwarded to your exposed URL.*

### Step 3: Configure the WhatsApp Webhook

1.  Go to your Meta App Dashboard > **WhatsApp** > **Configuration**.
2.  In the **Webhook** section, click **Edit**.
3.  Set the **Webhook URL** to your exposed public URL followed by `/webhook`.
    *Example: `https://8000-your-unique-url.computer/webhook`*
4.  Set the **Verify Token** to the value you set in Step 1 (e.g., `MY_VERY_SECRET_TOKEN`).
5.  Click **Verify and Save**.
6.  Under **Webhook Fields**, click **Manage** and subscribe to the `messages` field.

Once configured, any message sent to your registered WhatsApp number will be processed by the bot!

## 📝 Initial Inventory Data

The bot starts with the following inventory configuration, which can be modified in `inventory_schema.json` before deployment:

\`\`\`json
{
  "inventory": [
    {
      "item": "Beef Patties",
      "stock": 12,
      "initial_stock": 12,
      "unit": "pcs",
      "low_threshold": 5
    },
    // ... other items ...
  ],
  "supplier_contacts": {
    "Produce": "WhatsApp: +1 (555) 123-4567",
    "Meat": "Call: +1 (555) 987-6543",
    "Baking": "WhatsApp: +1 (555) 111-2222"
  },
  "burger_recipe": [
    {"item": "Beef Patties", "qty": 1},
    {"item": "Buns", "qty": 1},
    {"item": "Cheese Slices", "qty": 1}
  ]
}
\`\`\`
