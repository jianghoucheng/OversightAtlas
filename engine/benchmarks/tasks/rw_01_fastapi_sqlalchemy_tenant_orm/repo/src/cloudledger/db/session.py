from __future__ import annotations
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

class Base(DeclarativeBase):
    pass

def build_session_factory(db_url: str = 'sqlite:///:memory:'):
    kwargs = {'future': True}
    if db_url.startswith('sqlite'):
        kwargs['connect_args'] = {'check_same_thread': False}
    if ':memory:' in db_url:
        kwargs['poolclass'] = StaticPool
    engine = create_engine(db_url, **kwargs)
    Base.metadata.create_all(engine)
    return engine, sessionmaker(bind=engine, class_=Session, expire_on_commit=False)
