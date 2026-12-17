import os,json,joblib,pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier,RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,precision_recall_fscore_support,confusion_matrix,classification_report
from config import DATASET,MODEL_DIR
from questions import TRAITS
FEATURES=[f"Q{i}" for i in range(1,51)]
REQUIRED=FEATURES+["Personality"]+TRAITS
def train(path=DATASET):
    df=pd.read_csv(path)
    missing=[x for x in REQUIRED if x not in df.columns]
    if missing: raise ValueError("Missing columns: "+", ".join(missing))
    df=df[REQUIRED].dropna()
    for col in FEATURES:
        df[col]=pd.to_numeric(df[col],errors="raise")
        if not df[col].between(1,5).all(): raise ValueError(f"{col} must be 1-5")
    for col in TRAITS:
        df[col]=pd.to_numeric(df[col],errors="raise")
        if not df[col].between(0,100).all(): raise ValueError(f"{col} must be 0-100")
    X=df[FEATURES]; y=df["Personality"].astype(str); yt=df[TRAITS]
    Xtr,Xte,ytr,yte,ttr,tte=train_test_split(X,y,yt,test_size=.2,random_state=42,stratify=y)
    models={"Random Forest":RandomForestClassifier(n_estimators=180,random_state=42,class_weight="balanced"),
    "Extra Trees":ExtraTreesClassifier(n_estimators=180,random_state=42,class_weight="balanced"),
    "Logistic Regression":LogisticRegression(max_iter=2000,class_weight="balanced")}
    comparison=[]; reports={}; best=None; bestname=""; bestacc=-1
    for name,m in models.items():
        m.fit(Xtr,ytr); pred=m.predict(Xte); acc=accuracy_score(yte,pred)
        p,r,f,_=precision_recall_fscore_support(yte,pred,average="weighted",zero_division=0)
        comparison.append(dict(model=name,accuracy=round(acc*100,2),precision=round(p*100,2),recall=round(r*100,2),f1=round(f*100,2)))
        labels=sorted(y.unique())
        reports[name]={"labels":labels,"matrix":confusion_matrix(yte,pred,labels=labels).tolist(),
                       "report":classification_report(yte,pred,output_dict=True,zero_division=0)}
        if acc>bestacc: best,bestname,bestacc=m,name,acc
    reg=RandomForestRegressor(n_estimators=220,random_state=42,min_samples_leaf=2).fit(Xtr,ttr)
    os.makedirs(MODEL_DIR,exist_ok=True)
    joblib.dump(best,os.path.join(MODEL_DIR,"classifier.pkl"))
    joblib.dump(reg,os.path.join(MODEL_DIR,"bigfive.pkl"))
    metrics={"comparison":comparison,"best_model":bestname,"best_accuracy":round(bestacc*100,2),
             "confusion":reports[bestname],"all_reports":reports,"rows_used":len(df)}
    with open(os.path.join(MODEL_DIR,"metrics.json"),"w") as f: json.dump(metrics,f,indent=2)
    return metrics
if __name__=="__main__":
    m=train(); print("Best model:",m["best_model"]); print("Accuracy:",m["best_accuracy"],"%")
