import customtkinter as ctk
from core.style import Fonts, Colors

class OCRView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.title_label = ctk.CTkLabel(self, text="OCR Image Scanner", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Left Panel (Image)
        self.image_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.image_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        self.upload_btn = ctk.CTkButton(self.image_panel, text="Upload Image", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, command=self.upload_image)
        self.upload_btn.pack(pady=20, padx=20, fill="x")
        
        self.img_placeholder = ctk.CTkLabel(self.image_panel, text="[ Image Preview ]", font=Fonts.SUBTITLE, text_color=Colors.TEXT_SECONDARY)
        self.img_placeholder.pack(expand=True)
        
        # Right Panel (Extracted Text)
        self.text_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.text_panel.grid(row=0, column=1, sticky="nsew")
        
        self.header_frame = ctk.CTkFrame(self.text_panel, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        self.text_lbl = ctk.CTkLabel(self.header_frame, text="Extracted Text:", font=Fonts.SUBTITLE, text_color=Colors.TEXT_PRIMARY)
        self.text_lbl.pack(side="left")
        
        self.copy_btn = ctk.CTkButton(self.header_frame, text="Copy", font=Fonts.SMALL, width=60, height=28, fg_color=Colors.BACKGROUND, hover_color=Colors.SIDEBAR_BG)
        self.copy_btn.pack(side="right", padx=(5, 0))
        
        self.export_btn = ctk.CTkButton(self.header_frame, text="Export (.txt)", font=Fonts.SMALL, width=80, height=28, fg_color=Colors.BACKGROUND, hover_color=Colors.SIDEBAR_BG, command=self.export_text)
        self.export_btn.pack(side="right")
        
        self.extracted_text = ctk.CTkTextbox(self.text_panel, font=Fonts.MAIN, fg_color="transparent", text_color=Colors.TEXT_PRIMARY, wrap="word")
        self.extracted_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.extracted_text.insert("0.0", "AI-extracted text will appear here...")
        
    def export_text(self):
        import tkinter.filedialog as fd
        text = self.extracted_text.get("0.0", "end").strip()
        if not text or "AI-extracted text will appear here" in text:
            return
            
        file_path = fd.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(text)
        
    def upload_image(self):
        import tkinter.filedialog as fd
        from PIL import Image, ImageTk
        import threading
        
        file_path = fd.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
        if not file_path:
            return
            
        # Update Image Preview
        try:
            img = Image.open(file_path)
            img.thumbnail((300, 300))
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.img_placeholder.configure(image=ctk_img, text="")
        except Exception as e:
            self.img_placeholder.configure(text=f"Error loading image: {e}")
            return
            
        self.extracted_text.delete("0.0", "end")
        self.extracted_text.insert("0.0", "Extracting text using AI models. This may take a moment...\n")
        
        def process_ocr():
            text = ""
            try:
                # Try EasyOCR first (best quality, heavy)
                try:
                    import easyocr
                    reader = easyocr.Reader(['en'])
                    results = reader.readtext(file_path)
                    text = "\n".join([res[1] for res in results])
                except ImportError:
                    # Fallback to Tesseract
                    import pytesseract
                    from PIL import Image
                    
                    # Configure path for Windows winget installation
                    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
                    
                    self.after(0, lambda: self.extracted_text.insert("end", "[System] EasyOCR not installed. Falling back to pytesseract...\n\n"))
                    text = pytesseract.image_to_string(Image.open(file_path))
                    
                self.after(0, lambda: self.extracted_text.delete("0.0", "end"))
                if not text.strip():
                    self.after(0, lambda: self.extracted_text.insert("0.0", "No text found in image."))
                else:
                    self.after(0, lambda: self.extracted_text.insert("0.0", text))
                    
            except Exception as e:
                # Provide a clean error message if Tesseract binary isn't installed
                if "tesseract is not installed" in str(e).lower():
                    error_msg = "Tesseract engine not found on your system.\n\nTo use the OCR scanner, you must install the Tesseract binary:\n1. Download from: https://github.com/UB-Mannheim/tesseract/wiki\n2. Install it on your computer.\n3. Restart this app."
                else:
                    error_msg = f"OCR failed: {e}\n\n(Tip: Run `pip install easyocr` or install Tesseract)"
                
                from core.utils import show_error_popup
                self.after(0, lambda msg=error_msg: show_error_popup("OCR Error", msg))
                self.after(0, lambda: self.extracted_text.delete("0.0", "end"))
                
        threading.Thread(target=process_ocr, daemon=True).start()
