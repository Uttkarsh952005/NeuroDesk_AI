import customtkinter as ctk
from core.style import Fonts, Colors

class KnowledgeBaseView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.title_label = ctk.CTkLabel(self, text="Knowledge Base (RAG)", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        self.search_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.search_frame.pack(fill="x", pady=(0, 20))
        
        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Ask a question from your documents...", font=Fonts.MAIN, height=40)
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.search_btn = ctk.CTkButton(self.search_frame, text="Search", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, width=100, height=40)
        self.search_btn.pack(side="right")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(1, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Left Panel (Documents)
        self.docs_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.docs_panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        self.upload_btn = ctk.CTkButton(self.docs_panel, text="Upload to Knowledge Base", font=Fonts.MAIN, fg_color=Colors.CARD_BG, border_color=Colors.ACCENT, border_width=1, text_color=Colors.ACCENT, hover_color=Colors.BACKGROUND, command=self.upload_doc)
        self.upload_btn.pack(pady=20, padx=20, fill="x")
        
        self.docs_list = ctk.CTkScrollableFrame(self.docs_panel, fg_color="transparent")
        self.docs_list.pack(fill="both", expand=True, padx=10, pady=(0, 10))
            
        # Right Panel (Answer)
        self.ans_panel = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD_BG, corner_radius=10)
        self.ans_panel.grid(row=0, column=1, sticky="nsew")
        
        self.ans_lbl = ctk.CTkLabel(self.ans_panel, text="AI Response:", font=Fonts.SUBTITLE, text_color=Colors.TEXT_PRIMARY)
        self.ans_lbl.pack(anchor="nw", padx=20, pady=(20, 10))
        
        self.ans_text = ctk.CTkTextbox(self.ans_panel, font=Fonts.MAIN, fg_color="transparent", text_color=Colors.TEXT_SECONDARY, wrap="word")
        self.ans_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.ans_text.insert("0.0", "System: Ready for queries.")
        
        # RAG State
        self.documents = []
        self.search_btn.configure(command=self.search_kb)
        
    def upload_doc(self):
        import tkinter.filedialog as fd
        import threading
        
        file_path = fd.askopenfilename(filetypes=[("Text/PDF", "*.pdf *.txt")])
        if not file_path:
            return
            
        filename = file_path.split('/')[-1]
        
        def process_upload():
            try:
                # Simple text extraction for demo purposes
                text = ""
                if file_path.endswith('.pdf'):
                    import pdfplumber
                    with pdfplumber.open(file_path) as pdf:
                        # Limit to 3 pages for speed
                        for page in pdf.pages[:3]:
                            extracted = page.extract_text()
                            if extracted:
                                text += extracted + "\n"
                else:
                    with open(file_path, "r", encoding="utf-8") as f:
                        text = f.read()
                        
                self.documents.append({"name": filename, "content": text})
                
                def update_ui():
                    lbl = ctk.CTkLabel(self.docs_list, text=f"📄 {filename}", font=Fonts.MAIN, text_color=Colors.TEXT_SECONDARY, anchor="w")
                    lbl.pack(fill="x", pady=5)
                    self.ans_text.insert("end", f"\n[System] Added {filename} to knowledge base.")
                    
                self.after(0, update_ui)
                
            except Exception as e:
                self.after(0, lambda e=e: self.ans_text.insert("end", f"\n[Error] Failed to read {filename}: {e}"))
                
        threading.Thread(target=process_upload, daemon=True).start()

    def search_kb(self):
        query = self.search_entry.get().strip()
        if not query or not self.documents:
            self.ans_text.insert("end", "\n[System] Please enter a query and ensure documents are uploaded.")
            return
            
        self.ans_text.insert("end", f"\n\nUser: {query}\nSearching Knowledge Base...\n")
        
        try:
            # Try to use FAISS and SentenceTransformers if installed
            try:
                from sentence_transformers import SentenceTransformer
                import faiss
                import numpy as np
                
                model = SentenceTransformer('all-MiniLM-L6-v2')
                
                # Create chunks
                chunks = []
                for doc in self.documents:
                    words = doc['content'].split()
                    for i in range(0, len(words), 100):
                        chunk_text = " ".join(words[i:i+100])
                        chunks.append(chunk_text)
                        
                embeddings = model.encode(chunks)
                dimension = embeddings.shape[1]
                index = faiss.IndexFlatL2(dimension)
                index.add(embeddings.astype('float32'))
                
                query_vector = model.encode([query]).astype('float32')
                D, I = index.search(query_vector, 2) # Get top 2 chunks
                
                context = "\n".join([chunks[i] for i in I[0]])
                
            except ImportError:
                # Fallback to keyword matching if heavy ML not installed
                self.ans_text.insert("end", "[System] FAISS/SentenceTransformers not installed. Falling back to keyword search.\n")
                
                query_terms = set(query.lower().split())
                chunks = []
                for doc in self.documents:
                    words = doc['content'].split()
                    for i in range(0, len(words), 100):
                        chunks.append(" ".join(words[i:i+100]))
                        
                # Score chunks by number of overlapping words
                scored_chunks = []
                for chunk in chunks:
                    chunk_terms = set(chunk.lower().split())
                    score = len(query_terms.intersection(chunk_terms))
                    scored_chunks.append((score, chunk))
                    
                scored_chunks.sort(key=lambda x: x[0], reverse=True)
                
                # Take top 2 chunks, or if score is 0 just take first chunk as fallback
                if scored_chunks and scored_chunks[0][0] > 0:
                    context = "\n".join([c[1] for c in scored_chunks[:2]])
                else:
                    context = "\n".join([c[1] for c in chunks[:2]]) if chunks else ""
            
            if not context.strip():
                context = "No relevant context found in documents."
                
            from utils.llm_engine import llm
            prompt = f"Answer the user's question based ONLY on the following context.\n\nContext:\n{context}\n\nQuestion: {query}"
            
            def handle_response(res):
                self.after(0, lambda: self.ans_text.insert("end", f"\nAI: {res}"))
                
            llm.generate_response(prompt, handle_response)
            
        except Exception as e:
             self.ans_text.insert("end", f"\n[Error] Search failed: {e}")
