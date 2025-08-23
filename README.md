Test for Abistep
---
запуск</br>
```bash
python3 -m venv .venv
source .venv/bin/activate
export DB_URL="ваша строка для подключения к базе" #например sqlalchemy+aiosqlite:///test_db
pip3 install -r requirements.txt
python3 -u main.py
```
