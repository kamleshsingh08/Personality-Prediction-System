import os,json,joblib,pandas as pd
from flask import Flask,render_template,request,redirect,url_for,session,flash
from werkzeug.utils import secure_filename
from config import *
from database import connect,init_db
from questions import QUESTIONS,TRAITS
from train_model import train,FEATURES
app=Flask(__name__); app.secret_key=SECRET_KEY
os.makedirs(os.path.dirname(DATABASE),exist_ok=True); os.makedirs(MODEL_DIR,exist_ok=True); init_db()
def models():
    if not os.path.exists(os.path.join(MODEL_DIR,"classifier.pkl")): train()
    return joblib.load(os.path.join(MODEL_DIR,"classifier.pkl")),joblib.load(os.path.join(MODEL_DIR,"bigfive.pkl"))
@app.route("/")
def home(): return render_template("index.html",questions=QUESTIONS)
@app.route("/predict",methods=["POST"])
def predict():
    name=request.form.get("name","").strip()[:80]
    try: a=[int(request.form[f"q{i}"]) for i in range(1,51)]
    except (KeyError,ValueError): flash("Please answer all 50 questions."); return redirect(url_for("home"))
    if not name or any(v<1 or v>5 for v in a): flash("Enter your name and answer every question."); return redirect(url_for("home"))
    clf,reg=models(); X=pd.DataFrame([a],columns=FEATURES); category=clf.predict(X)[0]
    confidence=float(max(clf.predict_proba(X)[0]))*100
    scores=[round(float(max(0,min(100,x))),1) for x in reg.predict(X)[0]]
    c=connect(); cur=c.execute("INSERT INTO predictions(display_name,personality,confidence,openness,conscientiousness,extraversion,agreeableness,neuroticism) VALUES(?,?,?,?,?,?,?,?)",(name,category,confidence,*scores))
    result=c.execute("SELECT * FROM predictions WHERE id=?",(cur.lastrowid,)).fetchone(); c.commit(); c.close()
    return render_template("result.html",r=result)
@app.route("/dashboard")
def dashboard():
    c=connect(); total=c.execute("SELECT COUNT(*) n FROM predictions").fetchone()["n"]
    counts=c.execute("SELECT personality,COUNT(*) n FROM predictions GROUP BY personality").fetchall()
    avg=c.execute("SELECT AVG(openness) o,AVG(conscientiousness) c,AVG(extraversion) e,AVG(agreeableness) a,AVG(neuroticism) n FROM predictions").fetchone()
    recent=c.execute("SELECT * FROM predictions ORDER BY id DESC LIMIT 10").fetchall(); c.close()
    return render_template("dashboard.html",total=total,counts=counts,avg=avg,recent=recent)
@app.route("/history")
def history():
    q=request.args.get("q","").strip(); p=request.args.get("personality","")
    start=request.args.get("start",""); end=request.args.get("end","")
    sql="SELECT * FROM predictions WHERE display_name LIKE ?"; args=["%"+q+"%"]
    if p in ["Introvert","Ambivert","Extrovert"]: sql+=" AND personality=?"; args.append(p)
    if start: sql+=" AND date(created_at)>=date(?)"; args.append(start)
    if end: sql+=" AND date(created_at)<=date(?)"; args.append(end)
    sql+=" ORDER BY id DESC LIMIT 300"
    c=connect(); results=c.execute(sql,args).fetchall(); c.close()
    return render_template("history.html",results=results,q=q,p=p,start=start,end=end)
@app.route("/admin/login",methods=["GET","POST"])
def admin_login():
    if request.method=="POST":
        if request.form.get("username")==ADMIN_USERNAME and request.form.get("password")==ADMIN_PASSWORD:
            session["admin"]=True; return redirect(url_for("admin"))
        flash("Invalid admin login.")
    return render_template("admin_login.html")
@app.route("/admin/logout")
def admin_logout(): session.clear(); return redirect(url_for("home"))
@app.route("/admin")
def admin():
    if not session.get("admin"): return redirect(url_for("admin_login"))
    path=os.path.join(MODEL_DIR,"metrics.json"); metrics=json.load(open(path)) if os.path.exists(path) else None
    return render_template("admin.html",metrics=metrics)
@app.route("/admin/upload",methods=["POST"])
def upload():
    if not session.get("admin"): return redirect(url_for("admin_login"))
    f=request.files.get("dataset")
    if not f or not f.filename.lower().endswith(".csv"): flash("Select a CSV file."); return redirect(url_for("admin"))
    temp=os.path.join(os.path.dirname(DATASET),"upload_"+secure_filename(f.filename)); f.save(temp)
    try:
        # Train/validate temporary data before replacing active dataset.
        old=DATASET
        import train_model
        train_model.MODEL_DIR=os.path.join(MODEL_DIR,"upload_test")
        train(temp)
        os.replace(temp,DATASET)
        train_model.MODEL_DIR=MODEL_DIR
        train(DATASET)
        flash("Dataset uploaded and models retrained.")
    except Exception as e:
        if os.path.exists(temp): os.remove(temp)
        import train_model
        train_model.MODEL_DIR=MODEL_DIR
        flash("Upload failed: "+str(e))
    return redirect(url_for("admin"))
@app.route("/admin/retrain",methods=["POST"])
def retrain():
    if not session.get("admin"): return redirect(url_for("admin_login"))
    try: train(DATASET); flash("Models retrained.")
    except Exception as e: flash(str(e))
    return redirect(url_for("admin"))
@app.route("/about")
def about(): return render_template("about.html")
if __name__=="__main__": app.run(debug=True)
