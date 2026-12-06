"""Shared pagination limits for collection endpoints."""

DEFAULT_PAGE_SIZE = 100
MAX_PAGE_SIZE = 500


def paginate(query, page, requested_size):
    page = max(page or 1, 1)
    if requested_size is None:
        requested_size = DEFAULT_PAGE_SIZE
    per_page = min(max(requested_size, 1), MAX_PAGE_SIZE)
    return query.paginate(page=page, per_page=per_page, error_out=False).items
