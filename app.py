from flask import Flask, request, render_template_string

app = Flask(__name__)

PRODUCTS = []

HTML = '''
<!DOCTYPE html>
<html>
<head>
<title>MTAANI</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
body{font-family:Arial;background:#f0f0f0;margin:0;padding:10px;text-align:center}
h1{color:#1a7f37}
a{color:#1a7f37;font-weight:bold}
.card{background:white;padding:15px;margin:10px auto;max-width:500px;border-radius:10px;text-align:left;box-shadow:0 2px 5px #ccc}
.btn{background:#1a7f37;color:white;padding:12px 20px;display:inline-block;border-radius:8px;text-decoration:none;margin:10px;font-size:18px}
input{padding:10px;width:80%;max-width:400px;margin:5px;border-radius:5px;border:1px solid #ccc}
</style>
</head>
<body>
<h1>🛒 MTAANI</h1>
<p><b>Nunua na Uza Mtaani Kwako - Murang'a na Kenya Nzima</b></p>
<a href="/post" class="btn">+ POST FREE AD</a>
<form method="GET" action="/">
<input type="text" name="q" placeholder="Search - Tafuta kitu... mfano pikipiki" value="{{ q }}">
<br><button type="submit" class="btn">🔍 SEARCH</button>
</form>
<hr>
{% if products %}
  {% for p in products %}
  <div class="card">
  <h3>{{ p['name'] }}</h3>
  <p><b>{{ p['price'] }}</b> - {{ p['county'] }}, {{ p['location'] }}</p>
  <p>📞 WhatsApp: {{ p['phone'] }}</p>
  <a href="https://wa.me/254{{ p['phone'][1:] }}" target="_blank" style="background:#25D366;color:white;padding:8px 15px;border-radius:5px;text-decoration:none;">💬 Chat WhatsApp</a>
  </div>
  {% endfor %}
{% else %}
  <div class="card" style="text-align:center;">
  <h3>Karibu MTAANI! 👋</h3>
  <p>Hakuna matangazo bado. Kuwa wa kwanza kupost!</p>
  <a href="/post" class="btn">+ POST FREE AD SASA</a>
  </div>
{% endif %}
</body>
</html>
'''

@app.route('/')
def home():
    q = request.args.get('q','').lower()
    if q:
        filtered = [p for p in PRODUCTS if q in p['name'].lower() or q in p['county'].lower() or q in p['location'].lower()]
    else:
        filtered = PRODUCTS
    return render_template_string(HTML, products=filtered, q=q)

@app.route('/post', methods=['GET','POST'])
def post_ad():
    if request.method == 'POST':
        title = request.form.get('title')
        price = request.form.get('price')
        location = request.form.get('location')
        phone = request.form.get('phone')
        PRODUCTS.append({'name': title, 'price': price, 'county': location, 'location': location, 'phone': phone})
        return '<h2>✅ Asante! Ad yako imewekwa!</h2><a href="/">Rudi Nyumbani</a>'
    return '''
    <h2>Post Your Ad - MTAANI</h2>
    <form method="POST">
    Jina la Bidhaa:<br><input type="text" name="title" required><br>
    Bei (KES):<br><input type="text" name="price" required><br>
    Location:<br><input type="text" name="location" placeholder="Murang'a" required><br>
    WhatsApp Number:<br><input type="text" name="phone" placeholder="0712345678" required><br>
    <br><button type="submit">POST AD</button>
    </form>
    <br><a href="/">Back Home</a>
    '''

if __name__ == '__main__':
    app.run()
