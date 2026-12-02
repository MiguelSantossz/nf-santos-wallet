from models.user import User

class AuthService:
    def __init__(self,
                 user_id: str,
                 user: str):
        self._wallets_by_id: dict[str,User] = {}



    def add_wallet(self,user: User) -> None:
        ...