from app import app, db
from models import User

with app.app_context():
    db.create_all()
    
    #insert data
    db.session.add(User('michael', 'm@r.com', "i'll-nver-tell"))
    db.session.add(User('admin', 'ad@min.com', 'admin'))

    # commit the changes
    db.session.commit()