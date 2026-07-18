from Users.user_service import UserService
from Users.user_repository import UserRepository


class UserController:
    def __init__(self, session):
        self.user_repository = UserRepository(session)
        self.user_service = UserService(session)

    def create_user(self, actor_user, username: str, password: str, role_name: str, full_name: str = None, email: str = None):
        return self.user_service.create_user(actor_user, username, password, role_name, full_name, email)

    def delete_user(self, actor_user, username: str):
        return self.user_service.delete_user(actor_user, username)

    def change_user_role(self, actor_user, username: str, role_name: str):
        return self.user_service.change_user_role(actor_user, username, role_name)

    def list_users(self, actor_user):
        return self.user_service.list_users(actor_user)

    def get_user_by_username(self, username: str):
        return self.user_repository.get_by_username(username)
