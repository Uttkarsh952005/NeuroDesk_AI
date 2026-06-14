import customtkinter as ctk
from core.style import Fonts, Colors

class DashboardView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        # Title
        self.title_label = ctk.CTkLabel(self, text="Dashboard", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        # Fetch stats from DB
        from database.db_manager import db
        stats = db.get_dashboard_stats()
        total_notes = stats["total_notes"]
        total_prompts = stats["user_prompts"]
        
        # Grid for cards
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.pack(fill="x", expand=False)
        self.cards_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Card 1
        self.card1 = self.create_card(self.cards_frame, "Total AI Prompts", str(total_prompts), 0, 0)
        self.card2 = self.create_card(self.cards_frame, "Notes Saved", str(total_notes), 0, 1)
        self.card3 = self.create_card(self.cards_frame, "System Health", "Online", 0, 2)
        
        # Chart Placeholder or System Info
        self.info_frame = ctk.CTkFrame(self, fg_color=Colors.CARD_BG, corner_radius=10)
        self.info_frame.pack(fill="both", expand=True, pady=(20, 0))
        
        info_text = f"Welcome to NeuroDesk AI!\n\nYou have saved {total_notes} notes and sent {total_prompts} messages to the AI.\n\nAll systems are fully operational."
        self.chart_label = ctk.CTkLabel(self.info_frame, text=info_text, font=Fonts.MAIN, text_color=Colors.TEXT_SECONDARY, justify="center")
        self.chart_label.place(relx=0.5, rely=0.5, anchor="center")

    def create_card(self, parent, title, value, row, col):
        card = ctk.CTkFrame(parent, fg_color=Colors.CARD_BG, corner_radius=10)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        title_lbl = ctk.CTkLabel(card, text=title, font=Fonts.MAIN, text_color=Colors.TEXT_SECONDARY)
        title_lbl.pack(pady=(15, 5), padx=20, anchor="w")
        
        value_lbl = ctk.CTkLabel(card, text=value, font=Fonts.TITLE, text_color=Colors.ACCENT)
        value_lbl.pack(pady=(0, 15), padx=20, anchor="w")
        
        return card
