from flask import Flask, request, redirect, render_template_string, jsonify
import os, base64, time, urllib.parse
from datetime import datetime

app = Flask(__name__)
PRODUCTS = []
EDIT_WINDOW = 15*60
EXPIRE_DAYS = 30
MY_MPESA_NUMBER = "0180359700"
MY_WHATSAPP = "254180359700"

CATEGORY_PRICES = {
    "Clothes / Shoes / Small Items": 50,
    "Phone / Electronics / TV / Sofa": 100,
    "Motorbike / Bicycle / Machine": 200,
    "Car / TukTuk": 500,
    "House / Land / Plot": 1000,
}

ALL_COUNTIES = ["Baringo","Bomet","Bungoma","Busia","Elgeyo-Marakwet","Embu","Garissa","Homa Bay","Isiolo","Kajiado","Kakamega","Kericho","Kiambu","Kilifi","Kirinyaga","Kisii","Kisumu","Kitui","Kwale","Laikipia","Lamu","Machakos","Makueni","Mandera","Marsabit","Meru","Migori","Mombasa","Murang'a","Nairobi","Nakuru","Nandi","Narok","Nyamira","Nyandarua","Nyeri","Samburu","Siaya","Taita-Taveta","Tana River","Tharaka-Nithi","Trans Nzoia","Turkana","Uasin Gishu","Vihiga","Wajir","West Pokot"]
ALL_TOWNS = ["Murang'a Town","Kenol","Maragua","Kangema","Kigumo","Kandara","Nairobi CBD","Westlands","Kasarani","Kibera","Kawangware","Ruiru","Thika","Juja","Kiambu Town","Limuru","Kikuyu","Nyeri Town","Karatina","Othaya","Mukurweini","Nakuru Town","Naivasha","Gilgil","Molo","Kericho Town","Kisumu City","Kisii Town","Eldoret","Kitale","Bungoma Town","Busia Town","Kakamega Town","Mumias","Vihiga Town","Machakos Town","Mavoko","Kitui Town","Makueni Town","Wote","Mombasa City","Kilifi Town","Malindi","Diani","Kwale Town","Lamu Town","Garissa Town","Wajir Town","Mandera Town","Marsabit Town","Isiolo Town","Meru Town","Embu Town","Chuka","Kerugoya","Kutus","Nanyuki","Ol Kalou","Narok Town","Bomet Town","Migori Town","Homa Bay Town","Siaya Town","Bondo","Nyamira Town","Maralal","Lodwar","Kapenguria","Kajiado Town","Ngong","Kiserian","Loitokitok","Voi","Hola","Kabarnet","Iten","Nyahururu"]

def now_ts(): return int(time.time())
def get_price(p): return CATEGORY_PRICES.get(p.get('category','Phone / Electronics / TV / Sofa'), 100)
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
.wa-big{display:block;background:#25D366;color:white;text-align:center;padding:18px;border-radius:12px;text-decoration:none;font-weight:bold;font-size:18px;margin-top:12px}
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
function installApp(){ if(deferredPrompt){deferredPrompt.prompt();} else {alert('Tap the 3 dots on top right > Add to Home Screen / Install app');} }
if('serviceWorker' in navigator){ navigator.serviceWorker.register('/sw.js'); }
</script>
"""

HOME = STYLE + """
<div class="top">
<h1>MTAANI 🔥 <span class="badge">by Alphonso</span></h1>
<p>Kenya's Marketplace - All 47 Counties | All Towns | Created by Alphonso | Murang'a</p>
<button id="installBtn" class="install" onclick="installApp()" style="display:none">📥 DOWNLOAD APP - Install MTAANI</button>
<button class="install" onclick="installApp()">📥 DOWNLOAD / INSTALL APP</button>
<form method="get" action="/" style="margin-top:12px">
<div class="search-row">
<input type="text" name="q" placeholder="🔍 Search... sofa, phone" value="{{q}}">
<select name="county"><option value="">All 47 Counties</option>{% for c in counties %}<option value="{{c}}" {% if county==c %}selected{% endif %}>{{c}}</option>{% endfor %}</select>
</div>
<div class="search-row">
<select name="town"><option value="">All Towns in Kenya</option>{% for t in towns %}<option value="{{t}}" {% if town==t %}selected{% endif %}>{{t}}</option>{% endfor %}</select>
<button class="search-btn">Search</button>
</div>
</form>
</div>
<div class="wrap">
<div class="welcome">
<h2>👋 Welcome to MTAANI!</h2>
<p>🎉 FREE FOR FIRST MONTH! Founded by <b>Alphonso</b> from Murang'a - Buy & Sell Anything in ALL Kenya. All 47 Counties, Every Town!</p>
<table class="price-table">
<tr><td>👕 Clothes / Shoes / Small Items</td><td>KSh 50 / month</td></tr>
<tr><td>📱 Phone / Electronics / Sofa</td><td>KSh 100 / month</td></tr>
<tr><td>🏍️ Motorbike / Bicycle</td><td>KSh 200 / month</td></tr>
<tr><td>🚗 Car / TukTuk</td><td>KSh 500 / month</td></tr>
<tr><td>🏠 House / Land / Plot</td><td>KSh 1,000 / month</td></tr>
</table>
<p style="font-size:12px;color:#666">First month is FREE for all! From Month 2 you pay based on what you post. To renew, DM Alphonce on WhatsApp.</p>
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
<div class="meta">📍 {{p.location}} • {{p.county}} • {{p.seller}}</div>
<br><span class="time-tag {% if p.days_left_num <= 2 %}soon{% endif %}">{% if p.is_paid %}💰 PAID • {% else %}🎉 FREE 1st Month • {% endif %}⏰ {{p.time_left}}</span>
<br><span style="font-size:12px;color:#666">Renew Month 2: KSh {{p.renew_price}} - DM Alphonce on WhatsApp</span>
{% if p.can_edit %}<div class="notice">✏️ You can EDIT for {{p.edit_left}} more minutes only!</div>{% endif %}
<a class="wa" href="https://wa.me/254{{p.phone}}?text=Hi, I saw {{p.name}} on MTAANI, is it still available?" target="_blank">💬 Chat on WhatsApp</a>
{% if p.can_edit %}<a class="edit" href="/edit/{{p.id}}">✏️ Edit Ad (15 Min Only)</a>{% endif %}
{% if p.can_delete %}<a class="del" href="/delete/{{p.id}}" onclick="return confirm('Delete this ad?')">🗑️ Delete Ad</a>{% endif %}
{% if p.days_left_num <= 2 %}<a class="renew" href="/pay/{{p.id}}">🔄 RENEW - DM Alphonce on WhatsApp - KSh {{p.renew_price}}</a>{% endif %}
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
<label>Product Name:</label><input type="text" name="name" value="{{p.name if p else ''}}" placeholder="Example: Sofa" required>
<label>Price (KSh):</label><input type="number" name="price" value="{{p.price if p else ''}}" placeholder="4500" required>
<label>What are you posting? (Month 2 price depends on this):</label>
<select name="category" required>
{% for cat, pr in categories.items() %}
<option value="{{cat}}" {% if p and p.category==cat %}selected{% endif %}>{{cat}} - KSh {{pr}} / month from Month 2</option>
{% endfor %}
</select>
<p style="font-size:12px;color:#0a7a42;font-weight:bold">🎉 Month 1 is FREE! Month 2 you pay the price of the category you choose. To renew, DM Alphonce on WhatsApp.</p>
<label>County:</label>
<select name="county" required>
<option value="">Select Your County - All 47 Counties</option>
{% for c in counties %}<option value="{{c}}" {% if p and p.county==c %}selected{% endif %}>{{c}}</option>{% endfor %}
</select>
<label>Location / Town:</label>
<select name="location" required>
<option value="">Select Your Town - Every Town in Kenya</option>
{% for t in towns %}<option value="{{t}}" {% if p and p.location==t %}selected{% endif %}>{{t}}</option>{% endfor %}
</select>
<p style="font-size:12px;color:#666">Can't find your town? Type it in the box below.</p>
<input type="text" name="location_other" placeholder="Or type your town here if not in list - e.g. Kambiti">
<label>Your Name:</label><input type="text" name="seller" value="{{p.seller if p else ''}}" placeholder="Example: Kamau" required>
<label>WhatsApp Number:</label><input type="text" name="phone" value="{{p.phone_full if p else ''}}" placeholder="0712345678" required>
<label>Product Photo:</label>
<div class="photo-box">
<p style="margin:0">📸 Take Photo or Choose from Gallery</p>
<input type="file" name="photo" accept="image/*" capture="environment" style="margin-top:10px">
<p style="font-size:12px;color:#666;margin:5px 0 0">On your phone, you will be asked: Camera or Gallery.</p>
</div>
<button class="post-btn">{{btn}}</button>
</form><br><center><a href="/">← Back Home</a></center>
</div></div>
"""

PAY = STYLE + """
<div class="top"><h1>💰 Renew - Month 2</h1><p>Month 1 was FREE. Now DM Alphonce to renew.</p></div>
<div class="wrap"><div class="card">
<h2>{{p.name}} - KSh {{p.price}}</h2>
<p>📍 {{p.location}} • {{p.county}} • {{p.seller}} • {{p.category}}</p>
<div class="pay-box">
<h2 style="margin:0">Renew for KSh {{renew_price}} only!</h2>
<p>Price depends on what you posted: <b>{{p.category}}</b><br>Your ad will continue for 30 more days</p>
<h3 style="color:#0a7a42">📱 HOW TO RENEW</h3>
<p style="font-size:15px;text-align:left;line-height:1.6">
<b>Step 1:</b> Tap the green WhatsApp button below<br>
<b>Step 2:</b> DM Alphonce - your message is already written<br>
<b>Step 3:</b> Alphonce will confirm and give you payment details<br>
<b>Step 4:</b> Send money to <b>0180359700 - Alphonce</b><br>
<b>Step 5:</b> Alphonce will renew your ad
</p>
</div>
<a class="wa-big" href="https://wa.me/{{wa}}?text={{wa_text}}" target="_blank">💬 DM ALPHONCE ON WHATSAPP TO RENEW</a>
<p style="text-align:center;font-size:13px;color:#666;margin-top:12px">Tap above - WhatsApp will open with your renewal message ready.<br><br>M-PESA: <b>0180359700</b> - Name: <b>Alphonce</b></p>
<br><center><a href="/">← Back Home</a></center>
</div></div>
"""

def enrich(p):
    left = p['created'] + EXPIRE_DAYS*24*3600 - now_ts()
    days = max(0, left//86400)
    edit_left = max(0, (EDIT_WINDOW - (now_ts()-p['created']))//60)
    return {**p, 'time_left': time_left(p), 'days_left_num': days, 'can_edit': can_edit(p), 'can_delete': can_delete(p), 'edit_left': edit_left, 'phone_full': '0'+p['phone'], 'is_paid': p.get('paid', False), 'renew_price': get_price(p), 'category': p.get('category','Phone / Electronics / TV / Sofa'), 'county': p.get('county',''), 'location': p.get('location','')}

@app.route('/')
def home():
    clean_expired()
    q = request.args.get('q','').lower()
    county = request.args.get('county','')
    town = request.args.get('town','')
    items = PRODUCTS
    if q: items = [p for p in items if q in p['name'].lower() or q in p['location'].lower() or q in p.get('category','').lower() or q in p.get('county','').lower()]
    if county: items = [p for p in items if p.get('county','') == county]
    if town: items = [p for p in items if p.get('location','') == town]
    enriched = [enrich(p) for p in reversed(items)]
    return render_template_string(HOME, products=enriched, q=request.args.get('q',''), counties=ALL_COUNTIES, towns=ALL_TOWNS, county=county, town=town)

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
        location = request.form.get('location_other','').strip() or request.form.get('location','')
        new_id = (PRODUCTS[-1]['id'] + 1) if PRODUCTS else 1
        PRODUCTS.append({'id':new_id,'name':request.form['name'],'price':request.form['price'],'location':location,'county':request.form.get('county',''),'seller':request.form['seller'],'phone':phone,'photo':photo_data,'created':now_ts(),'paid':False,'category':request.form.get('category','Phone / Electronics / TV / Sofa')})
        return redirect('/')
    return render_template_string(FORM, title="📝 Sell on MTAANI", subtitle="Post your product - Month 1 FREE! From Month 2 price depends on what you post.", action="/post", btn="✅ POST AD - FREE FOR 1ST MONTH", p=None, edit_note="", categories=CATEGORY_PRICES, counties=ALL_COUNTIES, towns=ALL_TOWNS)

@app.route('/edit/<int:pid>', methods=['GET','POST'])
def edit(pid):
    p = next((x for x in PRODUCTS if x['id']==pid), None)
    if not p: return redirect('/')
    if not can_edit(p):
        return "<h2 style='font-family:Arial;text-align:center;padding:40px'>⏰ Edit time is over!<br>You had only 15 minutes to edit.<br><br><a href='/'>Back Home</a></h2>"
    if request.method == 'POST':
        phone = request.form['phone'].strip().replace(' ','').replace('+','')
        if phone.startswith('0'): phone = phone[1:]
        if phone.startswith('254'): phone = phone[3:]
        p['name']=request.form['name']; p['price']=request.form['price']; p['location']=request.form.get('location_other','').strip() or request.form.get('location',''); p['county']=request.form.get('county', p.get('county')); p['seller']=request.form['seller']; p['phone']=phone; p['category']=request.form.get('category', p.get('category'))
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
    return render_template_string(FORM, title="✏️ Edit Your Ad", subtitle=f"You have {mins} minutes left to edit!", action=f"/edit/{pid}", btn="💾 SAVE CHANGES", p=ep, edit_note=f"⏰ Edit closes after {mins} minutes. Hurry!", categories=CATEGORY_PRICES, counties=ALL_COUNTIES, towns=ALL_TOWNS)

@app.route('/delete/<int:pid>')
def delete(pid):
    global PRODUCTS
    PRODUCTS = [p for p in PRODUCTS if p['id'] != pid]
    return redirect('/')

@app.route('/pay/<int:pid>')
def pay(pid):
    p = next((x for x in PRODUCTS if x['id']==pid), None)
    if not p: return redirect('/')
    ep = enrich(p)
    msg = f"Hi Alphonce, I want to RENEW my ad on MTAANI. Product: {p['name']} - KSh {p['price']} - Location: {p.get('location','')} - County: {p.get('county','')} - Category: {p.get('category','')} - Renew Price: KSh {get_price(p)}. Please confirm payment details. My name is {p.get('seller','')}."
    wa_text = urllib.parse.quote(msg)
    return render_template_string(PAY, p=ep, renew_price=get_price(p), mpesa=MY_MPESA_NUMBER, wa=MY_WHATSAPP, wa_text=wa_text)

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
