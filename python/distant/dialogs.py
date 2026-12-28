"""Messages and questions with the look of the game: those of tkinter.messagebox have the look of the system."""
from tkinter import Button, Frame, Label, TclError, Toplevel
from tools import DANGER, DANGER_HOVER

question_open = False


def show(parent, title, text, buttons):
    """Wait for a click on one of the buttons: (text, value, whether it is dangerous). Returns its value, or the
    value of the last button if the window is closed."""
    answer = buttons[-1][1]
    window = Toplevel(parent)
    window.withdraw()  # until it is at its place
    window.title(title)
    window.resizable(False, False)

    def choose(value):
        nonlocal answer
        answer = value
        window.destroy()

    Label(window, text=title, font=("Arial", 16, "bold")).grid(row=0, padx=30, pady=(20, 5))
    Label(window, text=text, font=("Arial", 12), wraplength=420).grid(row=1, padx=30, pady=5)
    line = Frame(window)
    line.grid(row=2, pady=(10, 20))
    for column, (button_text, value, dangerous) in enumerate(buttons):
        button = Button(line, text=button_text, font=("Arial", 12), command=lambda value=value: choose(value))
        if dangerous:
            button.configure(background=DANGER, activebackground=DANGER_HOVER, foreground="white")
        button.grid(row=0, column=column, padx=10)
    window.bind("<Escape>", lambda event: window.destroy())
    if not buttons[0][2]:
        window.bind("<Return>", lambda event: choose(buttons[0][1]))

    window.update_idletasks()
    width, height = window.winfo_reqwidth(), window.winfo_reqheight()
    if parent.winfo_viewable():
        window.transient(parent)
        x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - height) // 3
    else:  # a transient window would be hidden like its parent
        x, y = (window.winfo_screenwidth() - width) // 2, (window.winfo_screenheight() - height) // 3
    window.geometry(f"+{max(x, 0)}+{max(y, 0)}")
    window.deiconify()
    previous = parent.grab_current()  # another window may already block the clicks
    try:
        window.wait_visibility()
        window.grab_set()
        window.focus_force()
        parent.wait_window(window)
        if previous is not None and previous.winfo_exists():
            previous.grab_set()
    except TclError:
        pass  # the whole program is closing
    return answer


def inform(parent, title, text):
    show(parent, title, text, [("OK", None, False)])


def ask(parent, title, text, yes, dangerous=True):
    """Whether the player clicked on the button named `yes`, and not on Cancel."""
    global question_open
    if question_open:
        return False  # the cross of the main window still works meanwhile: don't ask twice
    question_open = True
    try:
        return show(parent, title, text, [(yes, True, dangerous), ("Cancel", False, False)])
    finally:
        question_open = False
