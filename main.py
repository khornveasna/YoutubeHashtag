import customtkinter as ctk
import yt_dlp
import re
import pyperclip
import threading
from tkinter import messagebox
from PIL import Image

# Appearance and Themes
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Color Palette (Dynamic for Light/Dark modes)
BG_COLOR = ("#f0f2f5", "#1a1b26")
SIDEBAR_COLOR = ("#ffffff", "#16161e")
ACCENT_COLOR = "#7aa2f7"
TEXT_COLOR = ("#333333", "#a9b1d6")
SUCCESS_COLOR = "#9ece6a"
ERROR_COLOR = "#f7768e"
CARD_BG = ("#ffffff", "#24283b")
HEADER_TEXT = ("#1a1b26", "#ffffff")

class PremiumHashtagExtractor(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("YT Metadata Pro")
        self.geometry("900x600")
        self.configure(fg_color=BG_COLOR)

        # Configure Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR ---
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=SIDEBAR_COLOR)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="YT PRO", font=ctk.CTkFont(size=22, weight="bold", family="Inter"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 40))

        self.btn_extract = ctk.CTkButton(self.sidebar_frame, text="🔍 Extractor", corner_radius=10, 
                                          fg_color="transparent", text_color=TEXT_COLOR, hover_color=CARD_BG,
                                          anchor="w", font=ctk.CTkFont(size=14))
        self.btn_extract.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Appearance:", anchor="w", text_color=TEXT_COLOR)
        self.appearance_mode_label.grid(row=5, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Dark", "Light", "System"],
                                                               command=self.change_appearance_mode)
        self.appearance_mode_optionemenu.grid(row=6, column=0, padx=20, pady=(10, 20))

        # --- MAIN CONTENT ---
        self.main_content = ctk.CTkFrame(self, fg_color="transparent")
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(4, weight=1) # Tabview row should expand

        # Header
        self.header_label = ctk.CTkLabel(self.main_content, text="Hashtag & Tag Extractor", 
                                          font=ctk.CTkFont(size=28, weight="bold"), text_color=HEADER_TEXT)
        self.header_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.sub_header = ctk.CTkLabel(self.main_content, text="Extract SEO metadata from any YouTube video instantly.", 
                                         font=ctk.CTkFont(size=14), text_color=TEXT_COLOR)
        self.sub_header.grid(row=1, column=0, sticky="w", pady=(0, 30))

        # URL Input Area
        self.input_frame = ctk.CTkFrame(self.main_content, fg_color=CARD_BG, corner_radius=15)
        self.input_frame.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.url_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Enter YouTube Video URL...", 
                                       height=50, border_width=0, fg_color="transparent", 
                                       font=ctk.CTkFont(size=15))
        self.url_entry.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
        
        self.paste_btn = ctk.CTkButton(self.input_frame, text="📋 Paste", width=80, height=35,
                                        fg_color=ACCENT_COLOR, hover_color="#5d83d1", corner_radius=10,
                                        command=self.paste_from_clipboard)
        self.paste_btn.grid(row=0, column=1, padx=15)

        # Action Buttons
        self.actions_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.actions_frame.grid(row=3, column=0, sticky="ew", pady=(0, 25))
        
        self.extract_btn = ctk.CTkButton(self.actions_frame, text="Extract Metadata", height=50, width=220,
                                          fg_color=ACCENT_COLOR, hover_color="#5d83d1",
                                          corner_radius=12, font=ctk.CTkFont(size=15, weight="bold"),
                                          command=self.start_extraction)
        self.extract_btn.pack(side="left")

        self.clear_btn = ctk.CTkButton(self.actions_frame, text="Clear All", height=50, width=120,
                                        fg_color="transparent", border_width=2, border_color=ACCENT_COLOR,
                                        corner_radius=12, font=ctk.CTkFont(size=14),
                                        command=self.clear_all)
        self.clear_btn.pack(side="left", padx=20)

        # Results Tabview
        self.tabview = ctk.CTkTabview(self.main_content, corner_radius=15, fg_color=CARD_BG, 
                                       segmented_button_selected_color=ACCENT_COLOR)
        self.tabview.grid(row=4, column=0, sticky="nsew", pady=(0, 10))
        self.tabview.add("Visible Hashtags")
        self.tabview.add("Hidden Video Tags")

        self.hashtag_textbox = ctk.CTkTextbox(self.tabview.tab("Visible Hashtags"), fg_color="transparent", 
                                               font=ctk.CTkFont(size=14, family="Consolas"))
        self.hashtag_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.hashtag_textbox.configure(state="disabled")

        self.tags_textbox = ctk.CTkTextbox(self.tabview.tab("Hidden Video Tags"), fg_color="transparent", 
                                            font=ctk.CTkFont(size=14, family="Consolas"))
        self.tags_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.tags_textbox.configure(state="disabled")

        # Footer / Status
        self.footer_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.footer_frame.grid(row=5, column=0, sticky="ew")
        
        self.status_label = ctk.CTkLabel(self.footer_frame, text="● Ready", text_color=SUCCESS_COLOR,
                                         font=ctk.CTkFont(size=12, weight="bold"))
        self.status_label.pack(side="left")

        self.copy_btn = ctk.CTkButton(self.footer_frame, text="💾 Copy Current Tab", width=150, height=30,
                                       fg_color="#3b4261", hover_color="#414868", corner_radius=8,
                                       state="disabled", command=self.copy_to_clipboard)
        self.copy_btn.pack(side="right")

    # --- LOGIC ---
    def start_extraction(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Input Error", "Please provide a valid YouTube URL.")
            return

        self.extract_btn.configure(state="disabled", text="⚡ Extracting...")
        self.status_label.configure(text="● Fetching data...", text_color=ACCENT_COLOR)
        
        for tb in [self.hashtag_textbox, self.tags_textbox]:
            tb.configure(state="normal")
            tb.delete("1.0", "end")
            tb.configure(state="disabled")
        
        self.copy_btn.configure(state="disabled")

        thread = threading.Thread(target=self.extract_hashtags, args=(url,))
        thread.daemon = True
        thread.start()

    def extract_hashtags(self, url):
        try:
            ydl_opts = {'quiet': True, 'no_warnings': True, 'noplaylist': True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                description = info.get('description', '') or ''
                title = info.get('title', '') or ''
                official_hashtags = info.get('hashtags', []) or []
                tags = info.get('tags', []) or []
                
                combined_text = title + " " + description
                raw_hashtags = re.findall(r'#([^\s#.,!?;:()]+)', combined_text)
                
                hashtags = [f"#{h}" for h in raw_hashtags if h]
                hashtags.extend([f"#{h}" if not h.startswith('#') else h for h in official_hashtags])
                
                unique_hashtags = sorted(list(set(hashtags)))
                unique_tags = sorted(list(set(tags)))

                self.after(0, lambda: self.update_results(unique_hashtags, unique_tags))
        except Exception as e:
            self.after(0, lambda: self.handle_error(str(e)))

    def update_results(self, hashtags, tags):
        self.hashtag_textbox.configure(state="normal")
        self.tags_textbox.configure(state="normal")
        
        if hashtags:
            self.hashtag_textbox.insert("1.0", " ".join(hashtags))
        else:
            self.hashtag_textbox.insert("1.0", "No hashtags found in description or title.")
            
        if tags:
            self.tags_textbox.insert("1.0", ", ".join(tags))
        else:
            self.tags_textbox.insert("1.0", "No hidden video tags found.")
        
        if hashtags or tags:
            self.status_label.configure(text=f"● Success: {len(hashtags)} H / {len(tags)} T", text_color=SUCCESS_COLOR)
            self.copy_btn.configure(state="normal")
        else:
            self.status_label.configure(text="● No metadata found", text_color=TEXT_COLOR)

        self.hashtag_textbox.configure(state="disabled")
        self.tags_textbox.configure(state="disabled")
        self.extract_btn.configure(state="normal", text="Extract Metadata")

    def handle_error(self, error_msg):
        self.status_label.configure(text="● Error occurred", text_color=ERROR_COLOR)
        self.extract_btn.configure(state="normal", text="Extract Metadata")
        messagebox.showerror("Extraction Error", f"Something went wrong:\n{error_msg}")

    def copy_to_clipboard(self):
        current_tab = self.tabview.get()
        content = self.hashtag_textbox.get("1.0", "end-1c") if current_tab == "Visible Hashtags" else self.tags_textbox.get("1.0", "end-1c")
        if content and "No " not in content:
            pyperclip.copy(content)
            self.status_label.configure(text="● Copied to Clipboard!", text_color=SUCCESS_COLOR)

    def paste_from_clipboard(self):
        content = pyperclip.paste()
        if content:
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, content)

    def clear_all(self):
        self.url_entry.delete(0, "end")
        self.status_label.configure(text="● Ready", text_color=SUCCESS_COLOR)
        for tb in [self.hashtag_textbox, self.tags_textbox]:
            tb.configure(state="normal")
            tb.delete("1.0", "end")
            tb.configure(state="disabled")

    def change_appearance_mode(self, new_mode):
        ctk.set_appearance_mode(new_mode)

if __name__ == "__main__":
    app = PremiumHashtagExtractor()
    app.mainloop()
