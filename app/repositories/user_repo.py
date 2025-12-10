from typing import Optional

from app.db.models import User
from .base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    def find_by_username(self, username: str) -> Optional[User]:
        return User.objects(username__iexact=username).first()
