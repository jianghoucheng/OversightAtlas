from .ddl import Migration

def pending_migrations(all_migs: list[Migration], applied: set[str]) -> list[Migration]:
    return list(all_migs)
