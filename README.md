# holbertonschool-hbnb

Full-stack HBnB Evolution project built in four parts:

- **part1**: Architecture and UML/Mermaid diagrams.
- **part2**: Flask-RESTx API with an in-memory repository and facade layer.
- **part3**: SQLAlchemy ORM models, JWT auth, RBAC, CORS, SQL scripts (`schema.sql`, `seed.sql`), and ER diagram.
- **part4**: Static HTML/CSS/JS web client consuming the Part 3 API.

## Run Part 3 (Backend API)

```bash
cd part3
pip install -r requirements.txt
export JWT_SECRET_KEY="change-this-to-a-long-local-secret-at-least-32-bytes"
PYTHONPATH=. python3 run.py
```

API runs on `http://127.0.0.1:5000/api/v1/` (Swagger docs at `/api/v1/docs`).

## Run Part 4 (Web Client)

```bash
cd part4
python3 -m http.server 5500 --bind 127.0.0.1
```

Open `http://127.0.0.1:5500/index.html`.
