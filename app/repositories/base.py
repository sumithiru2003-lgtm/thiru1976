"""Base repository with common CRUD operations."""

import builtins
from typing import Generic, TypeVar

from sqlalchemy.orm import Session

from app.domain.models import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """Base repository with common CRUD operations."""

    def __init__(self, model: type[T], session: Session):
        """Initialize repository with model and session.

        Args:
            model: SQLAlchemy model class
            session: Database session
        """
        self.model = model
        self.session = session

    def create(self, **kwargs) -> T:
        """Create a new record.

        Args:
            **kwargs: Field values for the new record

        Returns:
            Created model instance
        """
        instance = self.model(**kwargs)
        self.session.add(instance)
        self.session.commit()
        self.session.refresh(instance)
        return instance

    def get(self, **filters) -> T | None:
        """Get a single record by filters.

        Args:
            **filters: Field filters as keyword arguments

        Returns:
            Model instance or None if not found
        """
        query = self.session.query(self.model)
        for key, value in filters.items():
            query = query.filter(getattr(self.model, key) == value)
        return query.first()

    def update(self, instance: T, **kwargs) -> T:
        """Update an existing record.

        Args:
            instance: Model instance to update
            **kwargs: Field values to update

        Returns:
            Updated model instance
        """
        for key, value in kwargs.items():
            setattr(instance, key, value)
        self.session.commit()
        self.session.refresh(instance)
        return instance

    def list(
        self,
        filters: dict | None = None,
        order_by: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[T]:
        """List records with optional filters, ordering, and pagination.

        Args:
            filters: Dictionary of field filters
            order_by: Field name to order by (prefix with '-' for descending)
            limit: Maximum number of records to return
            offset: Number of records to skip

        Returns:
            List of model instances
        """
        query = self.session.query(self.model)

        if filters:
            for key, value in filters.items():
                query = query.filter(getattr(self.model, key) == value)

        if order_by:
            if order_by.startswith("-"):
                query = query.order_by(getattr(self.model, order_by[1:]).desc())
            else:
                query = query.order_by(getattr(self.model, order_by).asc())

        if offset:
            query = query.offset(offset)

        if limit:
            query = query.limit(limit)

        return query.all()

    def batch_insert(self, records: builtins.list[dict]) -> int:
        """Batch insert multiple records.

        Args:
            records: List of dictionaries with field values

        Returns:
            Number of records inserted
        """
        instances = [self.model(**record) for record in records]
        self.session.bulk_save_objects(instances)
        self.session.commit()
        return len(instances)

    def count(self, filters: dict | None = None) -> int:
        """Count records matching filters.

        Args:
            filters: Dictionary of field filters

        Returns:
            Count of matching records
        """
        query = self.session.query(self.model)

        if filters:
            for key, value in filters.items():
                query = query.filter(getattr(self.model, key) == value)

        return query.count()
