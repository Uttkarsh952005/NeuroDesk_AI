import customtkinter as ctk
from core.style import Fonts, Colors

class SentimentView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.title_label = ctk.CTkLabel(self, text="Sentiment Analyzer", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        self.input_text = ctk.CTkTextbox(self, height=150, font=Fonts.MAIN, fg_color=Colors.CARD_BG, text_color=Colors.TEXT_PRIMARY)
        self.input_text.pack(fill="x", pady=(0, 20))
        self.input_text.insert("0.0", "Type or paste text here to analyze its sentiment...")
        
        self.analyze_btn = ctk.CTkButton(self, text="Analyze Sentiment", font=Fonts.MAIN, fg_color=Colors.ACCENT, text_color=Colors.BACKGROUND, hover_color=Colors.ACCENT_HOVER, command=self.analyze)
        self.analyze_btn.pack(pady=(0, 20))
        
        self.results_frame = ctk.CTkFrame(self, fg_color=Colors.CARD_BG, corner_radius=10)
        self.results_frame.pack(fill="both", expand=True)
        
        self.sentiment_lbl = ctk.CTkLabel(self.results_frame, text="Sentiment: N/A", font=Fonts.TITLE, text_color=Colors.TEXT_SECONDARY)
        self.sentiment_lbl.pack(pady=(30, 10))
        
        self.confidence_lbl = ctk.CTkLabel(self.results_frame, text="Confidence Score: 0%", font=Fonts.MAIN, text_color=Colors.TEXT_SECONDARY)
        self.confidence_lbl.pack(pady=(0, 30))

    def analyze(self):
        text = self.input_text.get("0.0", "end").strip()
        if not text:
            return
            
        try:
            from textblob import TextBlob
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity  # -1.0 to 1.0
            
            # Classify
            if polarity > 0.1:
                sentiment = "Positive"
                color = Colors.SUCCESS
            elif polarity < -0.1:
                sentiment = "Negative"
                color = Colors.ERROR
            else:
                sentiment = "Neutral"
                color = Colors.TEXT_SECONDARY
                
            confidence = abs(polarity) * 100
            
            self.sentiment_lbl.configure(text=f"Sentiment: {sentiment}", text_color=color)
            self.confidence_lbl.configure(text=f"Intensity Score: {confidence:.1f}%")
        except Exception as e:
            self.sentiment_lbl.configure(text="Error processing text", text_color=Colors.ERROR)
            print(f"Sentiment Error: {e}")
