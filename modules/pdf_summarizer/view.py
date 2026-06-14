import customtkinter as ctk
from core.style import Fonts, Colors

class PDFSummarizerView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.title_label = ctk.CTkLabel(self, text="AI PDF Summarizer", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=2)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Left Panel (Upload & Controls)
        self.left_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        self.upload_btn = ctk.CTkButton(self.left_panel, text="Upload PDF", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, command=self.upload_pdf)
        self.upload_btn.pack(pady=20, padx=20, fill="x")
        
        self.options_lbl = ctk.CTkLabel(self.left_panel, text="Summary Options:", font=Fonts.SUBTITLE, text_color=Colors.TEXT_SECONDARY)
        self.options_lbl.pack(anchor="nw", padx=20, pady=(10, 5))
        
        self.bullet_switch = ctk.CTkSwitch(self.left_panel, text="Bullet Points", font=Fonts.MAIN, progress_color=Colors.ACCENT)
        self.bullet_switch.pack(anchor="nw", padx=20, pady=5)
        
        # Right Panel (Output)
        self.right_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.right_panel.grid(row=0, column=1, sticky="nsew")
        # Header inside Right Panel for Export button
        self.right_header = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.right_header.pack(fill="x", padx=10, pady=(10, 0))
        
        # Export Button
        self.export_btn = ctk.CTkButton(self.right_header, text="Export Summary", font=Fonts.MAIN, fg_color=Colors.BACKGROUND, hover_color=Colors.SIDEBAR_BG, text_color=Colors.TEXT_PRIMARY, width=120, height=30, command=self.export_summary)
        self.export_btn.pack(side="right")
        
        # Output Area
        self.output_text = ctk.CTkTextbox(self.right_panel, font=Fonts.MAIN, fg_color="transparent", text_color=Colors.TEXT_PRIMARY, wrap="word")
        self.output_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.output_text.insert("0.0", "Upload a document to see the AI-generated summary here...")

    def export_summary(self):
        import tkinter.filedialog as fd
        text = self.output_text.get("0.0", "end").strip()
        if not text or "Upload a document" in text:
            return
            
        file_path = fd.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("Markdown Files", "*.md")])
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(text)

    def upload_pdf(self):
        import tkinter.filedialog as fd
        import threading
        
        file_path = fd.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if not file_path:
            return
            
        self.output_text.delete("0.0", "end")
        self.output_text.insert("0.0", f"Extracting text from {file_path.split('/')[-1]}...\n\n")
        
        def process_pdf():
            try:
                import pdfplumber
                text = ""
                with pdfplumber.open(file_path) as pdf:
                    # Read up to first 5 pages to save LLM context
                    num_pages = min(5, len(pdf.pages))
                    for i in range(num_pages):
                        extracted = pdf.pages[i].extract_text()
                        if extracted:
                            text += extracted + "\n"
                        
                if not text.strip():
                    self.after(0, lambda: self.output_text.insert("end", "Could not extract text. PDF might be an image/scanned."))
                    return
                    
                self.after(0, lambda: self.output_text.insert("end", "Generating summary using local LLM...\n\n"))
                
                from utils.llm_engine import llm
                
                prompt = "Summarize the following document text. Highlight the main topics.\n\n"
                if self.bullet_switch.get() == 1:
                    prompt = "Summarize the following document text into key bullet points.\n\n"
                    
                # Limit text to ~2000 chars to avoid overwhelming local LLM context window
                prompt += text[:2000]
                
                def handle_summary(summary):
                    self.after(0, lambda: self.output_text.insert("end", f"--- AI Summary ---\n{summary}"))
                    
                llm.generate_response(prompt, handle_summary)
                
            except Exception as e:
                from core.utils import show_error_popup
                self.after(0, lambda e=e: show_error_popup("Summary Error", f"An error occurred while generating the summary:\n\n{e}"))
                self.after(0, lambda: self.output_text.delete("0.0", "end"))
                
        threading.Thread(target=process_pdf, daemon=True).start()
