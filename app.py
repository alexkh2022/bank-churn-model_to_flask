from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask import Blueprint
from flask_session import Session
import os
from werkzeug.security import check_password_hash, generate_password_hash


# local imports
from models.db import init_db

# check difference first_admin (in sql) with firstadmin!

# application Factory (Фабрика додатків)


def create_app():
    app = Flask(__name__)
    # app.config['SECRET_KEY'] = 'dev_key' # для розробки, для продакшн необхідно складний рандом, забезпечує безпеку сесій та інших функцій, які залежать від секретного ключа. краще через `os.environ.get`
    # додав відразу щоб не шукати де впаде.
    # помилка при роботі з сесіями, оскільки Flask-Session використовує секретний ключ для підписування даних сесії. Якщо секретний ключ не встановлений, то при спробі використовувати сесії виникне помилка. Тому важливо встановити `SECRET_KEY` перед використанням сесій.
    app.config['SECRET_KEY'] = os.environ.get(
        'SECRET_KEY', 'change_me_in_prod')

    # Configure session to use filesystem (instead of signed cookies)
    app.config["SESSION_PERMANENT"] = False
    app.config["SESSION_TYPE"] = "filesystem"
    # доповнення до app.config["SESSION_TYPE"] = "filesystem" -> вказана директорія .flask_session
    app.config["SESSION_FILE_DIR"] = '.flask_session'
    Session(app)
    # app.config["SESSION_TYPE"] = "filesystem" # filesystem is deprecated from Flask-Session 0.7.0.
    # app.config["SESSION_TYPE"] = "cachelib" # new version
    # new version app.config["SESSION_CACHELIB"] = FileSystemCache(cache_dir=".flask_session", threshold=500)

    # ===========================================================================================================
    # `auth_bp` з `blueprints/auth.py`, `score_bp` з `blueprints/score.py`, `admin_bp` з `blueprints/admin.py`
    # імпорти в середині щоб уникнути циклічних імпортів, оскільки ці Blueprint можуть імпортувати `create_app` або інші компоненти, які залежать від додатка. (це зараз не зрозуміло але знадобиться)
    from blueprints.main import main_bp
    # головний екрани повинен працювати без url_prefix='/' бо веде на domein.com/index, а не domein.com/ (якщо url_prefix='/' то буде domein.com//index)
    app.register_blueprint(main_bp)

    from blueprints.admin import admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')

    from blueprints.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from blueprints.score import score_bp
    app.register_blueprint(score_bp, url_prefix='/score')

    # init_db - тут, після всього вище, тільки всередині app_context
    # підключення модулая створення бази даних до додатка, щоб при запуску додатка база даних була ініціалізована.
    with app.app_context():
        init_db()

    return app


# винесенно в run.py і тепер
# flask run -> Debug mode: off
# запускати додаток через `python run.py` тоді Debug mode: on
# if __name__ == '__main__':
#     create_app().run(debug=True)
