from flask import Flask, request, render_template_string
app = Flask(__name__)

PRODUCTS = [
    {'name': 'Samsung Galaxy A55 5G', 'price': 'KSh 34,999', 'county': 'Nairobi', 'img': '📱', 'cat': 'Electronics'},
    {'name': 'iPhone 13 128GB', 'price': 'KSh 52,500', 'county': 'Nairobi', 'img': '📱', 'cat': 'Electronics'},
    {'name': 'Toyota Corolla 2018', 'price': 'KSh 1,850,000', 'county': 'Mombasa', 'img': '🚗', 'cat': 'Vehicles'},
    {'name': '2-Bedroom Apartment', 'price': 'KSh 45,000/mo', 'county': 'Nairobi', 'img': '🏠', 'cat': 'Housing'},
]

HTML = '''
<!DOCTYPE html><html><head><title>MTAANI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#f2f2f2;margin:0}
header{background:#ff6600;color:#fff;padding:15px;text-align:center}
header a{color:#fff;text-decoration:none;font-weight:bold}
.search{text-align:center;padding:15px}
.search input{padding:10px;width:70%;border-radius:20px;border:1px solid #ccc}
.grid{display:flex;flex-wrap:wrap;justify-content:center;gap:15px;padding:10px}
.card{background:#fff;width:300px;border-radius:10px;overflow:hidden;box-shadow:0 2px 5px #ccc}
.card .img{font-size:80px;text-align:center;padding:20px;background:#eee}
.card .info{padding:15px}
.price{color:#ff6600;font-weight:bold;font-size:20px}
.btn{display:block;background:#25D366;color:#fff;text-align:center;padding:10px;border-radius:5px;text-decoration:none;margin-top:10px}
.postbtn{display:inline-block;background:#fff;color:#ff6600;padding:8px 20px;border-radius:20px;text-decoration:none;font-weight:bold;margin-top:10px}
</style></head><body>
<header><h1>MTAANI 🇰🇪</h1><p>Buy & Sell Near You</p>
<a class="postbtn" href="/post">+ POST FREE AD</a></header>
<div class="search"><form><input name="q" placeholder="Search Mombasa, Nairobi..." value="{{q}}"><button>Search</button></form></div>
<div class="grid">{% for p in products %}
<div class="card"><div class="img">{{p.img}}</div><div class="info">
<h3>{{p.name}}</h3><div class="price">{{p.price}}</div><p>📍 {{p.county}} • {{p.cat}}</p>
<a class="btn" href="https://wa.me/254700000000?text=Hi, I want {{p.name}}">Chat on WhatsApp</a>
</div></div>{% endfor %}</div></body></html>
'''

@app.route('/')
def home():
    q = request.args.get('q', '').lower()
    prods = PRODUCTS
    if q:
        prods = [p for p in PRODUCTS if q in p['name'].lower() or q in p['county'].lower()]
    return render_template_string(HTML, products=prods, q=q)

@app.route('/post', methods=['GET', 'POST'])
def post_ad():
    if request.method == 'POST':
        title = request.form.get('title')
        price = request.form.get('price')
        location = request.form.get('location')
        phone = request.form.get('phone')
        PRODUCTS.append({'name': title, 'price': price, 'county': location, 'img': '📦', 'cat': 'MISC'})
        return '<h2>Ad Posted! ✅</h2><a href="/">Rudi Home</a>'
    return '''
    <h2>Post Your Ad - MTAANI</h2>
    <form method="POST">
    Jina la Bidhaa: <br><input name="title"><br><br>
    Bei (KSh): <br><input name="price"><br><br>
    Location: <br><input name="location"><br><br>
    WhatsApp Number: <br><input name="phone"><br><br>
    <button>Post Ad</button>
    </form>
    <br><a href="/">Back Home</a>
    '''

if __name__ == '__main__':
    app.run()
