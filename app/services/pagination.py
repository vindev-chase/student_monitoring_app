from typing import Tuple

def paginate(page: int | None, size: int | None) -> Tuple[int, int]:
    if not page or page < 1:
        page = 1
    if not size or size < 1 or size > 100:
        size = 10
    offset = (page - 1) * size
    limit = size
    return offset, limit
