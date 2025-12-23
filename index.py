from tkinter import (Tk, Frame, Button, Label, filedialog, messagebox, 
                     Toplevel, Menu, Entry, Scrollbar, Canvas, PhotoImage)
from flask import Flask, send_from_directory, render_template_string
from multiprocessing import Process, freeze_support
import webbrowser
import os
import json
import sys

# get data path
data = {}
path = os.path.join(os.path.expanduser('~'), '.server', "data.json")
if not os.path.exists(os.path.dirname(path)):
    os.makedirs(os.path.dirname(path), exist_ok=True)

running_servers = {} # port -> process

# load data
def load():
    global data
    try:
        if not os.path.exists(path):
            data = {}
            return
        
        with open(path, "r") as f:
            raw = f.read().strip()
            if raw == "":
                data = {}
            else:
                data = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        data = {}
    except FileNotFoundError:
        with open(path, "w") as f:
            json.dump({}, f)

# save data
def save():
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def open_server(base_dir:str, port:int, debug:bool=False):
        app = Flask(f'server_{port}')

        # Serve static files (CSS, JS, images)
        @app.route("/<path:filename>")
        def static_files(filename):
            return send_from_directory(base_dir, filename)

        # Load and serve index.html
        @app.route("/")
        def index():
            index_path = os.path.join(base_dir, "index.html")
            if not os.path.exists(index_path):
                return "index.html not found", 404
            return send_from_directory(base_dir, "index.html")
    
        app.run(port=port, debug=debug, use_reloader=False)

class ServerFrame(Frame):
    def __init__(self, master:Tk, **kwargs):
        super().__init__(master=master, **kwargs)
        self.master = master
    
    def add_item(self, name: str, port: str, folder: str):
        def run_server():
            run_btn.config(state='disabled')
            stop_btn.config(state='normal')
        
            p = Process(
                target=open_server,
                args=(folder, int(port), False),
                daemon=True
            )
            p.start()
            running_servers[int(port)] = p

            url = f'http://127.0.0.1:{port}'
            if messagebox.askyesno(title='Ran Successfully',
                                 message=f'The port is open as {url}\n\nWould you like to open it?'):
                webbrowser.open(url, 0)        

        def close_server():
            print(f'Stoping Server\n Name - >{name}\n Port - > {port}')
            stop_btn.config(state='disabled')
            run_btn.config(state='normal')
            p = running_servers.get(int(port))
            if p and p.is_alive():
                p.terminate()
                p.join()
                del running_servers[int(port)]
            print('Server successfully stopped')

        frame = Frame(self, background='green')

        name_lbl = Label(frame, text=name, font='Consolas 13 bold')
        port_lbl = Label(frame, text=port, font='Consolas 13 bold')
        run_btn = Button(frame, text='▶', command=run_server,
                          font='Consolas 12 bold', bg='green',
                          border=0)
        stop_btn = Button(frame, text='🛑', command=close_server,
                           font='Consolas 12 bold', bg='green',
                           border=0, state='disabled')

        name_lbl.pack(side='left', expand=True, fill='x', padx=25, pady=10, ipadx=60)
        port_lbl.pack(side='left', expand=True, fill='x', padx=25, pady=10, ipadx=60)
        run_btn.pack(side='left', padx=10, pady=10)
        stop_btn.pack(side='left', padx=10, pady=10)

        frame.pack(fill='x')
    
    def update_items(self):
        self.clear_all_items()
        load()
        
        if len(data) == 0:
            Label(self, text='No servers listed', font='Consolas 12 bold',
                   bg='#646464', fg='white').pack()
        for i, (j, k) in data.items():
            servers.add_item(i, j, k)
    
    def clear_all_items(self):
        for i in self.winfo_children():
            i.destroy()

if __name__ == "__main__":
    freeze_support()
    print('Starting Application')
    def open_dialog():
        def check_input(parent: Toplevel):
            if name.get() and port.get() and folder:
                if len(port.get()) < 4:
                    messagebox.showerror(parent=dialog, title="Wrong Port Number",
                                        message="Port Number is less than 1000")
                    return
                if name.get() in data.keys():
                    messagebox.showwarning(parent=dialog, title="Name Taken",
                                        message="The name inputed is already taken")
                    return
                data[name.get()] = [port.get(), folder]
                save()
                servers.update_items()
                parent.destroy()
            else:   
                messagebox.showerror(parent=dialog, title="Incomplete Data",
                                        message="Fill all fields")

        folder = filedialog.askdirectory(title='Select a folder that contains HTML files')
        if folder:
            dialog = Toplevel()
            dialog.transient(root)
            dialog.grab_set()
            dialog.title('Add Server')
            dialog.resizable(False, False)
            dialog.config(bg='black')
            dialog.geometry(f'300x130+{root.winfo_x()+10}+{root.winfo_y()+10}')

            Label(dialog, text='Name:', fg='white', font='Consolas 13 bold',
                   bg='black').grid(row=0, column=0, padx=(10, 2), pady=(10, 2))
            name = Entry(dialog, width=25, font='Consolas 13 bold')
            name.grid(row=0, column=1, padx=(2, 10), pady=(10, 2))
            
            Label(dialog, text='Port:', fg='white', font='Consolas 13 bold',
                   bg='black').grid(row=1, column=0, padx=(10, 2), pady=(2, 2))
            port = Entry(dialog, width=25, font='Consolas 13 bold')
            port.grid(row=1, column=1, padx=(2, 10), pady=(2, 2))

            enter = Button(dialog, text='Submit', fg='white', bg='green', 
                           font='Consolas 12 bold', width=10,
                            command=lambda: check_input(dialog))
            enter.grid(row=2, column=0, padx=10, columnspan=2, pady=(10, 10))

            root.wait_window(dialog)
            dialog.mainloop()
    
    def delete():
        def check_input():
            if name.get():
                if name.get() in data.keys():
                    del data[name.get()]
                    save()
                    servers.update_items()
                    dialog.destroy()
                else:
                    messagebox.showerror(parent=dialog, title='Name Error', message='The name %s is not found'%name.get())
        dialog = Toplevel()
        dialog.transient(root)
        dialog.grab_set()
        dialog.title('Remove Server')
        dialog.resizable(False, False)
        dialog.config(bg='black')
        dialog.geometry(f'330x100+{root.winfo_x()+10}+{root.winfo_y()+10}')

        Label(dialog, text='Name:', fg='white', font='Consolas 13 bold',
                bg='black').grid(row=0, column=0, padx=(10, 2), pady=(10, 2))
        name = Entry(dialog, width=25, font='Consolas 13 bold')
        name.grid(row=0, column=1, padx=(2, 10), pady=(10, 2))
        
        enter = Button(dialog, text='Submit', fg='white', bg='green', 
                font='Consolas 12 bold', width=10,
                command=check_input)
        enter.grid(row=1, column=0, padx=10, columnspan=2, pady=(10, 10))

        root.wait_window(dialog)
        dialog.mainloop()
    
    def clear():
        print('Clearing all the servers')
        servers.destroy()
        data.clear()
        save()

    # app initialization
    root = Tk()
    root.title('Server App')
    root.geometry('542x350')
    root.resizable(False, False)
    base = None
    if hasattr(sys, "_MEIPASS"):
        base = sys._MEIPASS #type: ignore
    else:
        base = os.path.dirname(__file__)
    print(base)
    root.iconphoto(True, PhotoImage(file=os.path.join(base, 'server.png')))

    # UI/UX 
    print(f"Setting up UI (Positioning window in {root.geometry()})")

    # menu for command
    commands = Menu(root)

    server = Menu(commands, tearoff=0)
    server.add_command(label='Add Server', command=open_dialog)
    server.add_command(label='Remove Server', command=delete)
    server.add_command(label='Clear All', command=clear)
    commands.add_cascade(menu=server, label="Commands")
    
    root.config(menu=commands)

    # Canvas for scrolling
    canvas = Canvas(root, bg="#646464", highlightthickness=0)
    canvas.pack(side="left", fill="both", expand=True)

    # Vertical scrollbar
    scrollbar = Scrollbar(root, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")

    # Configure canvas scrolling
    canvas.configure(yscrollcommand=scrollbar.set)

    #servers list and pack in the app
    servers = ServerFrame(root, bg='red')
    canvas.create_window((0, 0), window=servers, anchor='nw')

    # Bind resize and scroll region updates
    servers.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    print('Loading Data')
    servers.update_items()
    print('Finished Loading Data')

    # loop and update
    root.mainloop()
