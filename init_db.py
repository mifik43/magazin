"""Initialize schema and explicitly bootstrap a first admin, without touching existing credentials."""
from internet_shop import create_app, db
from internet_shop.models.models import User
from internet_shop.bootstrap import create_initial_admin


def main():
    app = create_app()
    with app.app_context():
        db.create_all()
        try:
            created = create_initial_admin(db, User)
        except ValueError as exc:
            raise SystemExit(str(exc)) from None
    print('Initial administrator created.' if created else 'An administrator already exists; no credentials were changed.')


if __name__ == '__main__':
    main()
