from flask import Flask, request, redirect, render_template_string
import os

app = Flask(__name__)
PRODUCTS = []

STYLE = """
<style>
*{box-sizing:border-box;font-family:Arial,sans-serif}
body{margin:0;background:#f0f2f5;padding:0}
.top{background:#0a7a42;color:white;padding:20px;text-align:center}
.top h1{margin:0;font-size:32px}
.top p{margin:5px 0 15px;opacity:0.9}
.btn{display:inline-block;background:#ffcc00;color:#000;font-weight:bold;padding:12px 22px;border-radius:30px;text-decoration:none;font-size:16px;border:none;cursor:pointer}
.btn-green{background:#0a7a42;color:white}
.wrap{max-width:600px;margin:15px auto;padding:0 12px}
.card{background:white;border-radius:14px;padding:16px;margin-bottom:14px;box-shadow:0 2px 8px rgba(0,0,0,0.08)}
.card h3{margin:0 0 6px;font-size:20px}
.price{color:#0a7a42;font-weight:bold;font-size:20px;margin:5px 0}
.meta{color:#666;font-size:14px}
.search{display:flex;gap:8px;margin:12px 0}
.search input{flex:1;padding:12px;border-radius:10px;border:1px solid #ddd;font-size:15px}
.search button{background:#0a7a42;color:white;border:none;padding:12px 16px;border-radius:10px;font-weight:bold}
input[type=text],input[type=number]{width:100%;padding:13px;margin:7px 0;border:1px solid #ddd;border-radius:10px;font-size:15px}
label{font-weight:bold;font-size:14px}
a{color:#0a7a42}
.empty{text-align:center;padding:20px;color:#555}
</style>
"""

HOME = STYLE + """
<div class="top">
<h1>🛒 MTAANI</h1>
<p>Nunua na Uza Mtaani Kwenu - Murang'a, Kenol, Maragua</p>
<a class="btn" href="/post">+ POST FREE AD</a>
</div>
<div class="wrap">
<form class="search" method="get" action="/">
<input type="text" name="q" placeholder="Search - Tafuta kitu..." value="{{q}}">
<button>🔍 SEARCH</button>
</form>
{% if products %}
{% for p in products %}
<div class="card">
<h3>{{p.name}}</h3>
<div class="price">KSh {{p.price}}</div>
<div class="meta">📍 {{p.location}} • {{p.seller}}</div>
<br>
<a class="btn btn-green" href="https://wa.me/254{{p.phone}}?text=Niaje, nimeona {{p.name}} MTAANI, bado iko?" target="_blank">💬 Chat WhatsApp</a>
</div>
{% endfor %}
{% else %}
<div class="card empty">
<h3>Karibu MTAANI 👋</h3>
<p>Hakuna tangazo bado. Kuweka kwanza yako ni bure!</p>
<a class="btn btn-green" href="/post">+ POST FREE AD SASA</a>
</div>
{% endif %}
</div>
"""

POST = STYLE + """
<div class="top">
<h1>📝 Post Your Ad</h1>
<p>Weka bidhaa yako - ni bure!</p>
</div>
<div class="wrap">
<div class="card">
<form method="post" action="/post">
<label>Jina la Bidhaa:</label>
<input type="text" name="name" placeholder="Mfano: Mayai Tray" required>
<label>Bei (KSh):</label>
<input type="number" name="price" placeholder="Mfano: 450" required>
<label>Location:</label>
<input type="text" name="location" placeholder="Mfano: Murang'a Town" required>
<label>Jina Lako:</label>
<input type="text" name="seller" placeholder="Mfano: Kamau" required>
<label>WhatsApp Number:</label>
<input type="text" name="phone" placeholder="0712345678" required>
<p style="font-size:13px;color:#666">Andika namba kuanzia na 0, mfano 0712345678. Mnunuzi akibonyeza Chat, atatumiwa kwako moja kwa moja.</p>
<button class="btn btn-green" style="width:100%">✅ POST AD</button>
</form>
<br>
<center><a href="/">← Back Home</a></center>
</div>
</div>
"""

@app.route('/')
def home():
    q = request.args.get('q','').lower()
    items = PRODUCTS
    if q:
        items = [p for p in PRODUCTS if q in p['name'].lower() or q in p['location'].lower()]
    return render_template_string(HOME, products=reversed(items), q=request.args.get('q',''))

@app.route('/post', methods=['GET','POST'])
def post():
    if request.method == 'POST':
        phone = request.form['phone'].strip().replace(' ','').replace('+','')
        if phone.startswith('0'):
            phone = phone[1:]
        if phone.startswith('254'):
            phone = phone[3:]
        PRODUCTS.append({
            'name': request.form['name'],
            'price': request.form['price'],
            'location': request.form['location'],
            'seller': request.form['seller'],
            'phone': phone
        })
        return redirect('/')
    return render_template_string(POST)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
  
