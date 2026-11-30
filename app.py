from flask import Flask, request, redirect, render_template_string, jsonify
import os, base64, time

app = Flask(__name__)
PRODUCTS = []
EDIT_WINDOW = 15*60

CATEGORIES = [
    "Phones & Tablets",
    "Electronics / TV / Audio",
    "Fashion - Clothes / Shoes / Bags",
    "Home & Furniture - Sofa / Bed / Table",
    "Beauty & Health",
    "Baby Products",
    "Motorbike / Bicycle / Car / TukTuk / Spare Parts",
    "House / Land / Plot / Rent",
    "Food / Farm / Animals",
    "Sports & Fitness",
    "Toys & Games",
    "Other - Everything Else",
]

ALL_COUNTIES = ["Baringo","Bomet","Bungoma","Busia","Elgeyo-Marakwet","Embu","Garissa","Homa Bay","Isiolo","Kajiado","Kakamega","Kericho","Kiambu","Kilifi","Kirinyaga","Kisii","Kisumu","Kitui","Kwale","Laikipia","Lamu","Machakos","Makueni","Mandera","Marsabit","Meru","Migori","Mombasa","Murang'a","Nairobi","Nakuru","Nandi","Narok","Nyamira","Nyandarua","Nyeri","Samburu","Siaya","Taita-Taveta","Tana River","Tharaka-Nithi","Trans Nzoia","Turkana","Uasin Gishu","Vihiga","Wajir","West Pokot"]
ALL_TOWNS = ["Murang'a Town","Kenol","Maragua","Kangema","Kigumo","Kandara","Nairobi CBD","Westlands","Kasarani","Kibera","Kawangware","Ruiru","Thika","Juja","Kiambu Town","Limuru","Kikuyu","Nyeri Town","Karatina","Othaya","Mukurweini","Nakuru Town","Naivasha","Gilgil","Molo","Kericho Town","Kisumu City","Kisii Town","Eldoret","Kitale","Bungoma Town","Busia Town","Kakamega Town","Mumias","Vihiga Town","Machakos Town","Mavoko","Kitui Town","Makueni Town","Wote","Mombasa City","Kilifi Town","Malindi","Diani","Kwale Town","Lamu Town","Garissa Town","Wajir Town","Mandera Town","Marsabit Town","Isiolo Town","Meru Town","Embu Town","Chuka","Kerugoya","Kutus","Nanyuki","Ol Kalou","Narok Town","Bomet Town","Migori Town","Homa Bay Town","Siaya Town","Bondo","Nyamira Town","Maralal","Lodwar","Kapenguria","Kajiado Town","Ngong","Kiserian","Loitokitok","Voi","Hola","Kabarnet","Iten","Nyahururu"]

def now_ts():
    return int(time.time())

def can_edit(p):
    return (now_ts() - p['created']) <= EDIT_WINDOW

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
.old-price{color:#999;text-decoration:line-through;font-size:14px;margin-left:8px}
.meta{color:#666;font-size:14px}
.desc{font-size:14px;color:#333;line-height:1.5;margin:8px 0;background:#fafafa;padding:10px;border-radius:10px}
.cat-tag{display:inline-block;background:#e3f2fd;color:#1565c0;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold}
.cond-tag{display:inline-block;background:#e8f5e9;color:#0a7a42;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold;margin-left:5px}
.deliv-tag{display:inline-block;background:#fff3e0;color:#e65100;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold;margin-top:6px}
.time-tag{display:inline-block;background:#e8f5e9;color:#0a7a42;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold;margin-top:6px}
.prod-img{width:100%;border-radius:12px;margin:10px 0;max-height:320px;object-fit:cover}
.wa{display:block;background:#25D366;color:white;text-align:center;padding:13px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:10px}
.call-btn{display:block;background:#111;color:white;text-align:center;padding:13px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:8px}
.del{display:block;background:#ffdddd;color:#cc0000;text-align:center;padding:10px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:8px;font-size:14px}
.edit{display:block;background:#fff3e0;color:#e65100;text-align:center;padding:10px;border-radius:12px;text-decoration:none;font-weight:bold;margin-top:8px;font-size:14px}
input,select,textarea{width:100%;padding:13px;margin:7px 0;border:1px solid #ddd;border-radius:12px;font-size:15px}
label{font-weight:bold;font-size:14px}
.post-btn{background:#ff7a00;color:white;border:none;width:100%;padding:15px;border-radius:12px;font-weight:bold;font-size:16px}
.photo-box{border:2px dashed #ff7a00;border-radius:12px;padding:15px;text-align:center;background:#fff8f0;margin:7px 0}
.notice{background:#fff3cd;border:1px solid #ffcc00;border-radius:10px;padding:10px;font-size:13px;margin:8px 0}
.free-badge{background:#e8f5e9;color:#0a7a42;padding:8px 12px;border-radius:20px;font-weight:bold;font-size:13px;display:inline-block;margin:8px 0}
.cat-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}
.cat-grid a{background:white;border:1px solid #eee;border-radius:12px;padding:12px;text-align:center;text-decoration:none;color:#333;font-size:13px;font-weight:bold}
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
<input type="text" name="q" placeholder="Search... sofa, phone, shoes" value="{{q}}">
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
<p><b>100% FREE!</b> Founded by <b>Alphonso</b> from Murang'a - Buy & Sell Anything in ALL Kenya. All 47 Counties, Every Town!</p>
<span class="free-badge">✅ FREE TO POST - YOUR AD STAYS FOREVER</span>
<p style="font-size:13px;color:#666;margin-top:10px">Post anything for FREE. Your ad NEVER expires. It stays until YOU delete it.</p>
</div>
<div class="sell-box">
<div><h3>Do you have something to sell?</h3><p>Post it here for FREE, all Kenya will see you</p></div>
<a class="sell-btn" href="/post">+ SELL<br>NOW</a>
</div>
<h3 style="margin:15px 0 5px">Shop by Category - Like Jumia</h3>
<div class="cat-grid">
<a href="/?q=Phone">📱 Phones & Tablets</a>
<a href="/?q=Fashion">👗 Fashion</a>
<a href="/?q=Furniture">🛋️ Home & Furniture</a>
<a href="/?q=Electronics">📺 Electronics</a>
<a href="/?q=Motorbike">🏍️ Motorbike / Car</a>
<a href="/?q=House">🏠 House / Land</a>
<a href="/?q=Beauty">💄 Beauty & Health</a>
<a href="/?q=Food">🍲 Food / Farm</a>
</div>
<h2>🔥 Products ({{products|length}}) - All Kenya</h2>
{% if products %}
{% for p in products %}
<div class="card">
<h3>{{p.name}}</h3>
<span class="cat-tag">{{p.category}}</span> <span class="cond-tag">{{p.condition}}</span>
{% if p.photo %}<img class="prod-img" src="{{p.photo}}">{% endif %}
<div class="price">KSh {{p.price}}{% if p.old_price %} <span class="old-price">KSh {{p.old_price}}</span>{% endif %}</div>
{% if p.description %}<div class="desc">{{p.description}}</div>{% endif %}
<div class="meta">📍 {{p.location}} • {{p.county}} • {{p.seller}} • Stock: {{p.stock}}</div>
<br><span class="deliv-tag">Delivery: {{p.delivery}}</span>
<br><span class="time-tag">✅ FREE • Never Expires - Stays Until You Delete</span>
{% if p.can_edit %}<div class="notice">You can EDIT for {{p.edit_left}} more minutes only!</div>{% endif %}
<a class="wa" href="https://wa.me/254{{p.phone}}?text=Hi {{p.seller}}, I saw {{p.name}} (KSh {{p.price}}) on MTAANI, is it still available?" target="_blank">💬 Chat Seller on WhatsApp</a>
<a class="call-btn" href="tel:+254{{p.phone}}">📞 Call Seller</a>
{% if p.can_edit %}<a class="edit" href="/edit/{{p.id}}">Edit Ad (15 Min Only)</a>{% endif %}
<a class="del" href="/delete/{{p.id}}" onclick="return confirm('Delete this ad?')">🗑️ Delete Ad - Anytime</a>
</div>
{% endfor %}
{% else %}
<div class="card" style="text-align:center">
<h2>Marketplace is still empty!</h2>
<p>You are the first in this town! Click + SELL NOW - It is FREE!</p>
<a class="sell-btn" href="/post" style="display:inline-block">+ SELL NOW - FREE</a>
</div>
{% endif %}
</div>
"""

FORM = STYLE + """
<div class="top"><h1>{{title}}</h1><p>{{subtitle}}</p></div>
<div class="wrap"><div class="card">
{% if edit_note %}<div class="notice">{{edit_note}}</div>{% endif %}
<form method="post" action="{{action}}" enctype="multipart/form-data">
<label>Product Name:</label><input type="text" name="name" value="{{p.name if p else ''}}" placeholder="Example: iPhone 13, Sofa" required>
<label>Price (KSh) - Your Price:</label><input type="number" name="price" value="{{p.price if p else ''}}" placeholder="4500" required>
<label>Old Price (Optional - For Discount like Jumia):</label><input type="number" name="old_price" value="{{p.old_price if p else ''}}" placeholder="Example: 6000">
<label>Description - Tell buyers everything:</label><textarea name="description" rows="4" placeholder="Example: Very clean, used for 6 months, comes with charger...">{{p.description if p else ''}}</textarea>
<label>Condition:</label>
<select name="condition" required>
<option value="Brand New" {% if p and p.condition=='Brand New' %}selected{% endif %}>Brand New</option>
<option value="Used - Like New" {% if p and p.condition=='Used - Like New' %}selected{% endif %}>Used - Like New</option>
<option value="Used - Good" {% if p and p.condition=='Used - Good' %}selected{% endif %}>Used - Good Condition</option>
<option value="Used - Fair" {% if p and p.condition=='Used - Fair' %}selected{% endif %}>Used - Fair Condition</option>
</select>
<label>Stock / Quantity Available:</label><input type="number" name="stock" value="{{p.stock if p else 1}}" placeholder="1" required>
<label>Delivery:</label>
<select name="delivery" required>
<option value="Pick Up Only" {% if p and p.delivery=='Pick Up Only' %}selected{% endif %}>Pick Up Only</option>
<option value="Delivery in Town" {% if p and p.delivery=='Delivery in Town' %}selected{% endif %}>Delivery in Town</option>
<option value="Delivery All Kenya" {% if p and p.delivery=='Delivery All Kenya' %}selected{% endif %}>Delivery All Kenya</option>
<option value="Meet Up" {% if p and p.delivery=='Meet Up' %}selected{% endif %}>Meet Up</option>
</select>
<label>Category - Like Jumia:</label>
<select name="category" required>
{% for cat in categories %}
<option value="{{cat}}" {% if p and p.category==cat %}selected{% endif %}>{{cat}}</option>
{% endfor %}
</select>
<p style="font-size:12px;color:#0a7a42;font-weight:bold">100% FREE! Your ad never expires. Delete anytime you want.</p>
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
<p style="font-size:12px;color:#666">Cannot find your town? Type it below.</p>
<input type="text" name="location_other" placeholder="Or type your town here - e.g. Kambiti">
<label>Your Name (Seller):</label><input type="text" name="seller" value="{{p.seller if p else ''}}" placeholder="Example: Kamau" required>
<label>Your WhatsApp Number (Buyers will chat you):</label><input type="text" name="phone" value="{{p.phone_full if p else ''}}" placeholder="0712345678" required>
<label>Product Photo:</label>
<div class="photo-box">
<p style="margin:0">Take Photo or Choose from Gallery</p>
<input type="file" name="photo" accept="image/*" capture="environment" style="margin-top:10px">
<p style="font-size:12px;color:#666;margin:5px 0 0">On your phone, you will be asked: Camera or Gallery.</p>
</div>
<button class="post-btn">{{btn}}</button>
</form><br><center><a href="/">Back Home</a></center>
</div></div>
"""

def enrich(p):
    diff = EDIT_WINDOW - (now_ts() - p['created'])
    edit_left = diff // 60
    if edit_left < 0:
        edit_left = 0
    return {**p, 'can_edit': can_edit(p), 'edit_left': edit_left, 'phone_full': '0'+p['phone'], 'category': p.get('category','Phones & Tablets'), 'county': p.get('county',''), 'location': p.get('location',''), 'description': p.get('description',''), 'condition': p.get('condition','Brand New'), 'delivery': p.get('delivery','Pick Up Only'), 'stock': p.get('stock','1'), 'old_price': p.get('old_price',''), 'price': p.get('price','')}

@app.route('/')
def home():
    q = request.args.get('q','').lower()
    county = request.args.get('county','')
    town = request.args.get('town','')
    items = PRODUCTS
    if q:
        items = [p for p in items if q in p['name'].lower() or q in p['location'].lower() or q in p.get('category','').lower() or q in p.get('county','').lower() or q in p.get('description','').lower()]
    if county:
        items = [p for p in items if p.get('county','') == county]
    if town:
        items = [p for p in items if p.get('location','') == town]
    enriched = [enrich(p) for p in reversed(items)]
    return render_template_string(HOME, products=enriched, q=request.args.get('q',''), counties=ALL_COUNTIES, towns=ALL_TOWNS, county=county, town=town)

@app.route('/post', methods=['GET','POST'])
def post():
    if request.method == 'POST':
        phone = request.form['phone'].strip().replace(' ','').replace('+','')
        if phone.startswith('0'):
            phone = phone[1:]
        if phone.startswith('254'):
            phone = phone[3:]
        photo_data = ""
        f = request.files.get('photo')
        if f and f.filename != "":
            try:
                data = f.read()
                if len(data) > 800000:
                    data = data[:800000]
                ext = f.filename.rsplit('.',1)[-1].lower() if '.' in f.filename else 'jpeg'
                if ext not in ['jpg','jpeg','png','webp','gif']:
                    ext = 'jpeg'
                photo_data = f"data:image/{ext};base64," + base64.b64encode(data).decode('utf-8')
            except:
                photo_data = ""
        location = request.form.get('location_other','').strip() or request.form.get('location','')
        new_id = (PRODUCTS[-1]['id'] + 1) if PRODUCTS else 1
        PRODUCTS.append({'id':new_id,'name':request.form['name'],'price':request.form['price'],'old_price':request.form.get('old_price',''),'description':request.form.get('description',''),'condition':request.form.get('condition','Brand New'),'stock':request.form.get('stock','1'),'delivery':request.form.get('delivery','Pick Up Only'),'location':location,'county':request.form.get('county',''),'seller':request.form['seller'],'phone':phone,'photo':photo_data,'created':now_ts(),'category':request.form.get('category','Phones & Tablets')})
        return redirect('/')
    return render_template_string(FORM, title="Sell on MTAANI - FREE", subtitle="Post your product - 100% FREE! Like Jumia, but for all Kenya.", action="/post", btn="POST AD - FREE", p=None, edit_note="", categories=CATEGORIES, counties=ALL_COUNTIES, towns=ALL_TOWNS)

@app.route('/edit/<int:pid>', methods=['GET','POST'])
def edit(pid):
    p = next((x for x in PRODUCTS if x['id']==pid), None)
    if not p:
        return redirect('/')
    if not can_edit(p):
        return "<h2 style='font-family:Arial;text-align:center;padding:40px'>Edit time is over!<br>You had only 15 minutes to edit.<br><br><a href='/'>Back Home</a></h2>"
    if request.method == 'POST':
        phone = request.form['phone'].strip().replace(' ','').replace('+','')
        if phone.startswith('0'):
            phone = phone[1:]
        if phone.startswith('254'):
            phone = phone[3:]
        p['name']=request.form['name']
        p['price']=request.form['price']
        p['old_price']=request.form.get('old_price','')
        p['description']=request.form.get('description','')
        p['condition']=request.form.get('condition','Brand New')
        p['stock']=request.form.get('stock','1')
        p['delivery']=request.form.get('delivery','Pick Up Only')
        p['location']=request.form.get('location_other','').strip() or request.form.get('location','')
        p['county']=request.form.get('county', p.get('county'))
        p['seller']=request.form['seller']
        p['phone']=phone
        p['category']=request.form.get('category', p.get('category'))
        f = request.files.get('photo')
        if f and f.filename != "":
            try:
                data=f.read()
                if len(data)>800000:
                    data=data[:800000]
                ext=f.filename.rsplit('.',1)[-1].lower() if '.' in f.filename else 'jpeg'
                if ext not in ['jpg','jpeg','png','webp','gif']:
                    ext='jpeg'
                p['photo']=f"data:image/{ext};base64,"+base64.b64encode(data).decode('utf-8')
            except:
                pass
        return redirect('/')
    ep = enrich(p)
    diff2 = EDIT_WINDOW - (now_ts() - p['created'])
    mins = diff2 // 60
    if mins < 0:
        mins = 0
    return render_template_string(FORM, title="Edit Your Ad", subtitle="You have "+str(mins)+" minutes left to edit!", action="/edit/"+str(pid), btn="SAVE CHANGES", p=ep, edit_note="Edit closes after "+str(mins)+" minutes. Hurry!", categories=CATEGORIES, counties=ALL_COUNTIES, towns=ALL_TOWNS)

@app.route('/delete/<int:pid>')
def delete(pid):
    global PRODUCTS
    PRODUCTS = [p for p in PRODUCTS if p['id'] != pid]
    return redirect('/')

@app.route('/manifest.json')
def manifest():
    return jsonify({"name":"MTAANI by Alphonso","short_name":"MTAANI","start_url":"/","display":"standalone","background_color":"#ff7a00","theme_color":"#ff7a00","icons":[{"src":"https://cdn-icons-png.flaticon.com/512/263/263142.png","sizes":"512x512","type":"image/png"}]})

@app.route('/sw.js')
def sw():
    return "self.addEventListener('fetch', e=>{});", 200, {'Content-Type':'application/javascript'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)))
