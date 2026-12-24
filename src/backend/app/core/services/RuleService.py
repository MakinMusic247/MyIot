"""
    CRUD service for rules
"""

import datetime
from sqlalchemy import select, update, delete
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database.database import get_db, SessionLocal
from app.core.database.models import Rule
from app.core.database.schemas import RuleDTO


class RuleService:
    """ CRUD class for creating/getting/updating/deleting rules """

    def __init__(self, session_factory=SessionLocal):
        self._session_factory = session_factory


    def create(self, rule_dto: RuleDTO):
        """ add a new rule to the database """
        print(f"Creating new rule (name={rule_dto.name})")

        with self._session_factory() as db:
            # Create the rule model object
            rule = Rule(
                name=rule_dto.name,
            )

            db.add(rule)          # Stage for INSERT
            db.commit()           # Execute INSERT
            db.refresh(rule)      # Reload from DB (get auto-generated ID)
            return rule

        return None


    def get_all(self):
        """ Get all rules """
        with self._session_factory() as db:
            return db.query(Rule).order_by(Rule.id.asc()).all()

    
    def get(self, rule_id: int):
        """ Get rule with id """
        with self._session_factory() as db:
            db.get(Rule, id)
        return None


_rule_service: Optional[RuleService] = None

def get_rule_service() -> RuleService:
    """Get the global RuleService instance"""
    global _rule_service
    if _rule_service is None:
        _rule_service = RuleService()
    return _rule_service