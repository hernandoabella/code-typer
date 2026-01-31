import tkinter as tk
from tkinter import ttk, filedialog
import random
import winsound
import threading
import time
import os

try:
    import cv2
    import numpy as np
    import mss
    VIDEO_EXPORT_AVAILABLE = True
except ImportError:
    VIDEO_EXPORT_AVAILABLE = False
    print("Install: pip install opencv-python pillow mss numpy")


class CodeTypewriter:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Code Typewriter Pro")
        self.root.geometry("950x650")
        
        self.is_recording = False
        self.frames = []
        self.record_fps = 30
        
        # Languages config
        self.languages = {
            'Python': {
                'ext': '.py',
                'keywords': {'def', 'class', 'import', 'from', 'return', 'if', 'else', 'elif',
                            'for', 'while', 'in', 'True', 'False', 'None', 'and', 'or', 'not',
                            'with', 'as', 'try', 'except', 'finally', 'lambda', 'yield', 'break',
                            'continue', 'pass', 'raise', 'async', 'await', 'global', 'nonlocal'},
                'comment': '#',
                'multiline': ('"""', "'''")
            },
            'JavaScript': {
                'ext': '.js',
                'keywords': {'function', 'const', 'let', 'var', 'return', 'if', 'else', 'for',
                            'while', 'do', 'switch', 'case', 'break', 'continue', 'try', 'catch',
                            'finally', 'throw', 'new', 'this', 'class', 'extends', 'import', 'export',
                            'default', 'async', 'await', 'true', 'false', 'null', 'undefined', 'typeof'},
                'comment': '//',
                'multiline': ('/*', '*/')
            },
            'TypeScript': {
                'ext': '.ts',
                'keywords': {'function', 'const', 'let', 'var', 'return', 'if', 'else', 'for',
                            'while', 'do', 'switch', 'case', 'break', 'continue', 'try', 'catch',
                            'finally', 'throw', 'new', 'this', 'class', 'extends', 'import', 'export',
                            'default', 'async', 'await', 'true', 'false', 'null', 'undefined',
                            'interface', 'type', 'enum', 'implements', 'private', 'public', 'protected'},
                'comment': '//',
                'multiline': ('/*', '*/')
            },
            'Java': {
                'ext': '.java',
                'keywords': {'public', 'private', 'protected', 'class', 'interface', 'extends',
                            'implements', 'static', 'final', 'void', 'int', 'String', 'boolean',
                            'return', 'if', 'else', 'for', 'while', 'do', 'switch', 'case', 'break',
                            'continue', 'try', 'catch', 'finally', 'throw', 'new', 'this', 'super',
                            'import', 'package', 'true', 'false', 'null'},
                'comment': '//',
                'multiline': ('/*', '*/')
            },
            'C++': {
                'ext': '.cpp',
                'keywords': {'int', 'float', 'double', 'char', 'void', 'bool', 'string', 'return',
                            'if', 'else', 'for', 'while', 'do', 'switch', 'case', 'break', 'continue',
                            'class', 'struct', 'public', 'private', 'protected', 'virtual', 'override',
                            'const', 'static', 'new', 'delete', 'nullptr', 'true', 'false', 'include',
                            'using', 'namespace', 'std', 'template', 'typename'},
                'comment': '//',
                'multiline': ('/*', '*/')
            },
            'Go': {
                'ext': '.go',
                'keywords': {'func', 'package', 'import', 'var', 'const', 'type', 'struct', 'interface',
                            'return', 'if', 'else', 'for', 'range', 'switch', 'case', 'default', 'break',
                            'continue', 'go', 'chan', 'select', 'defer', 'map', 'make', 'new', 'nil',
                            'true', 'false', 'int', 'string', 'bool', 'error'},
                'comment': '//',
                'multiline': ('/*', '*/')
            },
            'Rust': {
                'ext': '.rs',
                'keywords': {'fn', 'let', 'mut', 'const', 'struct', 'enum', 'impl', 'trait', 'pub',
                            'return', 'if', 'else', 'for', 'while', 'loop', 'match', 'break', 'continue',
                            'use', 'mod', 'crate', 'self', 'super', 'where', 'async', 'await', 'move',
                            'true', 'false', 'Some', 'None', 'Ok', 'Err', 'Self', 'i32', 'u32', 'String'},
                'comment': '//',
                'multiline': ('/*', '*/')
            },
            'HTML': {
                'ext': '.html',
                'keywords': {'html', 'head', 'body', 'div', 'span', 'p', 'a', 'img', 'ul', 'li', 'ol',
                            'table', 'tr', 'td', 'th', 'form', 'input', 'button', 'script', 'style',
                            'link', 'meta', 'title', 'header', 'footer', 'nav', 'section', 'article'},
                'comment': '<!--',
                'multiline': ('<!--', '-->')
            },
            'CSS': {
                'ext': '.css',
                'keywords': {'color', 'background', 'margin', 'padding', 'border', 'font', 'display',
                            'position', 'width', 'height', 'flex', 'grid', 'align', 'justify', 'transform',
                            'transition', 'animation', 'opacity', 'overflow', 'z-index', 'important'},
                'comment': '/*',
                'multiline': ('/*', '*/')
            },
            'SQL': {
                'ext': '.sql',
                'keywords': {'SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP',
                            'TABLE', 'INDEX', 'VIEW', 'JOIN', 'LEFT', 'RIGHT', 'INNER', 'OUTER', 'ON',
                            'AND', 'OR', 'NOT', 'NULL', 'ORDER', 'BY', 'GROUP', 'HAVING', 'LIMIT', 'AS',
                            'INTO', 'VALUES', 'SET', 'ALTER', 'ADD', 'PRIMARY', 'KEY', 'FOREIGN'},
                'comment': '--',
                'multiline': ('/*', '*/')
            }
        }
        
        self.current_lang = 'Python'
        
        # Themes
        self.themes = {
            'Dark': {
                'bg': '#1e1e1e', 'fg': '#d4d4d4', 'line_bg': '#252526', 'line_fg': '#858585',
                'tab_bg': '#2d2d2d', 'tab_active': '#1e1e1e', 'keyword': '#569cd6', 
                'string': '#ce9178', 'comment': '#6a9955', 'function': '#dcdcaa', 
                'number': '#b5cea8', 'highlight': '#264f78', 'cursor': '#ffffff'
            },
            'Light': {
                'bg': '#ffffff', 'fg': '#1e1e1e', 'line_bg': '#f3f3f3', 'line_fg': '#999999',
                'tab_bg': '#ececec', 'tab_active': '#ffffff', 'keyword': '#0000ff', 
                'string': '#a31515', 'comment': '#008000', 'function': '#795e26', 
                'number': '#098658', 'highlight': '#fff3cd', 'cursor': '#000000'
            },
            'Monokai': {
                'bg': '#272822', 'fg': '#f8f8f2', 'line_bg': '#1e1f1c', 'line_fg': '#90908a',
                'tab_bg': '#1e1f1c', 'tab_active': '#272822', 'keyword': '#f92672', 
                'string': '#e6db74', 'comment': '#75715e', 'function': '#a6e22e', 
                'number': '#ae81ff', 'highlight': '#3e3d32', 'cursor': '#f8f8f0'
            },
            'Dracula': {
                'bg': '#282a36', 'fg': '#f8f8f2', 'line_bg': '#21222c', 'line_fg': '#6272a4',
                'tab_bg': '#21222c', 'tab_active': '#282a36', 'keyword': '#ff79c6', 
                'string': '#f1fa8c', 'comment': '#6272a4', 'function': '#50fa7b', 
                'number': '#bd93f9', 'highlight': '#44475a', 'cursor': '#f8f8f2'
            },
            'GitHub': {
                'bg': '#ffffff', 'fg': '#24292e', 'line_bg': '#f6f8fa', 'line_fg': '#1b1f234d',
                'tab_bg': '#f6f8fa', 'tab_active': '#ffffff', 'keyword': '#d73a49', 
                'string': '#032f62', 'comment': '#6a737d', 'function': '#6f42c1', 
                'number': '#005cc5', 'highlight': '#fffbdd', 'cursor': '#24292e'
            },
            'Nord': {
                'bg': '#2e3440', 'fg': '#d8dee9', 'line_bg': '#3b4252', 'line_fg': '#4c566a',
                'tab_bg': '#3b4252', 'tab_active': '#2e3440', 'keyword': '#81a1c1', 
                'string': '#a3be8c', 'comment': '#616e88', 'function': '#88c0d0', 
                'number': '#b48ead', 'highlight': '#434c5e', 'cursor': '#d8dee9'
            }
        }
        
        self.current_theme = 'Dark'
        self.font_size = 14
        self.is_paused = False
        self.is_typing = False
        self.sound_enabled = False
        self.typing_speed = 50
        self.filename = "untitled"
        
        self.code = ""
        self.index = 0
        
        self.setup_ui()
        self.apply_theme()
        self.update_line_numbers()
    
    def setup_ui(self):
        # ===== TOOLBAR =====
        self.toolbar = tk.Frame(self.root, height=35)
        self.toolbar.pack(fill=tk.X, padx=8, pady=(8, 4))
        
        # Theme
        tk.Label(self.toolbar, text="Theme:").pack(side=tk.LEFT)
        self.theme_var = tk.StringVar(value=self.current_theme)
        theme_cb = ttk.Combobox(self.toolbar, textvariable=self.theme_var, 
                                values=list(self.themes.keys()), width=8, state='readonly')
        theme_cb.pack(side=tk.LEFT, padx=(2, 10))
        theme_cb.bind('<<ComboboxSelected>>', lambda e: self.change_theme())
        
        # Language
        tk.Label(self.toolbar, text="Language:").pack(side=tk.LEFT)
        self.lang_var = tk.StringVar(value=self.current_lang)
        lang_cb = ttk.Combobox(self.toolbar, textvariable=self.lang_var,
                               values=list(self.languages.keys()), width=10, state='readonly')
        lang_cb.pack(side=tk.LEFT, padx=(2, 10))
        lang_cb.bind('<<ComboboxSelected>>', lambda e: self.change_language())
        
        # Font
        tk.Label(self.toolbar, text="Font:").pack(side=tk.LEFT)
        tk.Button(self.toolbar, text="−", width=2, command=self.decrease_font, 
                  relief=tk.FLAT).pack(side=tk.LEFT)
        self.font_label = tk.Label(self.toolbar, text=str(self.font_size), width=2)
        self.font_label.pack(side=tk.LEFT)
        tk.Button(self.toolbar, text="+", width=2, command=self.increase_font,
                  relief=tk.FLAT).pack(side=tk.LEFT, padx=(0, 10))
        
        # Speed
        tk.Label(self.toolbar, text="Speed:").pack(side=tk.LEFT)
        self.speed_slider = ttk.Scale(self.toolbar, from_=10, to=100, orient=tk.HORIZONTAL,
                                       length=80, command=self.update_speed)
        self.speed_slider.set(self.typing_speed)
        self.speed_slider.pack(side=tk.LEFT, padx=(2, 10))
        
        # Sound
        self.sound_var = tk.BooleanVar(value=False)
        self.sound_check = tk.Checkbutton(self.toolbar, text="🔊", variable=self.sound_var,
                                          command=lambda: setattr(self, 'sound_enabled', self.sound_var.get()))
        self.sound_check.pack(side=tk.LEFT)
        
        # Record indicator
        self.record_indicator = tk.Label(self.toolbar, text="", fg='#ff4444', font=('Arial', 11, 'bold'))
        self.record_indicator.pack(side=tk.RIGHT, padx=5)
        
        # ===== BUTTONS ROW =====
        self.btn_row = tk.Frame(self.root)
        self.btn_row.pack(fill=tk.X, padx=8, pady=4)
        
        # Playback controls
        self.play_btn = tk.Button(self.btn_row, text="▶ Play", command=self.start_typing, width=8)
        self.play_btn.pack(side=tk.LEFT, padx=2)
        
        self.pause_btn = tk.Button(self.btn_row, text="⏸", command=self.toggle_pause, width=3, state=tk.DISABLED)
        self.pause_btn.pack(side=tk.LEFT, padx=2)
        
        self.reset_btn = tk.Button(self.btn_row, text="↺ Reset", command=self.reset_to_edit, width=7)
        self.reset_btn.pack(side=tk.LEFT, padx=2)
        
        self.skip_btn = tk.Button(self.btn_row, text="⏭", command=self.skip_to_end, width=3)
        self.skip_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(self.btn_row, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # File controls
        self.load_btn = tk.Button(self.btn_row, text="📂 Open", command=self.load_code, width=7)
        self.load_btn.pack(side=tk.LEFT, padx=2)
        
        self.clear_btn = tk.Button(self.btn_row, text="🗑 Clear", command=self.clear_editor, width=7)
        self.clear_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(self.btn_row, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Recording controls
        self.record_btn = tk.Button(self.btn_row, text="⏺ Record", command=self.start_recording_and_type,
                                    width=8, bg='#c42b1c', fg='white', activebackground='#a02318')
        self.record_btn.pack(side=tk.LEFT, padx=2)
        
        self.mp4_btn = tk.Button(self.btn_row, text="MP4", command=lambda: self.export_video('mp4'), width=4)
        self.mp4_btn.pack(side=tk.LEFT, padx=2)
        
        self.gif_btn = tk.Button(self.btn_row, text="GIF", command=lambda: self.export_video('gif'), width=4)
        self.gif_btn.pack(side=tk.LEFT, padx=2)
        
        tk.Label(self.btn_row, text="FPS:").pack(side=tk.LEFT, padx=(8, 2))
        self.fps_var = tk.StringVar(value="30")
        fps_cb = ttk.Combobox(self.btn_row, textvariable=self.fps_var,
                              values=["15", "24", "30"], width=3, state='readonly')
        fps_cb.pack(side=tk.LEFT)
        fps_cb.bind('<<ComboboxSelected>>', lambda e: setattr(self, 'record_fps', int(self.fps_var.get())))
        
        # Status
        self.status_label = tk.Label(self.btn_row, text="", font=('Segoe UI', 9))
        self.status_label.pack(side=tk.LEFT, padx=15)
        
        # ===== EDITOR CONTAINER (recorded area) =====
        self.editor_container = tk.Frame(self.root, bd=1, relief=tk.SOLID)
        self.editor_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))
        
        # Tab bar
        self.tab_bar = tk.Frame(self.editor_container, height=32)
        self.tab_bar.pack(fill=tk.X)
        self.tab_bar.pack_propagate(False)
        
        self.file_tab = tk.Label(self.tab_bar, text=f"  📄 {self.filename}{self.languages[self.current_lang]['ext']}  ",
                                  font=('Segoe UI', 10), pady=6, padx=8)
        self.file_tab.pack(side=tk.LEFT)
        
        # Filename entry (editable)
        self.filename_var = tk.StringVar(value=self.filename)
        self.filename_entry = tk.Entry(self.tab_bar, textvariable=self.filename_var,
                                        font=('Segoe UI', 10), width=15, relief=tk.FLAT)
        self.filename_entry.pack(side=tk.LEFT, padx=5, pady=4)
        self.filename_entry.bind('<KeyRelease>', self.update_filename)
        
        # Editor area
        self.editor_frame = tk.Frame(self.editor_container)
        self.editor_frame.pack(fill=tk.BOTH, expand=True)
        
        # Line numbers - AJUSTADO EL PADDING
        self.line_numbers = tk.Text(self.editor_frame, font=('Consolas', self.font_size),
                                    width=4, padx=4, pady=10, wrap=tk.NONE, borderwidth=0,
                                    state=tk.DISABLED, cursor='arrow', takefocus=0)
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        # Code text (EDITABLE!) - AJUSTADO EL PADDING
        self.text = tk.Text(self.editor_frame, font=('Consolas', self.font_size),
                            padx=2, pady=10, wrap=tk.NONE, borderwidth=0, insertwidth=2,
                            undo=True)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind events for live highlighting and line numbers
        self.text.bind('<KeyRelease>', self.on_text_change)
        self.text.bind('<ButtonRelease>', self.on_text_change)
        self.text.bind('<<Paste>>', lambda e: self.root.after(10, self.on_text_change))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.editor_frame, command=self.sync_scroll)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.config(yscrollcommand=lambda *a: (scrollbar.set(*a), self.line_numbers.yview_moveto(a[0])))
        
        # Progress bar (subtle, at bottom)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self.editor_container, variable=self.progress_var,
                                             maximum=100, mode='determinate')
        self.progress_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Mode indicator
        self.mode_label = tk.Label(self.editor_container, text=" EDIT MODE ", font=('Consolas', 9, 'bold'))
        self.mode_label.pack(side=tk.BOTTOM, anchor=tk.E, padx=5, pady=2)
        
        self.blink_cursor()
    
    def on_text_change(self, event=None):
        """Called when text changes in edit mode"""
        if not self.is_typing:
            self.update_line_numbers()
            self.highlight_syntax()
    
    def update_filename(self, event=None):
        self.filename = self.filename_var.get() or "untitled"
        ext = self.languages[self.current_lang]['ext']
        self.file_tab.config(text=f"  📄 {self.filename}{ext}  ")
    
    def change_language(self):
        self.current_lang = self.lang_var.get()
        ext = self.languages[self.current_lang]['ext']
        self.file_tab.config(text=f"  📄 {self.filename}{ext}  ")
        self.highlight_syntax()
    
    def capture_frame(self):
        if not VIDEO_EXPORT_AVAILABLE:
            return None
        self.root.update_idletasks()
        x = self.editor_container.winfo_rootx()
        y = self.editor_container.winfo_rooty()
        w = self.editor_container.winfo_width()
        h = self.editor_container.winfo_height()
        
        with mss.mss() as sct:
            monitor = {"top": y, "left": x, "width": w, "height": h}
            screenshot = sct.grab(monitor)
            frame = np.array(screenshot)
            return cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
    
    def start_recording_and_type(self):
        code = self.text.get('1.0', tk.END).rstrip()
        if not code:
            self.status_label.config(text="Write code first!", fg='orange')
            return
        
        if self.is_recording:
            self.stop_recording()
            return
        
        self.frames = []
        self.is_recording = True
        self.record_btn.config(text="⏹ Stop", bg='#ff4444')
        self.record_indicator.config(text="● REC")
        self.status_label.config(text="Recording...", fg='red')
        
        threading.Thread(target=self.capture_frames_loop, daemon=True).start()
        self.start_typing()
    
    def capture_frames_loop(self):
        interval = 1.0 / self.record_fps
        while self.is_recording:
            frame = self.capture_frame()
            if frame is not None:
                self.frames.append(frame)
            time.sleep(interval)
    
    def stop_recording(self):
        self.is_recording = False
        self.record_btn.config(text="⏺ Record", bg='#c42b1c')
        self.record_indicator.config(text="")
        self.status_label.config(text=f"✓ {len(self.frames)} frames", fg='green')
    
    def export_video(self, fmt):
        if not self.frames:
            self.status_label.config(text="Record first!", fg='orange')
            return
        
        ext = ".mp4" if fmt == 'mp4' else ".gif"
        filepath = filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=[(fmt.upper(), f"*{ext}")],
            initialfile=f"{self.filename}{ext}"
        )
        
        if filepath:
            self.status_label.config(text="Exporting...", fg='blue')
            self.root.update()
            if fmt == 'mp4':
                threading.Thread(target=self.save_mp4, args=(filepath,), daemon=True).start()
            else:
                threading.Thread(target=self.save_gif, args=(filepath,), daemon=True).start()
    
    def save_mp4(self, filepath):
        try:
            h, w = self.frames[0].shape[:2]
            out = cv2.VideoWriter(filepath, cv2.VideoWriter_fourcc(*'mp4v'),
                                  self.record_fps, (w, h))
            for frame in self.frames:
                out.write(frame)
            out.release()
            self.root.after(0, lambda: self.status_label.config(text="✓ MP4 saved!", fg='green'))
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text="Export error", fg='red'))
    
    def save_gif(self, filepath):
        try:
            from PIL import Image
            pil_frames = [Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)) for f in self.frames[::2]]
            pil_frames[0].save(filepath, save_all=True, append_images=pil_frames[1:],
                               duration=int(2000 / self.record_fps), loop=0, optimize=True)
            self.root.after(0, lambda: self.status_label.config(text="✓ GIF saved!", fg='green'))
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text="Export error", fg='red'))
    
    def apply_theme(self):
        t = self.themes[self.current_theme]
        
        # Main window
        self.root.configure(bg=t['line_bg'])
        self.toolbar.configure(bg=t['line_bg'])
        self.btn_row.configure(bg=t['line_bg'])
        
        # Labels in toolbar
        for w in self.toolbar.winfo_children():
            if isinstance(w, tk.Label) and w != self.record_indicator:
                w.configure(bg=t['line_bg'], fg=t['fg'])
        
        self.font_label.configure(bg=t['line_bg'], fg=t['fg'])
        self.record_indicator.configure(bg=t['line_bg'])
        self.sound_check.configure(bg=t['line_bg'], fg=t['fg'], selectcolor=t['bg'],
                                   activebackground=t['line_bg'])
        
        # Buttons
        btn_style = {'bg': t['tab_bg'], 'fg': t['fg'], 'activebackground': t['highlight']}
        for btn in [self.play_btn, self.pause_btn, self.reset_btn, self.skip_btn,
                    self.load_btn, self.clear_btn, self.mp4_btn, self.gif_btn]:
            btn.configure(**btn_style)
        
        for w in self.btn_row.winfo_children():
            if isinstance(w, tk.Label):
                w.configure(bg=t['line_bg'], fg=t['fg'])
        
        # Editor container
        self.editor_container.configure(bg=t['tab_bg'])
        self.tab_bar.configure(bg=t['tab_bg'])
        self.file_tab.configure(bg=t['tab_active'], fg=t['fg'])
        self.filename_entry.configure(bg=t['tab_bg'], fg=t['fg'], insertbackground=t['cursor'])
        
        self.editor_frame.configure(bg=t['bg'])
        self.line_numbers.configure(bg=t['line_bg'], fg=t['line_fg'])
        self.text.configure(bg=t['bg'], fg=t['fg'], insertbackground=t['cursor'],
                           selectbackground=t['highlight'])
        
        self.mode_label.configure(bg=t['tab_bg'], fg=t['keyword'])
        
        # Syntax tags
        self.text.tag_configure('keyword', foreground=t['keyword'])
        self.text.tag_configure('string', foreground=t['string'])
        self.text.tag_configure('comment', foreground=t['comment'])
        self.text.tag_configure('function', foreground=t['function'])
        self.text.tag_configure('number', foreground=t['number'])
        self.text.tag_configure('decorator', foreground=t['function'])
    
    def change_theme(self):
        self.current_theme = self.theme_var.get()
        self.apply_theme()
        self.highlight_syntax()
    
    def increase_font(self):
        self.font_size = min(32, self.font_size + 2)
        self.update_font()
    
    def decrease_font(self):
        self.font_size = max(8, self.font_size - 2)
        self.update_font()
    
    def update_font(self):
        self.font_label.config(text=str(self.font_size))
        self.text.configure(font=('Consolas', self.font_size))
        self.line_numbers.configure(font=('Consolas', self.font_size))
    
    def update_speed(self, val):
        self.typing_speed = int(float(val))
    
    def play_key_sound(self):
        if self.sound_enabled:
            threading.Thread(target=lambda: winsound.Beep(600 + random.randint(0, 200), 8), daemon=True).start()
    
    def sync_scroll(self, *args):
        self.text.yview(*args)
        self.line_numbers.yview(*args)
    
    def blink_cursor(self):
        if self.is_typing and not self.is_paused:
            current = self.text.cget('insertwidth')
            self.text.configure(insertwidth=0 if current > 0 else 2)
        self.root.after(500, self.blink_cursor)
    
    def update_line_numbers(self):
        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete('1.0', tk.END)
        content = self.text.get('1.0', tk.END)
        lines = max(1, content.count('\n'))
        self.line_numbers.insert('1.0', '\n'.join(str(i) for i in range(1, lines + 1)))
        self.line_numbers.config(state=tk.DISABLED)
    
    def set_edit_mode(self, editing=True):
        """Switch between edit and playback mode"""
        if editing:
            self.text.config(state=tk.NORMAL)
            self.mode_label.config(text=" EDIT MODE ")
            self.play_btn.config(state=tk.NORMAL)
        else:
            self.mode_label.config(text=" PLAYING ")
    
    def clear_editor(self):
        self.text.delete('1.0', tk.END)
        self.update_line_numbers()
        self.progress_var.set(0)
        self.status_label.config(text="")
    
    def reset_to_edit(self):
        """Reset to edit mode with original code"""
        self.is_typing = False
        self.is_paused = False
        if self.is_recording:
            self.stop_recording()
        
        self.text.delete('1.0', tk.END)
        self.text.insert('1.0', self.code)
        self.index = 0
        self.progress_var.set(0)
        self.set_edit_mode(True)
        self.pause_btn.config(state=tk.DISABLED, text="⏸")
        self.update_line_numbers()
        self.highlight_syntax()
    
    def start_typing(self):
        # Get code from editor
        self.code = self.text.get('1.0', tk.END).rstrip()
        if not self.code:
            self.status_label.config(text="Write some code first!", fg='orange')
            return
        
        # Clear and start typing
        self.text.delete('1.0', tk.END)
        self.index = 0
        self.is_typing = True
        self.is_paused = False
        self.set_edit_mode(False)
        self.pause_btn.config(state=tk.NORMAL)
        self.play_btn.config(state=tk.DISABLED)
        self.update_line_numbers()
        self.type_next()
    
    def toggle_pause(self):
        self.is_paused = not self.is_paused
        self.pause_btn.config(text="▶" if self.is_paused else "⏸")
        self.mode_label.config(text=" PAUSED " if self.is_paused else " PLAYING ")
        if not self.is_paused:
            self.type_next()
    
    def skip_to_end(self):
        self.is_typing = False
        if self.is_recording:
            self.root.after(500, self.stop_recording)
        
        self.text.delete('1.0', tk.END)
        self.text.insert('1.0', self.code)
        self.index = len(self.code)
        self.progress_var.set(100)
        self.update_line_numbers()
        self.highlight_syntax()
        self.set_edit_mode(True)
        self.pause_btn.config(state=tk.DISABLED, text="⏸")
        self.play_btn.config(state=tk.NORMAL)
    
    def load_code(self):
        filetypes = [("All Code", "*.py *.js *.ts *.java *.cpp *.go *.rs *.html *.css *.sql"),
                     ("All Files", "*.*")]
        filepath = filedialog.askopenfilename(filetypes=filetypes)
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Auto-detect language
            ext = os.path.splitext(filepath)[1]
            ext_to_lang = {'.py': 'Python', '.js': 'JavaScript', '.ts': 'TypeScript',
                          '.java': 'Java', '.cpp': 'C++', '.go': 'Go', '.rs': 'Rust',
                          '.html': 'HTML', '.css': 'CSS', '.sql': 'SQL'}
            if ext in ext_to_lang:
                self.lang_var.set(ext_to_lang[ext])
                self.change_language()
            
            self.filename = os.path.splitext(os.path.basename(filepath))[0]
            self.filename_var.set(self.filename)
            self.update_filename()
            
            self.text.delete('1.0', tk.END)
            self.text.insert('1.0', content)
            self.update_line_numbers()
            self.highlight_syntax()
    
    def type_next(self):
        if not self.is_typing or self.is_paused or self.index >= len(self.code):
            if self.index >= len(self.code) and self.is_typing:
                self.is_typing = False
                if self.is_recording:
                    self.root.after(800, self.stop_recording)
                self.set_edit_mode(True)
                self.pause_btn.config(state=tk.DISABLED, text="⏸")
                self.play_btn.config(state=tk.NORMAL)
            return
        
        char = self.code[self.index]
        self.text.insert(tk.END, char)
        self.text.see(tk.END)
        self.index += 1
        
        if char not in ' \n\t':
            self.play_key_sound()
        if char == '\n':
            self.update_line_numbers()
        
        self.highlight_syntax()
        self.progress_var.set((self.index / len(self.code)) * 100)
        self.line_numbers.yview_moveto(self.text.yview()[0])
        
        # Variable speed
        base = 110 - self.typing_speed
        if char == '\n':
            delay = base * 4
        elif char in '{}[]();:,.':
            delay = int(base * 1.8)
        elif char == ' ':
            delay = int(base * 0.5)
        else:
            delay = random.randint(max(5, base - 15), base + 15)
        
        self.root.after(delay, self.type_next)
    
    def highlight_syntax(self):
        content = self.text.get('1.0', tk.END)
        lang = self.languages[self.current_lang]
        keywords = lang['keywords']
        comment_char = lang['comment']
        
        # Clear tags
        for tag in ['keyword', 'string', 'comment', 'function', 'number', 'decorator']:
            self.text.tag_remove(tag, '1.0', tk.END)
        
        for ln, line in enumerate(content.split('\n'), 1):
            i = 0
            while i < len(line):
                # Decorators (Python)
                if line[i] == '@' and self.current_lang == 'Python':
                    s = i
                    i += 1
                    while i < len(line) and (line[i].isalnum() or line[i] == '_'):
                        i += 1
                    self.text.tag_add('decorator', f"{ln}.{s}", f"{ln}.{i}")
                    continue
                
                # Comments
                if line[i:i+len(comment_char)] == comment_char:
                    self.text.tag_add('comment', f"{ln}.{i}", f"{ln}.{len(line)}")
                    break
                
                # Strings
                if line[i] in '"\'`':
                    q, s = line[i], i
                    i += 1
                    while i < len(line) and line[i] != q:
                        i += 2 if line[i] == '\\' and i + 1 < len(line) else 1
                    self.text.tag_add('string', f"{ln}.{s}", f"{ln}.{i+1}")
                
                # Words
                elif line[i].isalpha() or line[i] == '_':
                    s = i
                    while i < len(line) and (line[i].isalnum() or line[i] == '_'):
                        i += 1
                    word = line[s:i]
                    if word in keywords or word.upper() in keywords:
                        self.text.tag_add('keyword', f"{ln}.{s}", f"{ln}.{i}")
                    elif i < len(line) and line[i] == '(':
                        self.text.tag_add('function', f"{ln}.{s}", f"{ln}.{i}")
                    continue
                
                # Numbers
                elif line[i].isdigit():
                    s = i
                    while i < len(line) and (line[i].isdigit() or line[i] in '.xXabcdefABCDEF'):
                        i += 1
                    self.text.tag_add('number', f"{ln}.{s}", f"{ln}.{i}")
                    continue
                
                i += 1
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = CodeTypewriter()
    app.run()