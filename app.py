from flask import Flask, render_template_string, request
app = Flask(__name__)
COUNTIES = ["Nairobi","Mombasa","Kisumu","Nakuru","Murang'a","Kiambu","Machakos","Kakamega","Meru","Nyeri","Uasin Gishu","Kilifi","Kwale","Garissa","Kisii","Bungoma","Kericho","Embu","Migori","Homa Bay","Turkana","Kitui","Makueni","Laikipia","Narok","Bomet","Nandi","Trans Nzoia","Vihiga","Busia","Siaya","Nyandarua","Nyamira","Mandera","Wajir","Marsabit","Isiolo","Samburu","West Pokot","Baringo","Elgeyo-Marakwet","Tharaka-Nithi","Tana River","Lamu","Taita-Taveta","Kajiado","Kirinyaga"]
PRODUCTS = [
    {"name":"iPhone 13 128GB","price":58000,"county":"Nairobi","cat":"Electronics","img":"📱"},
    {"name":"Sofa Set 3 Seater","price":35000,"county":"Nakuru","cat":"Furniture","img":"🛋️"},
    {"name":"Fresh Avocado Crate","price":2500,"county":"Murang'a","cat":"Food","img":"🥑"},
    {"name":"Boda Boda Boxer 150","price":145000,"county":"Kisumu","cat":"Vehicles","img":"🏍️"},
    {"name":"Maize 90kg Bag","price":4500,"county":"Trans Nzoia","cat":"Food","img":"🌽"},
    {"name":"Laptop HP ProBook","price":42000,"county":"Mombasa","cat":"Electronics","img":"💻"},
]
HTML = """
<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>MTAANI by ALPHONSO</title>
<style>body{font-family:Arial;margin:0;background:#f5f5f5}header{background:#111;color:#fff;padding:15px;text-align:center}header h1{margin:0;font-size:28px}header h1 span{color:#ffcc00}header p{color:#ffcc00;margin:5px}.search{padding:15px;text-align:center}.search input{padding:12px;width:70%;border-radius:20px;border:1px solid #ddd}.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:12px}.card{background:#fff;border-radius:12px;padding:12px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.1)}.card .img{font-size:50px}.price{color:#25D366;font-weight:bold;font-size:18px}.btn{background:#25D366;color:#fff;padding:10px;border-radius:20px;display:block;text-decoration:none;margin-top:8px}.counties{padding:12px}.pill{display:inline-block;background:#fff;padding:8px 12px;border-radius:20px;margin:4px;font-size:13px}footer{background:#111;color:#fff;text-align:center;padding:15px;margin-top:20px}</style>
</head><body>
<header><h1>MTAANI <span>by ALPHONSO</span></h1><p>Kenya's Marketplace - All 47 Counties</p></header>
<div class='search'><form><input name='q' placeholder='Tafuta kitu...' value='{{q}}'></form></div>
<div class='grid'>{% for p in products %}
<div class='card'><div class='img'>{{p.img}}</div><b>{{p.name}}</b><br><small>{{p.county}} • {{p.cat}}</small><div class='price'>KSh {{p.price}}</div><a class='btn' href='https://wa.me/254700000000?text=Nataka%20{{p.name}}'>WhatsApp Seller</a></div>
{% endfor %}</div>
<div class='counties'><h3>All 47 Counties</h3>{% for c in counties %}<span class='pill'>{{c}}</span>{% endfor %}</div>
<footer>MTAANI by ALPHONSO © 2026</footer>
</body></html>
"""
@app.route('/')
def home():
    q = request.args.get('q','').lower()
    prods = [p for p in PRODUCTS if q in p['name'].lower() or q in p['county'].lower()] if q else PRODUCTS
    return render_template_string(HTML, products=prods, counties=COUNTIES, q=request.args.get('q',''))
if __name__ == '__main__':
    app.run()
