from flask import Flask, request, redirect, render_template_string, jsonify
import os, base64, time
from datetime import datetime

app = Flask(__name__)
PRODUCTS = []
EDIT_WINDOW = 15*60
EXPIRE_DAYS = 30
MY_MPESA_NUMBER = "0180359700"  # Pochi la Biashara - Alphonce
MY_WHATSAPP = "254180359700"  # WhatsApp yako

# --- BEI KULINGANA NA KILE MTU ANAPOST ---
CATEGORY_PRICES = {
    "Nguo / Viatu / Vitu Vidogo": 50,
    "Simu / Electronics / TV / Sofa": 100,
    "Pikipiki / Baiskeli / Mashine": 200,
    "Gari / TukTuk": 500,
    "Nyumba / Shamba / Plot": 1000,
}
# ------------------------------------------

def now_ts(): return int(time.time())
def get_price(p): return CATEGORY_PRICES.get(p.get('category','Simu / Electronics / TV / Sofa'), 100)
def time_left(p):
    exp = p['created'] + EXPIRE_DAYS*24*3600
    left = exp - now_ts()
    if left <= 0: return "Expired"
    d = left//86400; h = (left%86400)//3600
    if d>0: return f"{d} days left"
    return f"{h}h left"
def can_edit(p): return (now_ts() - p['created']) <= EDIT_WINDOW
def can_delete(p):
    return datetime.fromtimestamp(p['created']).date() == datetime.now().date() or can_edit(p)
def is_expired(p): return (now_ts() - p['created']) > EXPIRE_DAYS*24*3600
def clean_expired():
    global PRODUCTS
    PRODUCTS = [p for p in PRODUCTS if not is_expired(p)]

STYLE = """
<style>
*{box-sizing:border-box;font-family:Arial,sans-serif}
body{margin:0;background:#f2f2f2}
.top{background:#ff7a00;color:white;padding:20px 15px 25px}
.top h1{margin:0;font-size:36px}
.badge{background:white;color:#ff7a00;padding:5px 12px;border-radius:20px;font-size:14px;font-weight:bold}
.top p{margin:8px 0 15px;font-size:14px;line-height:1.4}
.install{background:black;color:white;border:none;padding:12px 18px;border-radius:30px;font-weight:bold;width:100%;margin-top:10px;font-size:15px}
.search-row{display:flex;gap:8px;margin-bottom:8px}
.search-row input,.search-row select{flex:1;padding:13px;border-radius:12px;border:none;font-size:15px}
.search-btn{background:black;color:white;border:none;padding:13px 20px;border-radius:12px;font-weight:bold}
.wrap{padding:12px;max-width:600px;margin:0 auto}
.welcome{background:white;border:2px solid #ff7a00;border-radius:16px;padding:16px;text-align:center}
.welcome h2{margin:0}
.sell-box{background:black;color:white;border-radius:16px;padding:18px;display:flex;justify-content:space-between;align-items:center;margin:12px 0}
.sell-box h3{margin:0 0 5px}
.sell-box p{margin:0;font-size:13px;opacity:0.8}
.sell-btn{background:#ff7a00;color:white;text-decoration:none;padding:14px 18px;border-radius:12px;font-weight:bold;text-align:center}
.card{background:white;border-radius:16px;padding:16px;margin-bottom:12px;box-shadow:0 2px 8px rgba(0,0,0,0.06)}
.card h3{margin:0;font-size:20px}
.price{color:#ff7a00;font-weight:bold;font-size:22px;margin:6px 0}
.meta{color:#666;font-size:14px}
.cat-tag{display:inline-block;background:#e3f2fd;color:#1565c0;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold}
.time-tag{display:inline-block;background:#fff3e0;color:#e65100;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold;margin-top:6px}
.time-tag.soon{background:#ffdddd;color:#cc0000}
.prod-img{width:100%;border-radius:12px;margin:10px 0;max-height:300px;object-fit:cover}
.wa{display:block;background:#25D366;color:white;text-align:center;padding:13px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:10px}
.del{display:block;background:#ffdddd;color:#cc0000;text-align:center;padding:10px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:8px;font-size:14px}
.edit{display:block;background:#fff3e0;color:#e65100;text-align:center;padding:10px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:8px;font-size:14px}
.renew{display:block;background:#0a7a42;color:white;text-align:center;padding:13px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:8px}
.pay-btn{display:block;background:#0a7a42;color:white;text-align:center;padding:16px;border-radius:12px;text-decoration:none;font-weight:bold;font-size:18px;margin-top:12px}
input,select{width:100%;padding:13px;margin:7px 0;border:1px solid #ddd;border-radius:12px;font-size:15px}
label{font-weight:bold;font-size:14px}
.post-btn{background:#ff7a00;color:white;border:none;width:100%;padding:15px;border-radius:12px;font-weight:bold;font-size:16px}
.photo-box{border:2px dashed #ff7a00;border-radius:12px;padding:15px;text-align:center;background:#fff8f0;margin:7px 0}
.notice{background:#fff3cd;border:1px solid #ffcc00;border-radius:10px;padding:10px;font-size:13px;margin:8px 0}
.pay-box{background:#e8f5e9;border:2px solid #0a7a42;border-radius:16px;padding:18px;text-align:center}
.price-table{width:100%;border-collapse:collapse;font-size:13px;margin:10px 0}
.price-table td{padding:8px;border-bottom:1px solid #eee}
.price-table td:last-child{font-weight:bold;text-align:right;color:#e65100}
</style>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#ff7a00">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="MTAANI">
<script>
let deferredPrompt;
window.addEventListener('beforeinstallprompt', (e)=>{e.preventDefault(); deferredPrompt=e; document.getElementById('installBtn').style.display='block';});
function installApp(){ if(deferredPrompt){deferredPrompt.prompt();} else {alert('Bonyeza ⋮ juu kulia > Add to Home Screen / Install app');} }
if('serviceWorker' in navigator){ navigator.serviceWorker.register('/sw.js'); }
</script>
"""

HOME = STYLE + """
<div class="top">
<h1>MTAANI 🔥 <span class="badge">by Alphonso</span></h1>
<p>Kenya's Marketplace - All 47 Counties | 276+ Towns | Created by Alphonso | Murang'a</p>
<button id="installBtn" class="install" onclick="installApp()" style="display:none">📥 DOWNLOAD APP - Install MTAANI</button>
<button class="install" onclick="installApp()">📥 DOWNLOAD / INSTALL APP</button>
<form method="get" action="/" style="margin-top:12px">
<div class="search-row">
<input type="text" name="q" placeholder="🔍 Search... sofa, phone" value="{{q}}">
<select name="county"><option>All Counties</option><option>Murang'a</option><option>Nairobi</option><option>Kiambu</option><option>Nyeri</option></select>
</div>
<div class="search-row">
<select name="town"><option>All Kenya</option><option>Murang'a Town</option><option>Kenol</option><option>Maragua</option></select>
<button class="search-btn">Search</button>
</div>
</form>
</div>
<div class="wrap">
<div class="welcome">
<h2>👋 Welcome to MTAANI!</h2>
<p>🎉 FREE FOR FIRST MONTH! Founded by <b>Alphonso</b> from Murang'a - Buy & Sell Anything in ALL Kenya.</p>
<table class="price-table">
<tr><td>👕 Nguo / Viatu / Vidogo</td><td>KSh 50 / mwezi</td></tr>
<tr><td>📱 Simu / Electronics / Sofa</td><td>KSh 100 / mwezi</td></tr>
<tr><td>🏍️ Pikipiki / Baiskeli</td><td>KSh 200 / mwezi</td></tr>
<tr><td>🚗 Gari / TukTuk</td><td>KSh 500 / mwezi</td></tr>
<tr><td>🏠 Nyumba / Shamba / Plot</td><td>KSh 1,000 / mwezi</td></tr>
</table>
<p style="font-size:12px;color:#666">Mwezi 1 ni BURE kwa zote! Kuanzia Mwezi 2 unalipa kulingana na unachopost.</p>
</div>
<div class="sell-box">
<div><h3>Do you have something to sell?</h3><p>Post it here, all Kenya will see you</p></div>
<a class="sell-btn" href="/post">+ SELL<br>NOW</a>
</div>
<h2>🔥 Products ({{products|length}}) - All Kenya</h2>
{% if products %}
{% for p in products %}
<div class="card">
<h3>{{p.name}}</h3>
<span class="cat-tag">{{p.category}}</span>
{% if p.photo %}<img class="prod-img" src="{{p.photo}}">{% endif %}
<div class="price">KSh {{p.price}}</div>
<div class="meta">📍 {{p.location}} • {{p.seller}}</div>
<br><span class="time-tag {% if p.days_left_num <= 2 %}soon{% endif %}">{% if p.is_paid %}💰 PAID • {% else %}🎉 FREE 1st Month • {% endif %}⏰ {{p.time_left}}</span>
<br><span style="font-size:12px;color:#666">Renew Mwezi 2: KSh {{p.renew_price}}</span>
{% if p.can_edit %}<div class="notice">✏️ Unaweza ku-EDIT kwa dakika {{p.edit_left}} zilizobaki tu!</div>{% endif %}
<a class="wa" href="https://wa.me/254{{p.phone}}?text=Niaje, nimeona {{p.name}} MTAANI, bado iko?" target="_blank">💬 Chat WhatsApp</a>
{% if p.can_edit %}<a class="edit" href="/edit/{{p.id}}">✏️ Edit Ad (15 Min Only)</a>{% endif %}
{% if p.can_delete %}<a class="del" href="/delete/{{p.id}}" onclick="return confirm('Futa hii ad?')">🗑️ Delete Ad</a>{% endif %}
{% if p.days_left_num <= 2 %}<a class="renew" href="/pay/{{p.id}}">🔄 RENEW - Lipa KSh {{p.renew_price}} kuendelea</a>{% endif %}
</div>
{% endfor %}
{% else %}
<div class="card" style="text-align:center">
<h2>🛒 Marketplace is still empty!</h2>
<p>You are the first in this town! Click + SELL NOW</p>
<a class="sell-btn" href="/post" style="display:inline-block">+ SELL NOW</a>
</div>
{% endif %}
</div>
"""

FORM = STYLE + """
<div class="top"><h1>{{title}}</h1><p>{{subtitle}}</p></div>
<div class="wrap"><div class="card">
{% if edit_note %}<div class="notice">{{edit_note}}</div>{% endif %}
<form method="post" action="{{action}}" enctype="multipart/form-data">
<label>Jina la Bidhaa:</label><input type="text" name="name" value="{{p.name if p else ''}}" placeholder="Mfano: Sofa" required>
<label>Bei (KSh):</label><input type="number" name="price" value="{{p.price if p else ''}}" placeholder="4500" required>
<label>Unapost Nini? (Bei ya Mwezi 2 itadepend na hii):</label>
<select name="category" required>
{% for cat, pr in categories.items() %}
<option value="{{cat}}" {% if p and p.category==cat %}selected{% endif %}>{{cat}} - KSh {{pr}} / mwezi kuanzia Mwezi 2</option>
{% endfor %}
</select>
<p style="font-size:12px;color:#0a7a42;font-weight:bold">🎉 Mwezi 1 ni BURE! Mwezi 2 unalipa bei ya category uliyochagua.</p>
<label>Location / Town:</label><input type="text" name="location" value="{{p.location if p else ''}}" placeholder="Mfano: Murang'a Town" required>
<label>Jina Lako:</label><input type="text" name="seller" value="{{p.seller if p else ''}}" placeholder="Mfano: Kamau" required>
<label>WhatsApp Number:</label><input type="text" name="phone" value="{{p.phone_full if p else ''}}" placeholder="0712345678" required>
<label>Picha ya Bidhaa:</label>
<div class="photo-box">
<p style="margin:0">📸 Piga Picha au Chagua kutoka Gallery</p>
<input type="file" name="photo" accept="image/*" capture="environment" style="margin-top:10px">
<p style="font-size:12px;color:#666;margin:5px 0 0">Kwenye simu, utaulizwa: Camera au Gallery.</p>
</div>
<button class="post-btn">{{btn}}</button>
</form><br><center><a href="/">← Back Home</a></center>
</div></div>
"""

PAY = STYLE + """
<div class="top"><h1>💰 Renew - Mwezi 2</h1><p>Mwezi 1 ulikuwa BURE. Sasa lipa kuendelea.</p></div>
<div class="wrap"><div class="card">
<h2>{{p.name}} - KSh {{p.price}}</h2>
<p>📍 {{p.location}} • {{p.seller}} • {{p.category}}</p>
<div class="pay-box">
<h2 style="margin:0">Lipa KSh {{renew_price}} tu!</h2>
<p>Bei inategemea ulichopost: <b>{{p.category}}</b><br>Ad yako itaendelea siku 30 zingine</p>
<h3 style="color:#0a7a42">📱 M-PESA POCHI LA BIASHARA</h3>
<h2 style="margin:5px 0">0180359700</h2>
<p style="font-size:14px">Jina: <b>Alphonce</b><br>1. Nenda M-PESA > Send Money<br>2. Weka Namba: <b>0180359700</b><br>3. Weka Amount: <b>KSh {{renew_price}}</b><br>4. Weka PIN, Tuma<br>5. Utapata Code - iandike hapa chini</p>
</div>
<form method="post" action="/pay/{{p.id}}">
<label>Weka M-PESA Code (mfano: QK123ABC):</label>
<input type="text" name="code" placeholder="Weka code uliyotumiwa na M-PESA" required>
<button class="pay-btn">✅ NIMELIPA KSh {{renew_price}} - RENEW AD YANGU</button>
</form>
<a class="wa" href="https://wa.me/{{wa}}?text=Niaje Alphonce, nimelipa KSh {{renew_price}} ku-renew ad ya {{p.name}} MTAANI. Code yangu ni:" target="_blank">💬 Tuma Code kwa WhatsApp kwa Alphonce</a>
<br><center><a href="/">← Back Home</a></center>
</div></div>
"""

def enrich(p):
    left = p['created'] + EXPIRE_DAYS*24*3600 - now_ts()
    days = max(0, left//86400)
    edit_left = max(0, (EDIT_WINDOW - (now_ts()-p['created']))//60)
    return {**p, 'time_left': time_left(p), 'days_left_num': days, 'can_edit': can_edit(p), 'can_delete': can_delete(p), 'edit_left': edit_left, 'phone_full': '0'+p['phone'], 'is_paid': p.get('paid', False), 'renew_price': get_price(p), 'category': p.get('category','Simu / Electronics / TV / Sofa')}

@app.route('/')
def home():
    clean_expired()
    q = request.args.get('q','').lower()
    items = PRODUCTS
    if q: items = [p for p in PRODUCTS if q in p['name'].lower() or q in p['location'].lower() or q in p.get('category','').lower()]
    enriched = [enrich(p) for p in reversed(items)]
    return render_template_string(HOME, products=enriched, q=request.args.get('q',''))

@app.route('/post', methods=['GET','POST'])
def post():
    if request.method == 'POST':
        phone = request.form['phone'].strip().replace(' ','').replace('+','')
        if phone.startswith('0'): phone = phone[1:]
        if phone.startswith('254'): phone = phone[3:]
        photo_data = ""
        f = request.files.get('photo')
        if f and f.filename != "":
            try:
                data = f.read()
                if len(data) > 800000: data = data[:800000]
                ext = f.filename.rsplit('.',1)[-1].lower() if '.' in f.filename else 'jpeg'
                if ext not in ['jpg','jpeg','png','webp','gif']: ext = 'jpeg'
                photo_data = f"data:image/{ext};base64," + base64.b64encode(data).decode('utf-8')
            except: photo_data = ""
        new_id = (PRODUCTS[-1]['id'] + 1) if PRODUCTS else 1
        PRODUCTS.append({'id':new_id,'name':request.form['name'],'price':request.form['price'],'location':request.form['location'],'seller':request.form['seller'],'phone':phone,'photo':photo_data,'created':now_ts(),'paid':False,'category':request.form.get('category','Simu / Electronics / TV / Sofa')})
        return redirect('/')
    return render_template_string(FORM, title="📝 Sell on MTAANI", subtitle="Weka bidhaa yako - Mwezi 1 BURE! Kuanzia Mwezi 2 bei inadepend na unachopost.", action="/post", btn="✅ POST AD - FREE FOR 1ST MONTH", p=None, edit_note="", categories=CATEGORY_PRICES)

@app.route('/edit/<int:pid>', methods=['GET','POST'])
def edit(pid):
    p = next((x for x in PRODUCTS if x['id']==pid), None)
    if not p: return redirect('/')
    if not can_edit(p):
        return "<h2 style='font-family:Arial;text-align:center;padding:40px'>⏰ Edit time imeisha!<br>Ulikuwa na dakika 15 tu za ku-edit.<br><br><a href='/'>Back Home</a></h2>"
    if request.method == 'POST':
        phone = request.form['phone'].strip().replace(' ','').replace('+','')
        if phone.startswith('0'): phone = phone[1:]
        if phone.startswith('254'): phone = phone[3:]
        p['name']=request.form['name']; p['price']=request.form['price']; p['location']=request.form['location']; p['seller']=request.form['seller']; p['phone']=phone; p['category']=request.form.get('category', p.get('category'))
        f = request.files.get('photo')
        if f and f.filename != "":
            try:
                data=f.read()
                if len(data)>800000: data=data[:800000]
                ext=f.filename.rsplit('.',1)[-1].lower() if '.' in f.filename else 'jpeg'
                if ext not in ['jpg','jpeg','png','webp','gif']: ext='jpeg'
                p['photo']=f"data:image/{ext};base64,"+base64.b64encode(data).decode('utf-8')
            except: pass
        return redirect('/')
    ep = enrich(p)
    mins = max(0,(EDIT_WINDOW-(now_ts()-p['created']))//60)
    return render_template_string(FORM, title="✏️ Edit Your Ad", subtitle=f"Una dakika {mins} zilizobaki za ku-edit!", action=f"/edit/{pid}", btn="💾 SAVE CHANGES", p=ep, edit_note=f"⏰ Edit inafunga baada ya dakika {mins}. Harakisha!", categories=CATEGORY_PRICES)

@app.route('/delete/<int:pid>')
def delete(pid):
    global PRODUCTS
    PRODUCTS = [p for p in PRODUCTS if p['id'] != pid]
    return redirect('/')

@app.route('/pay/<int:pid>', methods=['GET','POST'])
def pay(pid):
    p = next((x for x in PRODUCTS if x['id']==pid), None)
    if not p: return redirect('/')
    if request.method == 'POST':
        code = request.form.get('code','').strip()
        p['created']=now_ts()
        p['paid']=True
        p['mpesa_code']=code
        return redirect('/')
    return render_template_string(PAY, p=enrich(p), renew_price=get_price(p), mpesa=MY_MPESA_NUMBER, wa=MY_WHATSAPP)

@app.route('/renew/<int:pid>')
def renew(pid):
    return redirect(f'/pay/{pid}')

@app.route('/manifest.json')
def manifest():
    return jsonify({"name":"MTAANI by Alphonso","short_name":"MTAANI","start_url":"/","display":"standalone","background_color":"#ff7a00","theme_color":"#ff7a00","icons":[{"src":"https://cdn-icons-png.flaticon.com/512/263/263142.png","sizes":"512x512","type":"image/png"}]})

@app.route('/sw.js')
def sw():
    return "self.addEventListener('fetch', e=>{});", 200, {'Content-Type':'application/javascript'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)))
