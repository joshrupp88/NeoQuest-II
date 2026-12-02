import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import math
import json
import requests

def Initiate(root:tk.Tk, npc_id:str):
    global PROXY_URL
    PROXY_URL = "https://sdlstreider-neoquest-ii-proxy-server.hf.space/npc-chat"
    
    # Import the library of NPC data as the dictionary npc_lib
    global npc_lib
    with open('assets/npc_lib.json', 'r') as file:
        npc_lib = json.load(file)
    
    # Set the general instructions for all NPCs of this world
    global general_instructions
    general_instructions = (
        "You exist in a fictional world and don't know anything about the real world or current events. "
        "If asked about any real-world events, places, or concepts that wouldn't fit in this fictional medieval world, act confused. "
        "The person you are talking to is a young adventurer named Rohane and he is exploring the world and doing good wherever he can. "
        "You are talking to Rohane in person, not via letter or any other long distance method. "
        "Limit your answers to a few sentences or less, unless you are someone who talks a lot. "
    )

    # Collect the npc's dictionary of data from the npc_lib
    npc = npc_lib[npc_id]
    
    # Assign the region variable to denote what region this NPC is from
    region = npc["region"]

    global npc_config
    npc_config = {
        "model": "gpt-5.2",
        "temperature": npc["temperature"],
        "instructions": general_instructions + " ".join(npc_lib[region]["instructions"]) + " ".join(npc["instructions"])
    }

    # Initiate the world_events variable which will track major world updates like copmleted mainline
    # quests and other things that the NPCs should know about and incorporate into conversation
    """THIS NEEDS TO BE SET UP AS A FILE, NOT AN INTERNAL VARIABLE SO THAT IT CAN BE UPDATED AND SAVED IN BETWEEN GAME SESSIONS"""
    global world_events
    world_events = []

    # Create the conversation GUI and pass the npc data as a dictionary
    CreateChatbotFrame(root, npc)
    
    return


def CreateChatbotFrame(root:tk.Tk, npc:dict, width=750, height=700):
    """Create a chatbot conversation frame"""
    # Set the conversation to active. This variable is monitored and when it changes to false,
    # the conversation window is closed via the CloseChatWindow() function
    global conversation_active
    conversation_active = tk.BooleanVar()
    conversation_active.set(True)
    
    # Prep the background image
    path = "assets\\textured_black_bg.png"
    bg_image_raw = Image.open(path).resize((425, 425), Image.Resampling.LANCZOS)
    global bg_image
    bg_image = ImageTk.PhotoImage(bg_image_raw)

    # Main container frame
    chat_frame = tk.Frame(root, bg="#2b2b2b", highlightbackground="#ccb414", 
                          highlightthickness=2)
    chat_frame.place(relx=0.5, rely=0.5, width=width, height=height, anchor="center")
    chat_frame.focus_set() # removes focus from ui_frame to prevent moving during conversation

    # Add textured background labels
    bg_width = math.ceil(width/2)
    bg_height = math.ceil(height/2)
    global bg_label_1, bg_label_2, bg_label_3, bg_label_4
    bg_label_1 = tk.Label(chat_frame, image=bg_image, borderwidth=0)
    bg_label_2 = tk.Label(chat_frame, image=bg_image, borderwidth=0)
    bg_label_3 = tk.Label(chat_frame, image=bg_image, borderwidth=0)
    bg_label_4 = tk.Label(chat_frame, image=bg_image, borderwidth=0)
    bg_label_1.place(relx=0, rely=0, width=bg_width, height=bg_height)
    bg_label_2.place(relx=0.5, rely=0, width=bg_width-2, height=bg_height)
    bg_label_3.place(relx=0.5, rely=0.5, width=bg_width-2, height=bg_height-2)
    bg_label_4.place(relx=0, rely=0.5, width=bg_width, height=bg_height-2)

    # Create top of frame info panel
    info_panel = tk.Label(chat_frame, bg="#3b3b3b", highlightthickness=2,
                          highlightbackground="#ccb414", highlightcolor="#ccb414")
    info_panel.place(x=15, y=15, width=width-32, height=120)

    # Create exit button and place on info panel
    exit_button = tk.Button(chat_frame, bg="#7B1515", fg="white", text="Leave Conversation",
                            highlightthickness=1, highlightbackground="#000000", anchor="w",
                            highlightcolor="#000000", font=("Batang", 9, "bold"),
                            command=lambda: CloseChatWindow(npc, chat_frame))
    exit_button.place(x=width-145, y=20, width=123, height=30)

    """ADD NPC INFO TO INFO PANEL HERE"""

    # Create display area as a text box
    display_area = tk.Text(chat_frame, bg="#3b3b3b", fg="white", font=("Batang", 9),
                           state="disabled", wrap=tk.WORD, padx=10, pady=10,
                           highlightbackground="#ccb414", highlightcolor="#ccb414",
                           highlightthickness=2)

    # Define font tags for the display area
    display_area.tag_configure("bold", font=("Batang", 9, "bold"))
    display_area.tag_configure("italic", font=("Batang", 9, "italic"))
    display_area.tag_configure("normal", font=("Batang", 9, "normal"))

    # Configure the scrollbar style in preparation for creating the scrollbar
    style = ttk.Style()
    style.theme_use('clam')  # Use 'clam' theme for better customization
    style.configure("Custom.Vertical.TScrollbar",
                    background="#5c5c5c",
                    troughcolor="#3b3b3b",
                    bordercolor="#1a1a1a",
                    borderwidth=1,
                    lightcolor="#bababa",
                    darkcolor="#1a1a1a",
                    padding=0,
                    relief="flat",
                    gripcount=3)
    # Map colors for different states
    style.map("Custom.Vertical.TScrollbar",
              background=[("active", "#7c7c7c"),            # Color when hovering
                          ("pressed", "#5c5c5c")],          # Color when clicked
              troughcolor=[("active", "#3b3b3b"),           # Trough stays same on hover
                           ("pressed", "#3b3b3b"),          # Trough stays same on press
                           ("focus", "#3b3b3b")],           # Trough stays same on focus
              focuscolor="#3b3b3b")                         # Focus ring color (same as trough)

    # Create ttk scrollbar
    scrollbar = ttk.Scrollbar(chat_frame, command=display_area.yview, orient="vertical",
                            style="Custom.Vertical.TScrollbar")
    
    # Set the display area to look to the scroll bar for yscroll
    display_area.config(yscrollcommand=scrollbar.set)

    # Place the display area and scrollbar
    display_area.place(x=15, y=150, width=width-32, height=height-250)
    scrollbar.place(x=width-34, y=152, width=15, height=height-255)
    
    # Create and place the input text box
    input_entry = tk.Text(chat_frame, bg="#3b3b3b", fg="white", padx=5, pady=5,
                     font=("Batang", 9), wrap="word", highlightthickness=2,
                     highlightbackground="#ccb414", highlightcolor="#ccb414")
    input_entry.place(x=15, y=height-80, width=width-110, height=60)
    
    # Create a text hint placeholder for the input text box and define functionality for
    # showing and hiding the hint text
    global hint_text
    hint_text = "Type your message..."
    input_entry.insert("1.0", hint_text)
    input_entry.tag_add("hint_text", "1.0", "end")
    input_entry.tag_configure("hint_text", foreground="#777777")

    def remove_placeholder(event):
        if input_entry.get("1.0", "end-1c") == hint_text:
            input_entry.delete("1.0", "end")
            input_entry.tag_remove("hint_text", "1.0", "end")
            input_entry.config(fg="white")

    def add_placeholder(event):
        if input_entry.get("1.0", "end-1c").strip() == "":
            input_entry.insert("1.0", hint_text)
            input_entry.tag_add("hint_text", "1.0", "end")
            input_entry.config(fg="white")

    input_entry.bind("<FocusIn>", remove_placeholder)
    input_entry.bind("<FocusOut>", add_placeholder)

    # Create and place the send button
    send_button = tk.Button(chat_frame, text="Send", bg="#1f709f", fg="white",
                           font=("Batang", 9, "bold"), width=8,
                           command=lambda: SendMessage(input_entry, display_area, npc))
    send_button.place(x=width-85, y=height-80, width=70, height=60)
    
    # Bind Enter key to send or Shift + Enter to newline
    input_entry.bind("<Shift-Return>", lambda event: input_entry.insert(tk.INSERT, "\n") or "break")
    input_entry.bind("<Return>", lambda event: SendMessage(input_entry, display_area, npc) or "break")

    # Get and display NPC greeting
    npc_greeting = GetNPCGreeting(npc)
    display_area.config(state="normal")
    display_area.insert(tk.END, f"{npc["name"]}:\n\n", "bold")
    display_area.insert(tk.END, f"{npc_greeting}\n\n", "italic")
    display_area.config(state="disabled")
    display_area.see(tk.END)

    return


def SendMessage(input_entry, display_area, npc):
    user_message = input_entry.get("1.0", "end-1c").strip()
    
    # Do nothing if the text entry box is empty or only contains the hint text
    if not user_message or user_message == hint_text:
        return
    
    # Clear input
    input_entry.delete("1.0", tk.END)

    # Display user message
    display_area.config(state="normal")
    display_area.insert(tk.END, "You:\n\n", "bold")
    display_area.insert(tk.END, f"{user_message}\n\n", "italic")
    display_area.config(state="disabled")
    display_area.see(tk.END)
    

    # Add user message to chat history
    npc["chat_history"].append({"role": "user", "content": user_message})

    # Get NPC response and add to chat history
    npc_response = GetNPCResponse(npc)
    npc["chat_history"].append({"role": "assistant", "content": npc_response})

    # Display NPC response
    display_area.config(state="normal")
    display_area.insert(tk.END, f"{npc["name"]}:\n\n", "bold")
    display_area.insert(tk.END, f"{npc_response}\n\n", "italic")
    display_area.config(state="disabled")
    display_area.see(tk.END)


def GetNPCGreeting(npc):
    # Check if there is any conversation history with this NPC. If not, use the default first greeting
    if npc["chat_history"]:
        # Create the payload to send to the proxy server for the LLM
        payload = {
            "config": npc_config,
            "history": npc["chat_history"]
        }

        # Try sending the request to the proxy server and return the error if it fails
        try:
            greeting = requests.post(PROXY_URL, json=payload)

            # Check if the request was successful before proceeding to parse the response from the proxy server
            if greeting.status_code == 200:
                reply = greeting.json().get("reply")
                # Add the NPC's reply to history so it remembers what it said
                npc["chat_history"].append({"role": "assistant", "content": reply})
                return reply
            else:
                # This will print the HTML/Text error from the proxy server
                return f"Server Error {greeting.status_code}: {greeting.text}"
                
        except Exception as e:
            return f"Request failed: {e}"
        
    # Use default first greeting if no chat history exists
    else:
        greeting = npc["first_greeting"]
        # Add NPC greeting to chat history
        npc["chat_history"].append({"role": "assistant", "content": greeting})

    return greeting


def GetNPCResponse(npc):
    # Create the payload to send to the proxy server for the LLM
    payload = {
        "config": npc_config,
        "history": npc["chat_history"]
    }
    
    # Try sending the request to the proxy server and return the error if it fails
    try:
        response = requests.post(PROXY_URL, json=payload)

        # Check if the request was successful before proceeding to parse the response
        if response.status_code == 200:
            reply = response.json().get("reply")
            return reply
        else:
            # This will print the HTML/Text error from the proxy server
            return f"Server Error {response.status_code}: {response.text}"
    
    except Exception as e:
        return f"Request failed: {e}"


def CloseChatWindow(npc, chat_frame):
    # Add a system message to chat history stating that the conversation ended
    conv_end = "[Previous conversation ended. Starting a new conversation with this NPC.]"
    npc["chat_history"].append({"role": "system", "content": conv_end})
    
    # Update the npc_lib with the NPC's new chat history, then write to the json file
    npc_lib[npc["name"].lower()] = npc
    with open('assets/npc_lib.json', 'w') as file:
        json.dump(npc_lib, file, indent=4)

    # Update the conversation_active variable to False so that the main code can resume, then destroy the chat GUI
    conversation_active.set(False)
    for widget in chat_frame.place_slaves():
        widget.destroy()
    chat_frame.destroy()
    return