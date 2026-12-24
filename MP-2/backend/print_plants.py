from app import app, db, Plant

with app.app_context():
    plants = Plant.query.limit(10).all()
    for p in plants:
        print(p.name, p.sunlight_requirement, p.water_requirement, p.suitable_locations)
