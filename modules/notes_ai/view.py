import customtkinter as ctk
from core.style import Fonts, Colors

class NotesView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.title_label = ctk.CTkLabel(self, text="Notes AI", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=3)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Left Panel (Note List)
        self.left_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.left_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        self.new_note_btn = ctk.CTkButton(self.left_panel, text="+ New Note", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, command=self.create_new_note)
        self.new_note_btn.pack(pady=20, padx=20, fill="x")
        
        self.notes_list = ctk.CTkScrollableFrame(self.left_panel, fg_color="transparent")
        self.notes_list.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Right Panel (Editor)
        self.right_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.right_panel.grid(row=0, column=1, sticky="nsew")
        
        self.editor_toolbar = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.editor_toolbar.pack(fill="x", padx=20, pady=20)

        self.editor_title = ctk.CTkEntry(self.editor_toolbar, placeholder_text="Note Title...", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY, fg_color="transparent", border_width=0)
        self.editor_title.pack(side="left", fill="x", expand=True)
        
        self.export_btn = ctk.CTkButton(self.editor_toolbar, text="Export", font=Fonts.MAIN, fg_color=Colors.BACKGROUND, hover_color=Colors.SIDEBAR_BG, text_color=Colors.TEXT_PRIMARY, width=80, command=self.export_note)
        self.export_btn.pack(side="right", padx=(10, 0))
        
        self.save_btn = ctk.CTkButton(self.editor_toolbar, text="Save Note", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, width=100, command=self.save_note)
        self.save_btn.pack(side="right")
        
        self.editor_text = ctk.CTkTextbox(self.right_panel, font=Fonts.MAIN, fg_color="transparent", text_color=Colors.TEXT_SECONDARY, wrap="word")
        self.editor_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        self.ai_btn = ctk.CTkButton(self.right_panel, text="✨ Summarize with AI", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, command=self.summarize_note)
        self.ai_btn.pack(side="bottom", padx=20, pady=20)
        
        self.current_note_id = None
        self.load_notes_list()

    def export_note(self):
        import tkinter.filedialog as fd
        title = self.editor_title.get().strip() or "Untitled_Note"
        text = self.editor_text.get("0.0", "end").strip()
        if not text:
            return
            
        file_path = fd.asksaveasfilename(initialfile=f"{title}.txt", defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("Markdown Files", "*.md")])
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(text)

    def load_notes_list(self):
        # Clear existing
        for widget in self.notes_list.winfo_children():
            widget.destroy()
            
        from database.db_manager import db
        notes = db.get_all_notes()
        
        for note in notes:
            btn = ctk.CTkButton(self.notes_list, text=note['title'] or "Untitled", anchor="w", fg_color="transparent", text_color=Colors.TEXT_SECONDARY, hover_color=Colors.BACKGROUND, command=lambda n=note: self.open_note(n))
            btn.pack(fill="x", pady=2)

    def create_new_note(self):
        self.current_note_id = None
        self.editor_title.delete(0, "end")
        self.editor_text.delete("0.0", "end")

    def open_note(self, note):
        self.current_note_id = note['id']
        self.editor_title.delete(0, "end")
        self.editor_title.insert(0, note['title'] or "")
        self.editor_text.delete("0.0", "end")
        self.editor_text.insert("0.0", note['content'] or "")

    def save_note(self):
        from database.db_manager import db
        title = self.editor_title.get()
        content = self.editor_text.get("0.0", "end").strip()
        
        if self.current_note_id:
            db.update_note(self.current_note_id, title, content)
        else:
            self.current_note_id = db.add_note(title, content)
            
        self.load_notes_list()

    def summarize_note(self):
        content = self.editor_text.get("0.0", "end").strip()
        if not content:
            return
            
        from utils.llm_engine import llm
        
        def handle_summary(summary):
            self.after(0, lambda: self.editor_text.insert("end", f"\n\n--- AI Summary ---\n{summary}"))
            
        llm.generate_response(f"Summarize the following text in bullet points:\n\n{content}", handle_summary)
