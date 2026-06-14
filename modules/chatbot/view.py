import customtkinter as ctk
from core.style import Fonts, Colors

class ChatbotView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        # Title
        self.title_label = ctk.CTkLabel(self, text="AI Chatbot", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 10))
        
        # Chat History Area
        self.chat_history = ctk.CTkScrollableFrame(self, fg_color=Colors.CARD_BG, corner_radius=10)
        self.chat_history.pack(fill="both", expand=True, pady=(10, 10))
        
        # Initial greeting or load history
        from database.db_manager import db
        history = db.get_chat_history()
        
        if not history:
            self.add_message("System", "Hello! I am NeuroDesk AI. How can I help you today?")
            db.add_chat_message("System", "Hello! I am NeuroDesk AI. How can I help you today?")
        else:
            for msg in history:
                self.add_message(msg['sender'], msg['message'])
        
        # Input Area
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(fill="x", pady=(0, 10))
        
        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Type your message here...", font=Fonts.MAIN, height=40)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry.bind("<Return>", self.send_message)
        
        self.send_btn = ctk.CTkButton(self.input_frame, text="Send", font=Fonts.MAIN, fg_color=Colors.ACCENT, hover_color=Colors.ACCENT_HOVER, text_color=Colors.BACKGROUND, width=80, height=40, command=self.send_message)
        self.send_btn.pack(side="right")

    def add_message(self, sender, text):
        # Create distinct chat bubbles
        bg_color = Colors.BACKGROUND if sender == "User" else Colors.SIDEBAR_BG
        msg_frame = ctk.CTkFrame(self.chat_history, fg_color=bg_color, corner_radius=15)
        
        if sender == "User":
            msg_frame.pack(fill="x", pady=10, padx=(100, 10)) # Align right
        else:
            msg_frame.pack(fill="x", pady=10, padx=(10, 100)) # Align left
        
        color = Colors.ACCENT if sender == "User" else Colors.SUCCESS
        if sender == "System": color = Colors.TEXT_SECONDARY
        
        sender_lbl = ctk.CTkLabel(msg_frame, text=f"{sender}", font=Fonts.SUBTITLE, text_color=color)
        sender_lbl.pack(anchor="ne" if sender == "User" else "nw", padx=15, pady=(10, 0))
        
        text_lbl = ctk.CTkLabel(msg_frame, text=text, font=Fonts.MAIN, text_color=Colors.TEXT_SECONDARY, justify="left", wraplength=500)
        text_lbl.pack(anchor="ne" if sender == "User" else "nw", padx=15, pady=(0, 10))

    def send_message(self, event=None):
        text = self.entry.get()
        if text.strip():
            self.add_message("User", text)
            self.entry.delete(0, "end")
            
            from database.db_manager import db
            db.add_chat_message("User", text)
            
            # Start empty bubble for typing effect
            self.add_message("NeuroDesk", "Typing...")
            self.current_response = ""
            
            from utils.llm_engine import llm
            
            def callback(chunk, is_final):
                if chunk:
                    self.current_response += chunk
                
                # Safe thread update
                self.after(0, lambda: self.update_last_message(self.current_response))
                
                if is_final:
                    db.add_chat_message("NeuroDesk", self.current_response)
                
            llm.generate_response(text, callback, stream=True)

    def update_last_message(self, new_text):
        if self.chat_history.winfo_children():
            last_msg_frame = self.chat_history.winfo_children()[-1]
            if last_msg_frame.winfo_children():
                text_lbl = last_msg_frame.winfo_children()[-1]
                text_lbl.configure(text=new_text)
