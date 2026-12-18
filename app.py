import os, sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
app=Flask(__name__)
app.secret_key=os.environ.get("SECRET_KEY","change-this-before-deploy")
DB=os.environ.get("DB_PATH","orders.db")
ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD","")
def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
with conn() as c:
 c.execute('''CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT, contact TEXT, site_type TEXT, site_name TEXT, colors TEXT, style TEXT, features TEXT, status TEXT DEFAULT 'جدید', created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
def need_admin(f):
 @wraps(f)
 def w(*a,**k):
  if not session.get("admin"): return redirect(url_for("admin"))
  return f(*a,**k)
 return w
@app.get("/")
def home(): return render_template("index.html")
@app.post("/order")
def order():
 keys=["customer","contact","site_type","site_name","colors","style","features"]
 vals=[request.form.get(k,"").strip() for k in keys]
 if not all(vals):
  flash("لطفاً همه قسمت‌ها را کامل کن."); return redirect("/")
 with conn() as c: c.execute("INSERT INTO orders(customer,contact,site_type,site_name,colors,style,features) VALUES(?,?,?,?,?,?,?)",vals)
 return render_template("success.html")
@app.get("/admin")
def admin():
 if session.get("admin"): return redirect("/admin/orders")
 return render_template("login.html")
@app.post("/admin/login")
def login():
 if not ADMIN_PASSWORD:
  flash("رمز مدیر هنوز در تنظیمات سرور تعیین نشده است."); return redirect("/admin")
 if request.form.get("password","")==ADMIN_PASSWORD:
  session["admin"]=True; return redirect("/admin/orders")
 flash("رمز اشتباه است."); return redirect("/admin")
@app.post("/admin/logout")
@need_admin
def logout(): session.clear(); return redirect("/admin")
@app.get("/admin/orders")
@need_admin
def orders():
 with conn() as c: rows=c.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
 return render_template("admin.html",orders=rows)
@app.post("/admin/status/<int:oid>")
@need_admin
def status(oid):
 s=request.form.get("status")
 if s not in {"جدید","در حال انجام","تکمیل شد","لغو شد"}: abort(400)
 with conn() as c: c.execute("UPDATE orders SET status=? WHERE id=?",(s,oid))
 return redirect("/admin/orders")
@app.get("/health")
def health(): return {"ok":True}
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",10000)))
