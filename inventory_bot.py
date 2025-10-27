import json
import re

# --- Configuration and Data Loading ---
INVENTORY_FILE = "inventory_schema.json"

def load_inventory():
    """Loads inventory data from the JSON file."""
    try:
        with open(INVENTORY_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {INVENTORY_FILE} not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from {INVENTORY_FILE}.")
        return None

def save_inventory(data):
    """Saves inventory data back to the JSON file."""
    with open(INVENTORY_FILE, 'w') as f:
        json.dump(data, f, indent=2)

# --- Core Bot Logic ---

def get_item_by_name(inventory_list, name):
    """Finds an inventory item by a partial or full name match."""
    # Simple, case-insensitive partial match
    name_lower = name.lower()
    for item in inventory_list:
        if name_lower in item['item'].lower():
            return item
    return None

def generate_inventory_display(inventory_list):
    """Generates the formatted string for the current inventory."""
    lines = ["🍔 Here’s what’s in stock:"]
    for item in inventory_list:
        lines.append(f"{item['item']}: {item['stock']} {item['unit']}")
    return "\n".join(lines)

def check_low_stock(inventory_list):
    """Checks for and lists all low stock items."""
    low_stock_items = []
    for item in inventory_list:
        if item['stock'] <= item['low_threshold']:
            low_stock_items.append(f"{item['item']} ({item['stock']} {item['unit']})")

    if low_stock_items:
        return "⚠️ Low stock: " + ", ".join(low_stock_items)
    else:
        return "✅ All good! Stock levels look healthy."

def handle_update_command(data, command):
    """Handles 'add X item' or 'used X item' commands."""
    inventory_list = data['inventory']
    
    # Regex to capture action (add/used), quantity, and item name
    match = re.match(r"(add|used)\s+(\d+)\s+(.+)", command.lower())
    if not match:
        return "❌ Sorry, I didn't get that. Try 'add 5 buns' or 'used 3 cheese'."

    action, quantity_str, item_name_raw = match.groups()
    quantity = int(quantity_str)
    item_name = item_name_raw.strip()

    item = get_item_by_name(inventory_list, item_name)

    if not item:
        return f"🤔 Hmm, I can't find '{item_name}' in the inventory. Check the spelling?"

    original_stock = item['stock']
    
    if action == 'add':
        item['stock'] += quantity
        response = f"✅ Got it, added {quantity} {item['unit']} of {item['item']}. You now have {item['stock']} {item['unit']} total."
    elif action == 'used':
        if item['stock'] < quantity:
            response = f"⚠️ Whoa! You tried to use {quantity} {item['unit']} of {item['item']}, but only {item['stock']} {item['unit']} are left. Stock not updated."
        else:
            item['stock'] -= quantity
            response = f"✅ Updated! Used {quantity} {item['unit']} of {item['item']}. You now have {item['stock']} {item['unit']} left."
    
    # Check for low stock after update
    low_stock_alert = check_low_stock([item])
    if "Low stock" in low_stock_alert and item['stock'] != original_stock:
        response += f"\n{low_stock_alert}"

    save_inventory(data)
    return response

def handle_menu_stock_check(data):
    """Calculates how many full burgers can be made."""
    inventory_list = data['inventory']
    recipe = data.get('burger_recipe', [])
    
    if not recipe:
        return "❌ I don't have a burger recipe configured. Can't check full burger count."

    max_burgers = float('inf')
    
    # Create a dict for easy stock lookup
    stock_map = {item['item']: item['stock'] for item in inventory_list}

    for ingredient in recipe:
        item_name = ingredient['item']
        required_qty = ingredient['qty']
        current_stock = stock_map.get(item_name, 0)
        
        if current_stock == 0:
            return f"❌ Can't make any burgers! We are completely out of {item_name}."
            
        burgers_possible = current_stock // required_qty
        max_burgers = min(max_burgers, burgers_possible)

    if max_burgers == float('inf') or max_burgers == 0:
        return "❌ You can't make any full burgers with the current stock. Check the low stock items!"
    else:
        return f"🍔 Menu stock check: You can make **{int(max_burgers)}** full burgers with the current ingredients!"

# --- Command Parser ---

def process_message(message):
    """The main entry point for processing a WhatsApp message."""
    data = load_inventory()
    if not data:
        return "❌ Inventory system is down. Please check the configuration file."

    msg_lower = message.lower().strip()
    inventory_list = data['inventory']

    # 1. Inventory Tracking
    if msg_lower in ["check inventory", "show inventory", "what's left today", "stock"]:
        return generate_inventory_display(inventory_list)

    # 2. Add or Subtract Items
    if msg_lower.startswith(("add ", "used ")):
        return handle_update_command(data, msg_lower)

    # 3. Low Stock Alerts
    if msg_lower in ["low stock items", "low stock", "reorder list"]:
        return check_low_stock(inventory_list)

    # 4. Daily Reset / Report
    if msg_lower == "daily report":
        summary = generate_inventory_display(inventory_list)
        low_stock = check_low_stock(inventory_list)
        return f"📦 Daily Summary:\n{summary}\n\n{low_stock}"

    if msg_lower == "reset inventory":
        # The confirmation logic would typically be handled by the WhatsApp platform (e.g., "Reply YES to confirm"),
        # but for this script, we'll implement the reset directly.
        for item in inventory_list:
            item['stock'] = item['initial_stock']
        save_inventory(data)
        return "🔄 Inventory has been reset to initial levels. Ready for a new day!"

    # 5. Optional Features
    if msg_lower == "order list":
        low_stock_items = [
            f"{item['item']} ({item['stock']} {item['unit']})" 
            for item in inventory_list if item['stock'] <= item['low_threshold']
        ]
        if low_stock_items:
            return "📋 Order List:\n" + "\n".join(low_stock_items)
        else:
            return "✅ No items currently on the order list. All good!"

    if msg_lower == "supplier contact":
        contacts = data.get('supplier_contacts', {})
        if contacts:
            lines = ["📞 Supplier Contacts:"]
            for supplier, contact in contacts.items():
                lines.append(f"{supplier}: {contact}")
            return "\n".join(lines)
        else:
            return "❌ No supplier contacts configured."

    if msg_lower == "menu stock check":
        return handle_menu_stock_check(data)

    # 6. Help/Fallback
    return (
        "👋 Hi! I'm the Smash Burgers Inventory Bot. How can I help?\n\n"
        "Try these commands:\n"
        "- `check inventory`\n"
        "- `add 10 buns` or `used 5 patties`\n"
        "- `daily report`\n"
        "- `order list`\n"
        "- `menu stock check`"
    )

# --- Mock WhatsApp Interaction (for testing) ---

if __name__ == "__main__":
    print("--- Smash Burgers Inventory Bot (Mock Console) ---")
    print("Type 'exit' to quit.")
    
    # Test initial state
    print("\n--- Initial State Test ---")
    print(process_message("check inventory"))
    
    # Start interactive loop
    while True:
        user_input = input("\nUser (WhatsApp): ")
        if user_input.lower() == 'exit':
            break
        
        response = process_message(user_input)
        print(f"Bot: {response}")


