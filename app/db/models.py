from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List

from mongoengine import (
    Document,
    StringField,
    ListField,
    ReferenceField,
    DateTimeField,
)


class Gene(Document):
    """
    Stores basic information about a gene.
    Example: BRCA1, CFTR...
    """
    name = StringField(required=True, unique=True)   
    full_name = StringField()                        # full descriptive name
    description = StringField()
    chromosome = StringField()                      

    meta = {"collection": "genes"}


class Disease(Document):
    """
    Rare disease description, linked to one or more genes.
    """
    name = StringField(required=True, unique=True)
    description = StringField()
    omim_id = StringField()                          # optional external ID
    genes = ListField(ReferenceField(Gene))

    meta = {"collection": "diseases"}


class Drug(Document):
    """
    Drug that is used or tested for a disease.
    """
    name = StringField(required=True, unique=True)
    description = StringField()
    indication = StringField()                       # main indication

    meta = {"collection": "drugs"}


class Trial(Document):
    """
    Clinical trial information (mostly from scraping).
    """
    title = StringField(required=True)
    identifier = StringField()                       # NCT number etc.
    status = StringField()                           # Recruiting, Completed...
    phase = StringField()                            # Phase I/II/III
    condition = StringField()                        # disease name (string)
    gene = ReferenceField(Gene, null=True)
    disease = ReferenceField(Disease, null=True)
    drug = ReferenceField(Drug, null=True)

    meta = {"collection": "trials"}


class User(Document):
    """
    Simple user model for login / history.
    """
    username = StringField(required=True, unique=True)
    password_hash = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {"collection": "users"}


class SearchHistory(Document):
    """
    Keeps track of user queries for history / analytics.
    """
    user = ReferenceField(User, null=True)
    query_text = StringField(required=True)
    query_type = StringField()                       # 'gene', 'disease', 'drug'
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {"collection": "search_history"}
