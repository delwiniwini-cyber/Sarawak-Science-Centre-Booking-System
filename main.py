"""Direct native desktop entry point for SSCBS."""
from pathlib import Path
import os
import traceback


# [R9] Start Tk on the calling thread and display the window before loading models.
# [R10] Keep startup and presentation separate.
def main():
    import tkinter as tk
    print('Opening SSCBS desktop window directly...', flush=True)
    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise RuntimeError('Tkinter could not open a desktop window. Use local Jupyter in a graphical desktop environment and check the matching Python/Tk installation. Original error: ' + str(error)) from error

    root.title('Sarawak Science Centre | Starting')
    root.configure(bg='#eef5f8')
    width = max(400, min(1150, root.winfo_screenwidth() - 40))
    height = max(300, min(760, root.winfo_screenheight() - 100))
    root.geometry(f'{width}x{height}+10+10')
    loading = tk.Frame(root, bg='#12364c', padx=30, pady=30)
    loading.pack(fill='both', expand=True)
    tk.Label(loading, text='SARAWAK SCIENCE CENTRE', bg='#12364c', fg='white', font=('Segoe UI', 20, 'bold')).pack(pady=(30, 12))
    tk.Label(loading, text='Opening the visitor booking system…', bg='#12364c', fg='#abe4ed', font=('Segoe UI', 12)).pack()
    root.deiconify()

    def foreground():
        try:
            root.lift()
            root.attributes('-topmost', True)
            root.after(800, lambda: root.attributes('-topmost', False))
        except tk.TclError:
            pass

    def ready():
        if not root.winfo_ismapped():
            root.after(150, ready)
            return
        print('SSCBS window initialised. Use Alt+Tab if it is behind the browser.', flush=True)
        marker = os.environ.get('SSCBS_READY_FILE')
        if marker:
            try:
                Path(marker).write_text('window initialised\n', encoding='utf-8')
            except OSError as error:
                print(f'Could not write startup marker: {error}', flush=True)

    def build():
        try:
            print('Loading booking modules and interface...', flush=True)
            from gui import BookingGUI
            loading.destroy()
            root.booking_app = BookingGUI(root)
            root.after(100, ready)
        except Exception:
            details = traceback.format_exc()
            print(details, flush=True)
            try:
                for widget in root.winfo_children():
                    widget.destroy()
                root.title('SSCBS | Startup error')
                tk.Label(root, text='The booking interface could not load', font=('Segoe UI', 16, 'bold'), bg='#eef5f8', fg='#12364c').pack(pady=12)
                tk.Label(root, text='Read the error below. If a package is missing, close this window and run the notebook setup cell.', wraplength=650, bg='#eef5f8').pack(padx=16, pady=6)
                box = tk.Text(root, wrap='word', height=14)
                box.pack(fill='both', expand=True, padx=16, pady=12)
                box.insert('1.0', details)
                box.configure(state='disabled')
                tk.Button(root, text='Close', command=root.destroy).pack(pady=12)
            except tk.TclError:
                pass

    root.after(30, foreground)
    root.after(150, build)
    try:
        root.mainloop()
    finally:
        try:
            if root.winfo_exists():
                root.destroy()
        except tk.TclError:
            pass


if __name__ == '__main__':
    main()
