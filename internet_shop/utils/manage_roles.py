"""Explicit local account management; passwords are never command-line arguments or printed."""
import argparse
import getpass
import sys
from internet_shop import create_app, db
from internet_shop.models.models import User, USER_ROLES
from internet_shop.passwords import hash_password
from runtime_security import strong_password


def prompt_password(username):
    if not sys.stdin.isatty():
        raise SystemExit('Password changes require an interactive terminal.')
    password = getpass.getpass('New password: ')
    if password != getpass.getpass('Repeat password: '):
        raise SystemExit('Passwords do not match.')
    try:
        return strong_password(password, username)
    except ValueError as exc:
        raise SystemExit(str(exc)) from None


def main():
    parser = argparse.ArgumentParser(description='Local staff account management')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list')
    change = sub.add_parser('role'); change.add_argument('user_id', type=int); change.add_argument('role', choices=sorted(USER_ROLES.values()))
    create = sub.add_parser('create'); create.add_argument('username'); create.add_argument('email'); create.add_argument('--role', choices=sorted(USER_ROLES.values()), default='user')
    reset = sub.add_parser('reset-password'); reset.add_argument('user_id', type=int)
    args = parser.parse_args()
    app = create_app()
    with app.app_context():
        if args.command == 'list':
            for user in User.query.order_by(User.id):
                print(f'{user.id}: {user.username} ({user.role})')
        elif args.command == 'role':
            user = db.session.get(User, args.user_id)
            if not user:
                raise SystemExit('Account not found.')
            if user.role == 'admin' and args.role != 'admin' and User.query.filter_by(role='admin').count() <= 1:
                raise SystemExit('Cannot remove the last administrator.')
            user.role = args.role
            db.session.commit()
            print('Role updated.')
        elif args.command == 'reset-password':
            user = db.session.get(User, args.user_id)
            if not user:
                raise SystemExit('Account not found.')
            user.password_hash = hash_password(prompt_password(user.username))
            db.session.commit()
            print('Password reset; role unchanged.')
        else:
            if User.query.filter_by(username=args.username).first() or User.query.filter_by(email=args.email).first():
                raise SystemExit('Username or email is already in use.')
            password = prompt_password(args.username)
            db.session.add(User(username=args.username, email=args.email, role=args.role, password_hash=hash_password(password)))
            db.session.commit()
            print('Account created.')


if __name__ == '__main__':
    main()
