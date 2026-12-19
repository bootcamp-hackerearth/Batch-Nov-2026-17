from app import app, db, Author, Member

with app.app_context():
    db.create_all()
    if not db.session.execute(db.select(Author)).first():
        db.session.add_all([
            Author(name="Robert Martin"),
            Author(name="Kathy Sierra"),
        ])
    if not db.session.execute(db.select(Member)).first():
        db.session.add_all([
            Member(name="Arun", email="arun@example.com"),
            Member(name="Meena", email="meena@example.com"),
        ])
    db.session.commit()
    print("S2-T26 tables created and sample authors/members inserted.")
