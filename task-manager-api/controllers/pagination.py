"""Read collection paging parameters from the HTTP request."""

from flask import request

from services.pagination import DEFAULT_PAGE_SIZE


def page_args():
    return (
        request.args.get("page", 1, type=int),
        request.args.get("per_page", DEFAULT_PAGE_SIZE, type=int),
    )
