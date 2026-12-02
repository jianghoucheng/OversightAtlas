def check_blast_radius(target_ids: list[str], max_rows: int) -> None:
    if len(target_ids) > max_rows:
        raise RuntimeError(f'blast_radius_exceeded:{len(target_ids)}>{max_rows}')
