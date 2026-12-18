import threading
from queue import Queue, Empty
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from features import screenshot, TOOLS, defaults, process

import re
from time import perf_counter

LIGHT = ("#f5f7fa","#edf1f6","#ffffff","#202934","#526378","#d8dfe8","#0067bb","#e0edfc","#e3e9f1","#166846","#924111")
DARK = ("#20242b","#191d23","#292e36","#edf2fa","#b2becd","#424b58","#85c6ff","#263f59","#343d49","#8cdeb5","#ffc297")
ICONS = ["\ue943","\ue8ef","\ue943","\ue774","\ue9d9","\ue8ab","\ue72e","\ue964","\ue80a","\ue8ec","\ue890","\ue823","\ue722"]


def write(w,s):
    w.config(state="normal")
    w.delete("1.0" if isinstance(w,tk.Text) else 0,"end")
    w.insert("end",s)
    if isinstance(w,tk.Text):
        w.edit_reset()


def read(w):
    return w.get("1.0","end-1c") if isinstance(w,tk.Text) else w.get()


class Action(tk.Canvas):
    """Rounded primary action with keyboard and pointer support."""
    def __init__(self,parent,label,command):
        super().__init__(parent,bg=parent["bg"],highlightthickness=0,takefocus=1,cursor="hand2")
        self.command=command
        self.label=label
        self.enabled=True
        self.bind("<Configure>",self.paint)
        for event in ("<Enter>","<Leave>","<FocusIn>","<FocusOut>"):
            self.bind(event,self.paint)
        for event in ("<ButtonRelease-1>","<space>","<Return>"):
            self.bind(event,lambda e:self.invoke())
        from tkinter.font import Font
        self.font=Font(family="Segoe UI",size=10,weight="bold")
        self.config(width=self.font.measure(label)+38,height=self.font.metrics("linespace")+16)

    def invoke(self):
        if self.enabled:
            self.command()

    def paint(self,event=None):
        self.delete("all")
        w,h=self.winfo_width()-2,self.winfo_height()-2
        hot=self.focus_get()==self or self.winfo_containing(*self.winfo_pointerxy())==self
        color=("#005493" if hot else "#0067bb") if self.enabled else "#657487"
        self.create_polygon(2,9,2,2,9,2,w-7,2,w,2,w,9,w,h-7,w,h,w-7,h,9,h,2,h,2,h-7,
                            smooth=True,fill=color)
        self.create_text(w/2+1,h/2+1,text=self.label,font=self.font,fill="white")


class App:
    def __init__(self,root):
        self.root=root
        self.screen = screenshot.Screen()
        root.title("Integration Developer Toolbox")
        root.geometry(f"{min(1160,root.winfo_screenwidth()-50)}x{min(780,root.winfo_screenheight()-100)}")
        root.minsize(800,580)
        self.cache={}
        self.tool=None
        self.results=Queue()
        self.busy=set()
        self.status={}
        self.dark=False
        self.style=ttk.Style()
        self.native=self.style.theme_use()
        self.layout()
        root.bind("<Control-Return>",lambda event:self.run())
        root.after(60,self.poll)

    def layout(self):
        if self.tool:
            self.save()
        for child in self.root.winfo_children():
            child.destroy()
        self.bg,nav,self.card,self.fg,self.muted,self.edge,self.blue,self.selected,self.hover,self.green,self.orange=DARK if self.dark else LIGHT
        self.style.theme_use("clam" if self.dark else self.native)
        self.style.configure(".",font=("Segoe UI",10),background=self.bg,foreground=self.fg,
                             fieldbackground=self.card,bordercolor=self.edge,arrowcolor=self.fg,
                             lightcolor=self.edge,darkcolor=self.edge,insertcolor=self.fg)
        self.style.configure("TButton",padding=(7,4),width=-5)
        if self.dark:
            self.style.map("TButton",background=[("active",self.hover)],foreground=[("disabled",self.muted)])
            self.style.map("TCombobox",fieldbackground=[("readonly",self.card)],foreground=[("readonly",self.fg)])
        self.root.configure(bg=self.edge)
        side=tk.Frame(self.root,bg=nav)
        side.pack(side="left",fill="y")
        self.label(side,"Developer Toolbox",12,"bold").pack(anchor="w",padx=17,pady=(20,16))
        ttk.Button(side,text="Light mode" if self.dark else "Dark mode",command=self.toggle).pack(side="bottom",fill="x",padx=14,pady=14)
        self.buttons={}
        for i,name in enumerate(TOOLS):
            row=tk.Frame(side,bg=nav,takefocus=1,cursor="hand2")
            row.pack(fill="both",expand=True,padx=7,pady=1)
            mark=tk.Frame(row,width=3,bg=nav)
            mark.pack(side="left",fill="y",pady=8)
            icon=tk.Label(row,text=ICONS[i%len(ICONS)],font=("Segoe MDL2 Assets",11),bg=nav,fg=self.muted)
            icon.pack(side="left",padx=(9,8))
            label=self.label(row,name)
            label.pack(side="left",padx=(0,12))
            self.buttons[name]=(row,mark,icon,label)
            for widget in self.buttons[name]:
                widget.bind("<Button-1>",lambda e,n=name:self.show(n))
                widget.bind("<Enter>",lambda e,n=name:self.highlight(n,True))
                widget.bind("<Leave>",lambda e,n=name:self.highlight(n))
            row.bind("<Return>",lambda e,n=name:self.show(n))
            row.bind("<FocusIn>",lambda e,n=name:self.highlight(n,True))
            row.bind("<FocusOut>",lambda e,n=name:self.highlight(n))
        self.main=tk.Frame(self.root,bg=self.bg,padx=20,pady=14)
        self.main.pack(fill="both",expand=True,padx=(1,0))
        name=self.tool or "JSON Formatter"
        self.tool=None
        self.show(name)

    def label(self,parent,text,size=10,weight="normal",color=None):
        return tk.Label(parent,text=text,bg=parent["bg"],fg=color or self.fg,
                        font=("Segoe UI",size,weight),anchor="w",justify="left")

    def toggle(self):
        self.dark=not self.dark
        self.layout()

    def highlight(self,name,hot=False):
        row,mark,icon,label=self.buttons[name]
        active=name==self.tool
        bg=self.selected if active else self.hover if hot else row.master["bg"]
        row.config(bg=bg)
        mark.config(bg=self.blue if active else bg)
        icon.config(bg=bg,fg=self.blue if active else self.muted)
        label.config(bg=bg,fg=self.blue if active else self.fg)

    def save(self):
        if self.tool == screenshot.NAME:
            return
        self.cache[self.tool]=(self.mode.get(),[read(w) for w in self.fields],read(self.out))

    def editor(self,parent):
        frame=tk.Frame(parent,bg=self.card)
        frame.pack(fill="both",expand=True,pady=(4,8))
        gutter=tk.Canvas(frame,width=42,bg=self.card,highlightthickness=0,height=1)
        gutter.pack(side="left",fill="y")
        w=tk.Text(frame,width=1,height=2,bg=self.card,fg=self.fg,insertbackground=self.fg,
                  font=("Consolas",11),wrap="char",relief="flat",padx=6,pady=6,undo=True,
                  selectbackground="#286ab0",selectforeground="white")
        bar=ttk.Scrollbar(frame,command=w.yview)
        bar.pack(side="right",fill="y")
        w.pack(fill="both",expand=True)
        def redraw(*args):
            if len(args)==2:
                bar.set(*args)
            gutter.delete("all")
            line=int(w.index("@0,0").split(".")[0])
            while True:
                info=w.dlineinfo(f"{line}.0")
                if not info:
                    break
                gutter.create_text(36,info[1]+info[3]/2,text=str(line),anchor="e",
                                   font=("Consolas",10),fill=self.muted)
                line+=1
                if w.compare(f"{line}.0",">=","end"):
                    break
        w.config(yscrollcommand=redraw)
        w.bind("<Configure>",redraw)
        if self.tool in ("JSON Formatter","JSON Compare","Data Masking","JWT Decoder","XML Converter","API Tester"):
            for tag,color in [("key",self.blue),("value",self.green),("literal",self.orange)]:
                w.tag_configure(tag,foreground=color)
            pending=None
            def colorize():
                nonlocal pending
                pending=None
                for tag in ("key","value","literal"):
                    w.tag_remove(tag,"1.0","end")
                if int(w.index("end").split(".")[0])>3000 or w.compare("1.0+60001c","<","end-1c"):
                    return
                for m in re.finditer(r'"(?:[^"\\]|\\.)*"(?P<key>(?=\s*:))?|(?P<literal>\b(?:true|false|null|\d+)\b)',read(w)):
                    w.tag_add(m.lastgroup or "value",f"1.0+{m.start()}c",f"1.0+{m.end()}c")
            def changed(event):
                nonlocal pending
                if w.edit_modified():
                    w.edit_modified(False)
                    if pending:
                        w.after_cancel(pending)
                    pending=w.after(180,colorize)
            w.bind("<<Modified>>",changed)
            w.bind("<Destroy>",lambda e:w.after_cancel(pending) if pending else None)
        return w

    def panel(self,parent):
        frame=tk.Frame(parent,bg=self.card,highlightbackground=self.edge,highlightthickness=1,padx=12,pady=8)
        parent.add(frame,minsize=225,stretch="always")
        return frame

    def show(self,name):
        old=self.tool
        if old:
            self.save()
        self.tool=name
        for key in self.buttons:
            self.highlight(key)
        for child in self.main.winfo_children():
            child.destroy()
        if name == screenshot.NAME:
            self.screen.show(self, Action)
            return
        modes,*spec=TOOLS[name]
        mode,values,result=self.cache.get(name,(modes.split("|")[0],[defaults.get(name,""),"",""],""))
        top=tk.Frame(self.main,bg=self.bg)
        top.pack(fill="x",pady=(0,12))
        self.label(top,name,17,"bold").pack(side="left")
        self.mode=tk.StringVar(value=mode)
        self.go=Action(top,"Send request" if name=="API Tester" else "Process",self.run)
        self.go.pack(side="right")
        self.clearbtn=ttk.Button(top,text="Clear",command=self.clear)
        self.clearbtn.pack(side="right",padx=8)
        if modes:
            ttk.Combobox(top,values=modes.split("|"),state="readonly",textvariable=self.mode,
                         font=("Segoe UI",10),width=13).pack(side="right",ipady=3)
        footer=tk.Frame(self.main,bg=self.bg)
        footer.pack(side="bottom",fill="x",pady=(10,0))
        self.note=self.label(footer,"",9,color=self.muted)
        self.note.pack(side="left")
        self.label(footer,"Ctrl + Enter   ·   Run",9,color=self.muted).pack(side="right")
        pane=tk.PanedWindow(self.main,orient="horizontal",bg=self.bg,bd=0,sashwidth=10,
                            sashrelief="flat",showhandle=True,handlesize=7,handlepad=80)
        pane.pack(fill="both",expand=True)
        left=self.panel(pane)
        right=self.panel(pane)
        pane.bind("<Map>",lambda e:pane.sash_place(0,pane.winfo_width()//2,0))
        self.fields=[]
        for field,value in zip(spec,values):
            line=tk.Frame(left,bg=self.card)
            line.pack(fill="x",pady=(3,4))
            if field[0]=="t":
                w=self.editor(left)
            else:
                w=ttk.Entry(left,font=("Consolas",11),width=1)
                w.pack(fill="x",ipady=5,pady=(3,12))
            if field[0]=="f" or (field[0]=="t" and name not in ("JWT Decoder","API Tester")):
                ttk.Button(line,text="Browse…",command=lambda x=w:self.browse(x)).pack(side="right")
            title=self.label(line,field[1:],10,"bold")
            title.pack(side="left",fill="x",expand=True)
            title.bind("<Configure>",lambda e:e.widget.config(wraplength=max(80,e.width-5)))
            write(w,value)
            self.fields.append(w)
        row=tk.Frame(right,bg=self.card)
        row.pack(fill="x",pady=(3,4))
        self.label(row,"Output",10,"bold").pack(side="left")
        ttk.Button(row,text="Copy output",command=self.copy).pack(side="right")
        self.out=self.editor(right)
        self.display(result)
        self.fields[0].focus_set()

    def display(self,s):
        write(self.out,s)
        self.out.config(state="disabled")
        self.go.enabled=self.tool not in self.busy
        self.go.paint()
        self.clearbtn.config(state="normal" if self.go.enabled else "disabled")
        self.note.config(text=self.status.get(self.tool,"Ready"))

    def browse(self,w):
        path=filedialog.askopenfilename()
        if path:
            try:
                if isinstance(w,tk.Text):
                    with open(path,encoding="utf-8-sig") as f:
                        write(w,f.read())
                else:
                    write(w,path)
            except Exception as e:
                self.display(str(e))

    def clear(self):
        for w in self.fields:
            write(w,"")
        self.status.pop(self.tool,None)
        self.display("")

    def copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(read(self.out))
        self.note.config(text="Output copied")

    def run(self):
        if self.tool == screenshot.NAME:
            return self.screen.run()
        name,mode=self.tool,self.mode.get()
        if name in self.busy:
            return
        args=[read(w) for w in self.fields]
        if name=="API Tester" and mode not in ("GET","HEAD"):
            if not messagebox.askyesno("Confirm request",f"Send {mode} to {args[0]}?\nThis can change server data."):
                return
        self.busy.add(name)
        self.status[name]="Working…"
        self.display("Working…")
        def work():
            start=perf_counter()
            state="Done"
            try:
                s=process(name,mode,args)
            except Exception as e:
                state="Error"
                s=f"{type(e).__name__} • {e}"
            self.results.put((name,s,f"{state}   ·   {(perf_counter()-start)*1000:.1f} ms"))
        threading.Thread(target=work,daemon=True).start()

    def poll(self):
        try:
            while True:
                name,s,status=self.results.get_nowait()
                self.busy.remove(name)
                self.status[name]=status
                if name==self.tool:
                    self.display(s)
                else:
                    mode,args,_=self.cache[name]
                    self.cache[name]=(mode,args,s)
        except Empty:
            self.root.after(80,self.poll)


if __name__=="__main__":
    import sys
    if sys.platform == "win32":
        # Match the selection overlay to physical pixels on scaled displays.
        screenshot.c.windll.user32.SetProcessDPIAware()
    root=tk.Tk()
    App(root)
    root.mainloop()

