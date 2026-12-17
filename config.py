import os
BASE=os.path.dirname(os.path.abspath(__file__))
SECRET_KEY=os.environ.get("SECRET_KEY","change-this-secret-key")
ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME","admin")
ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD","Admin@123")
DATABASE=os.path.join(BASE,"instance","personality.db")
DATASET=os.path.join(BASE,"data","personality_dataset.csv")
MODEL_DIR=os.path.join(BASE,"models")
