import customtkinter as ctk
from core.style import Colors, Fonts, Metrics
from modules.dashboard.view import DashboardView
from modules.chatbot.view import ChatbotView
from modules.resume_analyzer.view import ResumeAnalyzerView
from modules.pdf_summarizer.view import PDFSummarizerView
from modules.sentiment.view import SentimentView
from modules.voice_assistant.view import VoiceAssistantView
from modules.notes_ai.view import NotesView
from modules.knowledge_base.view import KnowledgeBaseView
from modules.ocr.view import OCRView

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class NeuroDeskApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("NeuroDesk AI - Your Intelligent Productivity OS")
        self.geometry("1200x800")
        self.configure(fg_color=Colors.BACKGROUND)
        
        # Grid Layout: 1 row, 2 columns (sidebar, main content)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=Metrics.SIDEBAR_WIDTH, corner_radius=0, fg_color=Colors.SIDEBAR_BG)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(10, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="NeuroDesk AI", font=Fonts.TITLE, text_color=Colors.ACCENT)
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))
        
        # Sidebar Buttons
        self.nav_buttons = {}
        self.create_nav_button("Dashboard", 1)
        self.create_nav_button("AI Chatbot", 2)
        self.create_nav_button("Resume Analyzer", 3)
        self.create_nav_button("PDF Summarizer", 4)
        self.create_nav_button("Sentiment", 5)
        self.create_nav_button("Voice Assistant", 6)
        self.create_nav_button("Notes AI", 7)
        self.create_nav_button("Knowledge Base", 8)
        self.create_nav_button("OCR Scanner", 9)
        
        self.exit_btn = ctk.CTkButton(self.sidebar_frame, text="Exit", anchor="w", 
                            fg_color="transparent", text_color=Colors.ERROR, hover_color=Colors.CARD_BG,
                            font=Fonts.MAIN, command=self.destroy)
        self.exit_btn.grid(row=11, column=0, padx=20, pady=(10, 20), sticky="ew")
        
        # Main Content Area
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=Metrics.PADDING, pady=Metrics.PADDING)
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        # Views
        self.views = {
            "Dashboard": DashboardView(self.main_frame),
            "AI Chatbot": ChatbotView(self.main_frame),
            "Resume Analyzer": ResumeAnalyzerView(self.main_frame),
            "PDF Summarizer": PDFSummarizerView(self.main_frame),
            "Sentiment": SentimentView(self.main_frame),
            "Voice Assistant": VoiceAssistantView(self.main_frame),
            "Notes AI": NotesView(self.main_frame),
            "Knowledge Base": KnowledgeBaseView(self.main_frame),
            "OCR Scanner": OCRView(self.main_frame)
        }
        
        # Select default view
        self.select_view("Dashboard")

    def create_nav_button(self, name, row):
        btn = ctk.CTkButton(self.sidebar_frame, text=name, anchor="w", 
                            fg_color="transparent", text_color=Colors.TEXT_PRIMARY, 
                            font=Fonts.MAIN, hover_color=Colors.CARD_BG,
                            command=lambda n=name: self.select_view(n))
        btn.grid(row=row, column=0, padx=20, pady=5, sticky="ew")
        self.nav_buttons[name] = btn

    def select_view(self, name):
        # Update button colors
        for btn_name, btn in self.nav_buttons.items():
            if btn_name == name:
                btn.configure(fg_color=Colors.CARD_BG, text_color=Colors.ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=Colors.TEXT_PRIMARY)
                
        # Hide all views
        for view in self.views.values():
            view.place_forget()
        if hasattr(self, 'placeholder_label'):
            self.placeholder_label.place_forget()
            
        # Show selected view
        if name in self.views:
            view = self.views[name]
            view.place(relx=0, rely=0.05, relwidth=1, relheight=1)
            self.animate_view(view, 0.05)
        else:
            # Show placeholder for unimplemented views
            self.show_placeholder(name)

    def animate_view(self, view, current_rely):
        if current_rely > 0.001:
            # Ease out calculation
            current_rely -= 0.005
            view.place(relx=0, rely=current_rely, relwidth=1, relheight=1)
            self.after(16, lambda: self.animate_view(view, current_rely)) # ~60 FPS
        else:
            view.place(relx=0, rely=0.0, relwidth=1, relheight=1)

    def show_placeholder(self, name):
        # Simple placeholder label for missing views
        if hasattr(self, 'placeholder_label'):
            self.placeholder_label.destroy()
            
        self.placeholder_label = ctk.CTkLabel(self.main_frame, text=f"{name} Module\n(Coming Soon)", font=Fonts.TITLE, text_color=Colors.TEXT_SECONDARY)
        self.placeholder_label.place(relx=0, rely=0.05, relwidth=1, relheight=1)
        self.animate_view(self.placeholder_label, 0.05)

if __name__ == "__main__":
    app = NeuroDeskApp()
    app.mainloop()
