import customtkinter as ctk
from core.style import Fonts, Colors
import threading
import time

class VoiceAssistantView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.title_label = ctk.CTkLabel(self, text="Voice Assistant", font=Fonts.TITLE, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(anchor="nw", pady=(0, 20))
        
        self.center_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.center_frame.pack(expand=True)
        
        self.mic_btn = ctk.CTkButton(self.center_frame, text="🎤", font=("Inter", 48), fg_color=Colors.CARD_BG, hover_color=Colors.ACCENT, text_color=Colors.TEXT_PRIMARY, corner_radius=100, width=150, height=150, command=self.toggle_listening)
        self.mic_btn.pack(pady=20)
        
        self.status_lbl = ctk.CTkLabel(self.center_frame, text="Click to speak...", font=Fonts.SUBTITLE, text_color=Colors.TEXT_SECONDARY)
        self.status_lbl.pack(pady=10)
        
        self.transcript_box = ctk.CTkTextbox(self.center_frame, width=600, height=100, font=Fonts.MAIN, fg_color=Colors.CARD_BG, text_color=Colors.TEXT_PRIMARY)
        self.transcript_box.pack(pady=20)
        self.transcript_box.insert("0.0", "Transcription will appear here...")
        
        self.is_listening = False
        
        # Initialize TTS engine
        try:
            import pyttsx3
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 150)
        except Exception as e:
            self.tts_engine = None
            print(f"Failed to init TTS: {e}")

    def toggle_listening(self):
        if not self.is_listening:
            self.is_listening = True
            self.mic_btn.configure(fg_color=Colors.ERROR, text_color=Colors.BACKGROUND)
            self.status_lbl.configure(text="Listening...", text_color=Colors.ERROR)
            threading.Thread(target=self.listen_and_process, daemon=True).start()
        else:
            self.stop_listening()
            
    def listen_and_process(self):
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
            if not self.is_listening:
                return
                
            self.after(0, lambda: self.status_lbl.configure(text="Processing...", text_color=Colors.ACCENT))
            text = recognizer.recognize_google(audio)
            
            self.after(0, lambda: self.update_transcript(f"User: {text}"))
            
            # Send to LLM
            from utils.llm_engine import llm
            
            def handle_llm_response(response):
                self.after(0, lambda: self.update_transcript(f"AI: {response}"))
                self.speak(response)
                self.after(0, self.stop_listening)
                
            llm.generate_response(text, handle_llm_response)
            
        except sr.WaitTimeoutError:
            self.after(0, lambda: self.update_transcript("System: Listening timed out."))
            self.after(0, self.stop_listening)
        except sr.UnknownValueError:
            self.after(0, lambda: self.update_transcript("System: Could not understand audio."))
            self.after(0, self.stop_listening)
        except Exception as e:
            self.after(0, lambda: self.update_transcript(f"System Error: {str(e)}"))
            self.after(0, self.stop_listening)

    def update_transcript(self, text):
        self.transcript_box.insert("end", f"\n{text}")
        self.transcript_box.see("end")

    def speak(self, text):
        if self.tts_engine:
            def _speak():
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            threading.Thread(target=_speak, daemon=True).start()
            
    def stop_listening(self):
        self.is_listening = False
        self.mic_btn.configure(fg_color=Colors.CARD_BG, text_color=Colors.TEXT_PRIMARY)
        self.status_lbl.configure(text="Click to speak...", text_color=Colors.TEXT_SECONDARY)
