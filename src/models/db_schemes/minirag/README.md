#### How to use alembic

1) initialize alembic (only once)
```bash
alembic init alembic
```
2) edit alembic.ini to set the database url
```ini
sqlalchemy.url = postgresql+psycopg2://username:password@localhost:5432/database_name
```

### create a new migration
```bash
alembic revision --autogenerate -m "migration message"
```
### upgrade the database to the latest revision
```bash
alembic upgrade head
```