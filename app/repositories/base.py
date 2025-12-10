from abc import ABC
from typing import Generic, Iterable, Optional, TypeVar

from mongoengine import Document

TDocument = TypeVar("TDocument", bound=Document)


class BaseRepository(ABC, Generic[TDocument]):
    """
    Generic helper around a MongoEngine Document.
    Child classes must set `model` to the corresponding Document class.
    """
    model: type[TDocument]

    def get_by_id(self, object_id: str) -> Optional[TDocument]:
        return self.model.objects(id=object_id).first()

    def get_one(self, **filters) -> Optional[TDocument]:
        return self.model.objects(**filters).first()

    def get_many(self, limit: int = 50, **filters) -> Iterable[TDocument]:
        qs = self.model.objects(**filters)
        if limit:
            qs = qs.limit(limit)
        return list(qs)

    def create(self, **data) -> TDocument:
        obj = self.model(**data)  # type: ignore[arg-type]
        obj.save()
        return obj
