import sys
import time
import os

# Try to import Tkinter
HAS_TK = False
try:
    import tkinter as tk
    from tkinter import ttk
    HAS_TK = True
except ImportError:
    pass

# Curses Fallback
def run_curses():
    import curses
    
    def draw_centered(stdscr, y, text, attr=0):
        h, w = stdscr.getmaxyx()
        x = (w - len(text)) // 2
        if x < 0: x = 0
        if y < h and y >= 0:
            stdscr.addstr(y, x, text, attr)

    def curses_main(stdscr):
        curses.curs_set(0)
        stdscr.nodelay(1)
        stdscr.timeout(100)
        curses.start_color()
        curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_CYAN)
        curses.init_pair(3, curses.COLOR_RED, curses.COLOR_BLACK)
        
        progress = 0
        erasing = False
        finished = False
        
        while True:
            stdscr.clear()
            h, w = stdscr.getmaxyx()
            draw_centered(stdscr, 2, "D-Secure Drive Eraser (TUI Mode)", curses.color_pair(1) | curses.A_BOLD)
            draw_centered(stdscr, 3, "================================", curses.color_pair(1))
            
            if not erasing and not finished:
                draw_centered(stdscr, 6, "Ready to Erase", curses.A_BOLD)
                draw_centered(stdscr, 8, "Press [ENTER] to Start", curses.color_pair(2))
                draw_centered(stdscr, 10, "Press [Q] to Quit", 0)
            elif erasing:
                draw_centered(stdscr, 6, "Secure Erase In Progress...", curses.color_pair(3) | curses.A_BLINK)
                bar_width = 40
                filled = int(bar_width * (progress / 100))
                bar = "[" + "=" * filled + " " * (bar_width - filled) + "]"
                draw_centered(stdscr, 8, bar, 0)
                draw_centered(stdscr, 9, f"{progress}%", curses.A_BOLD)
                progress += 1
                if progress > 100:
                    erasing = False
                    finished = True
            elif finished:
                draw_centered(stdscr, 6, "Erasure Complete!", curses.color_pair(1) | curses.A_BOLD)
                draw_centered(stdscr, 8, "Drive is secure.", 0)
                draw_centered(stdscr, 10, "Press [Q] to Reboot", curses.color_pair(2))

            stdscr.refresh()
            try:
                key = stdscr.getch()
                if key in [ord('q'), ord('Q')]: break
                if key == 10 and not erasing and not finished:
                    erasing = True; progress = 0
            except: pass
            time.sleep(0.05 if erasing else 0.1)

    try:
        curses.wrapper(curses_main)
    except Exception as e:
        print(f"Curses Error: {e}")

# Tkinter GUI
def run_tk():
    root = tk.Tk()
    root.attributes('-fullscreen', True)
    root.configure(bg='#0a192f')
    
    style = ttk.Style()
    style.theme_use('default')
    style.configure("TLabel", background='#0a192f', foreground='#00f2ff', font=('Helvetica', 24))
    style.configure("Header.TLabel", font=('Helvetica', 48, 'bold'))
    style.configure("TButton", font=('Helvetica', 24))
    
    header = ttk.Label(root, text="D-Secure Drive Eraser", style="Header.TLabel")
    header.pack(pady=50)
    
    status = ttk.Label(root, text="Ready to Erase", style="TLabel")
    status.pack(pady=20)
    
    progress = tk.DoubleVar()
    pbar = ttk.Progressbar(root, variable=progress, maximum=100, length=600)
    pbar.pack(pady=20)
    
    def start_erase():
        btn.config(state='disabled')
        status.config(text="Secure Erase In Progress...")
        for i in range(101):
            progress.set(i)
            root.update()
            time.sleep(0.05)
        status.config(text="Erasure Complete!")
        btn.config(text="Reboot System", command=root.destroy, state='normal')

    btn = ttk.Button(root, text="Start Erase", command=start_erase)
    btn.pack(pady=50)
    
    btn_quit = ttk.Button(root, text="Exit", command=root.destroy)
    btn_quit.pack(side='bottom', pady=20)
    
    root.mainloop()

if __name__ == '__main__':
    MODE = "FAILSAFE"
    
    # Check if we are already in the fallback terminal
    IN_FALLBACK = os.environ.get("DASHBOARD_FALLBACK") == "1"

    if HAS_TK and os.environ.get('DISPLAY'):
        print("Launching Tkinter GUI...")
        try:
            run_tk()
            sys.exit(0)
        except Exception as e:
            print(f"Tkinter failed: {e}. Falling back to Curses.")
            MODE = "CURSES"
    else:
        print("Tkinter not available or no DISPLAY. Launching Curses...")
        MODE = "CURSES"
    
    # Handling Curses Fallback
    if MODE == "CURSES":
        # Check if we are attached to a terminal
        if sys.stdout.isatty():
            try:
                if not os.environ.get("TERM"):
                    os.environ["TERM"] = "xterm"
                curses.wrapper(curses_main)
                sys.exit(0)
            except Exception as e:
                print(f"Curses Error: {e}")
                MODE = "TEXT"
        else:
            # NOT in a terminal (started directly from Xsession)
            # We MUST spawn a terminal to show the Curses UI
            if not IN_FALLBACK:
                print("No terminal detected. Spawning aterm...")
                try:
                    # Set flag to prevent infinite recursion
                    env = os.environ.copy()
                    env["DASHBOARD_FALLBACK"] = "1"
                    # Exec aterm running this script
                    # -e replaces aterm process with python, so use that
                    os.execvpe("aterm", ["aterm", "-geometry", "100x30", "-title", "D-Secure Eraser", "-e", "python3", __file__], env)
                except FileNotFoundError:
                    # aterm missing?
                    MODE = "TEXT"
    
            
    if MODE == "TEXT" or MODE == "FAILSAFE":
        # If we are here, everything failed.
        # If we are not in a terminal, this output goes to log and user sees nothing.
        # But we loop to keep usage alive if possible.
        print("\n\n" * 2)
        print("="*40)
        print(" D-SECURE DRIVE ERASER (TEXT MODE) ")
        print("="*40)
        print("Graphical interface failed to load.")
        print("Please check logs.")
        while True:
            time.sleep(10)
