import os, random, string, json, time, requests, threading
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

ACCESS_TOKEN = "rihalrauf"

HTML = """<!DOCTYPE html>
<html>
<head><title>TikTok Engine</title>
<style>
*{margin:0;padding:0;box-sizing:border-box;}
body{font-family:Arial,sans-serif;background:#0a0a23;color:#fff;display:flex;justify-content:center;align-items:center;min-height:100vh;}
.box{background:#16213e;padding:25px;border-radius:12px;width:450px;}
h1{color:#e94560;text-align:center;margin-bottom:15px;}
label{display:block;margin:8px 0 3px;color:#aaa;font-size:13px;}
input,textarea,select{width:100%;padding:8px;background:#0f3460;border:1px solid #1a4a8a;color:#fff;border-radius:5px;margin-bottom:5px;}
.btn{width:100%;padding:10px;background:#e94560;color:#fff;border:none;border-radius:5px;cursor:pointer;margin-top:10px;font-weight:bold;}
.btn:disabled{background:#444;}
.flex{display:flex;gap:8px;}
.half{flex:1;}
.grey{background:#333;}
.log{background:#0a0a23;padding:8px;margin-top:10px;min-height:50px;color:#0f0;font-size:12px;font-family:monospace;border-radius:5px;overflow-y:auto;max-height:150px;}
.s{display:flex;justify-content:space-between;margin:8px 0;}
.b{background:#0f3460;padding:5px 10px;border-radius:5px;text-align:center;}
.b .n{font-size:18px;font-weight:bold;color:#e94560;}
.b .l{font-size:9px;color:#888;}
</style></head>
<body>
<div class="box">
<h1>TikTok Report</h1>
<label>Username</label>
<input type="text" id="t" placeholder="target username">
<label>Count</label>
<input type="number" id="c" value="20" min="1" max="500">
<label>Reason</label>
<select id="r">
<option value="spam">Spam</option>
<option value="harassment">Harassment</option>
<option value="hate_speech">Hate Speech</option>
<option value="nudity">Nudity</option>
<option value="violence">Violence</option>
</select>
<label>Proxies</label>
<textarea id="p" rows="2"></textarea>
<div class="s">
<div class="b"><div class="n" id="s">0</div><div class="l">OK</div></div>
<div class="b"><div class="n" id="f">0</div><div class="l">Fail</div></div>
<div class="b"><div class="n" id="tot">0</div><div class="l">Total</div></div>
</div>
<div class="flex">
<button class="btn half" id="go" onclick="go()">START</button>
<button class="btn half grey" id="st" onclick="stp()" disabled>STOP</button>
</div>
<div class="log" id="log">Ready.</div>
</div>
<script>
let tid=null;let iv=null;const tk='{{ TOK }}';
function go(){
const x=document.getElementById('t').value.trim();
if(!x){alert('Username?');return;}
document.getElementById('go').disabled=true;document.getElementById('st').disabled=false;
document.getElementById('log').innerHTML='Running...';
const px=document.getElementById('p').value.split('\\n').filter(a=>a.trim());
fetch('/s',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({target:x,count:parseInt(document.getElementById('c').value),reason:document.getElementById('r').value,proxies:px,token:tk})})
.then(r=>r.json()).then(d=>{if(d.error){alert(d.error);rst();return;}tid=d.task_id;poll();}).catch(e=>{alert('Err');rst();});}
function stp(){if(!tid)return;fetch('/sp',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task_id:tid,token:tk})});}
function poll(){if(iv)clearInterval(iv);iv=setInterval(()=>{if(!tid){clearInterval(iv);return;}
fetch('/st',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task_id:tid,token:tk})}).then(r=>r.json()).then(d=>{document.getElementById('s').textContent=d.success||0;document.getElementById('f').textContent=d.fail||0;document.getElementById('tot').textContent=d.total||0;if(d.log)document.getElementById('log').innerHTML=d.log.slice(-300).replace(/\\n/g,'<br>');if(d.done){clearInterval(iv);rst();document.getElementById('log').innerHTML+='<br>Done!';}});},800);}
function rst(){document.getElementById('go').disabled=false;document.getElementById('st').disabled=true;}
</script></body></html>"""

RS={"spam":7,"harassment":3,"hate_speech":4,"nudity":2,"violence":1}

class T:
    def __init__(self,target,count,reason,proxies):
        self.target=target;self.total=count;self.reason=reason;self.proxies=proxies
        self.success=0;self.fail=0;self.running=True;self.done=False;self.logs=[]
    def lg(self,m):
        self.logs.append(f"[{time.strftime('%H:%M:%S')}] {m}")
        if len(self.logs)>30:self.logs=self.logs[-30:]
    def go(self):
        for i in range(self.total):
            if not self.running:break
            p=random.choice(self.proxies) if self.proxies else None
            pd={"http":p,"https":p} if p else None
            h={"User-Agent":"Mozilla/5.0 (Android 13)","Content-Type":"application/x-www-form-urlencoded","Accept-Language":"en",
               "Cookie":f"sid={''.join(random.choices(string.ascii_letters+string.digits,k=16))}"}
            pl={"object_id":self.target,"object_type":1,"reason_type":RS.get(self.reason,7),"source":0}
            try:
                r=requests.post("https://www.tiktok.com/api/report/user/",headers=h,data=pl,proxies=pd,timeout=8)
                ok=r.status_code==200
            except:ok=False
            if ok:self.success+=1
            else:self.fail+=1
            if (i+1)%5==0:self.lg(f"[{i+1}/{self.total}] OK:{self.success} FAIL:{self.fail}")
        self.done=True;self.lg(f"Done! OK:{self.success} FAIL:{self.fail}")
    def stp(self):self.running=False;self.lg("Stopped")

tasks={}

@app.route('/')
def idx():
    if request.args.get('token','')!=ACCESS_TOKEN:return "<h2>Denied</h2>",403
    return render_template_string(HTML,TOK=ACCESS_TOKEN)

@app.route('/<t>')
def idx2(t):
    if t!=ACCESS_TOKEN:return "<h2>Denied</h2>",403
    return render_template_string(HTML,TOK=t)

@app.route('/s',methods=['POST'])
def api_s():
    d=request.get_json()
    if d.get('token')!=ACCESS_TOKEN:return jsonify({"error":"Invalid token"}),403
    target=d.get('target','').strip()
    if not target:return jsonify({"error":"Target required"}),400
    tid=''.join(random.choices(string.ascii_lowercase+string.digits,k=10))
    t=T(target,min(int(d.get('count',20)),500),d.get('reason','spam'),d.get('proxies',[]))
    tasks[tid]=t
    threading.Thread(target=t.go,daemon=True).start()
    return jsonify({"task_id":tid})

@app.route('/sp',methods=['POST'])
def api_sp():
    d=request.get_json()
    if d.get('token')!=ACCESS_TOKEN:return jsonify({"error":"Invalid token"}),403
    if d.get('task_id') in tasks:tasks[d['task_id']].stp()
    return jsonify({"ok":1})

@app.route('/st',methods=['POST'])
def api_st():
    d=request.get_json()
    if d.get('token')!=ACCESS_TOKEN:return jsonify({"error":"Invalid token"}),403
    tid=d.get('task_id')
    if tid in tasks:
        t=tasks[tid]
        return jsonify({"success":t.success,"fail":t.fail,"total":t.total,"done":t.done,"log":'\n'.join(t.logs[-20:])})
    return jsonify({"error":"Not found"}),404

if __name__=='__main__':
    port=int(os.environ.get('PORT',5000))
    print(f"App: http://0.0.0.0:{port}/?token={ACCESS_TOKEN}")
    app.run(host='0.0.0.0',port=port)
