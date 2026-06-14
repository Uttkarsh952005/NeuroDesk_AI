import customtkinter as ctk
from core.style import Fonts, Colors

def show_error_popup(title, message):
    popup = ctk.CTkToplevel()
    popup.title(title)
    popup.geometry("400x250")
    popup.attributes("-topmost", True)
    popup.configure(fg_color=Colors.BACKGROUND)
    
    lbl = ctk.CTkLabel(popup, text=message, font=Fonts.MAIN, text_color=Colors.ERROR, wraplength=350, justify="left")
    lbl.pack(pady=(30, 20), padx=20, expand=True)
    
    btn = ctk.CTkButton(popup, text="Acknowledge", command=popup.destroy, fg_color=Colors.ACCENT, hover_color=Colors.ACCENT_HOVER, text_color=Colors.BACKGROUND)
    btn.pack(pady=(0, 30))
