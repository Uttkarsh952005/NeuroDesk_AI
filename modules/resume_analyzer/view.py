import customtkinter as ctk
from core.style import Fonts, Colors

class ResumeAnalyzerView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.title_label = ctk.CTkLabel(self, text="Resume Analyzer (ATS)", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        # Upload Area
        self.upload_frame = ctk.CTkFrame(self, fg_color=Colors.CARD_BG, corner_radius=10, height=150)
        self.upload_frame.pack(fill="x", pady=(0, 20))
        self.upload_frame.pack_propagate(False)
        
        self.upload_btn = ctk.CTkButton(self.upload_frame, text="Upload PDF / DOCX", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, command=self.upload_file)
        self.upload_btn.place(relx=0.5, rely=0.5, anchor="center")
        
        # Results Area
        self.results_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.results_frame.pack(fill="both", expand=True)
        
        # Mock Results
        self.score_card = self.create_result_card("ATS Compatibility Score", "Pending...")
        self.skills_card = self.create_result_card("Extracted Skills", "Pending...")
        self.missing_card = self.create_result_card("Missing Keywords", "Pending...")
        
    def create_result_card(self, title, initial_value):
        card = ctk.CTkFrame(self.results_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        card.pack(fill="x", pady=(0, 10))
        
        title_lbl = ctk.CTkLabel(card, text=title, font=Fonts.SUBTITLE, text_color=Colors.TEXT_SECONDARY)
        title_lbl.pack(anchor="nw", padx=15, pady=(10, 5))
        
        val_lbl = ctk.CTkLabel(card, text=initial_value, font=Fonts.MAIN, text_color=Colors.TEXT_PRIMARY, justify="left", wraplength=700)
        val_lbl.pack(anchor="nw", padx=15, pady=(0, 10))
        
        return val_lbl

    def upload_file(self):
        import tkinter.filedialog as fd
        import threading
        
        file_path = fd.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if not file_path:
            return
            
        self.score_card.configure(text="Analyzing...", text_color=Colors.TEXT_PRIMARY)
        self.skills_card.configure(text="Extracting...")
        self.missing_card.configure(text="Analyzing...")
        
        def process_resume():
            try:
                import pdfplumber
                text = ""
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text += extracted + "\n"
                        
                if not text.strip():
                    self.after(0, lambda: self.score_card.configure(text="Error", text_color=Colors.ERROR))
                    self.after(0, lambda: self.skills_card.configure(text="Could not extract text. Ensure it is a text-based PDF."))
                    return
                    
                # Basic skill extraction using keyword matching (since spaCy is heavy)
                skills_db = ["Python", "Java", "C++", "React", "Node.js", "Docker", "AWS", "SQL", "Machine Learning", "NLP", "Git", "Kubernetes", "Linux", "TensorFlow", "PyTorch"]
                found_skills = [s for s in skills_db if s.lower() in text.lower()]
                missing_skills = [s for s in skills_db if s not in found_skills][:5] # Show top 5 missing
                
                score = int((len(found_skills) / len(skills_db)) * 100)
                
                self.after(0, lambda: self.score_card.configure(text=f"{score} / 100", text_color=Colors.SUCCESS if score > 50 else Colors.ERROR))
                self.after(0, lambda: self.skills_card.configure(text=", ".join(found_skills) if found_skills else "None Found"))
                self.after(0, lambda: self.missing_card.configure(text=", ".join(missing_skills), text_color=Colors.ERROR))
                
            except Exception as e:
                self.after(0, lambda e=e: self.score_card.configure(text="Error", text_color=Colors.ERROR))
                self.after(0, lambda e=e: self.skills_card.configure(text=f"Failed: {e}"))
                
        threading.Thread(target=process_resume, daemon=True).start()
