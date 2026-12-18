import threading, time, zipfile
import toolbox as t
from tempfile import TemporaryDirectory
from http.server import HTTPServer, BaseHTTPRequestHandler

def run(n,*args,mode=None):
    name=list(t.TOOLS)[n]
    return t.process(name,mode or t.TOOLS[name][0].split("|")[0],list(args))

assert run(0,'{"x":1}')=='{\n  "x": 1\n}'
assert 'true' in run(1,'[true]','[1]')
assert run(2,run(2,'<a>one<b />two</a>'),mode="JSON → XML")=='<a>one<b />two</a>'
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"good")
with HTTPServer(("127.0.0.1",0),Handler) as server:
    threading.Thread(target=server.handle_request,daemon=True).start()
    assert run(3,f"http://127.0.0.1:{server.server_port}","","").endswith("good")
assert "ERROR 1" in run(4,"42","ERROR 42\nERROR 7")
assert run(5,run(5,"مرحبا"),mode="Decode")=="مرحبا"
assert "payload" in run(6,"e30.e30.")
assert "O''Brien" in run(7,"users","name\nO'Brien")
with TemporaryDirectory() as d:
    paths=[d+"/a.xlsx",d+"/b.xlsx"]
    for i,p in enumerate(paths):
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("xl/workbook.xml",'<workbook xmlns:r="r"><sheets><sheet name="Data" r:id="s"/></sheets></workbook>')
            z.writestr("xl/_rels/workbook.xml.rels",'<Relationships><Relationship Id="s" Target="worksheets/s.xml"/></Relationships>')
            z.writestr("xl/worksheets/s.xml",f'<worksheet><sheetData><row><c r="A1"><v>{i}</v></c></row></sheetData></worksheet>')
    assert "A1" in run(8,*paths)
assert len(set(run(9,"5").splitlines()))==5
assert "secret" not in run(10,"Password",'[{"password":"secret"}]')
assert "1970" in run(11,"0",mode="Seconds")
r=t.tk.Tk()
r.withdraw()
app=t.App(r)
for name in t.TOOLS:
    app.show(name)
    r.update()
from unittest.mock import patch
app.show("Screenshot")
sample=t.tk.PhotoImage(master=r,width=32,height=16)
sample.put("#336699",to=(0,0,32,16))
assert app.screen.choice.get()=="Rectangle"
assert t.screenshot.dib(sample)[40:44]==bytes([153,102,51,0])
part=t.screenshot.crop(sample,(2,3,12,9))
assert (part.width(),part.height())==(10,6)
app.screen.choice.set("Full screen")
with patch.object(t.screenshot,"capture",return_value=sample):
    app.run()
    r.after(650,r.quit)
    r.mainloop()
assert app.screen.image.get(0,0)==(51,102,153)
app.toggle()
with TemporaryDirectory() as folder:
    path=folder+"/sample.png"
    with patch.object(t.filedialog,"asksaveasfilename",return_value=path):
        app.screen.save()
    saved=t.tk.PhotoImage(file=path)
    assert (saved.width(),saved.height())==(32,16)
app.screen.clear()
assert app.screen.image is None
app.show("JSON Formatter")
t.write(app.fields[0],"{}")
app.go.invoke()
for i in range(50):
    r.update()
    if not app.busy:
        break
    time.sleep(.01)
assert t.read(app.out)=="{}"
r.destroy()
print("13 tools and GUI passed")