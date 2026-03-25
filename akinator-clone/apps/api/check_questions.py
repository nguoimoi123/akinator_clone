from app.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    result = conn.execute(text("SELECT value_json, COUNT(*) FROM character_facts WHERE attribute_key = 'gender' GROUP BY value_json"))
    print('Gender character facts:')
    for row in result:
        print(f'{row[0]}: {row[1]}')