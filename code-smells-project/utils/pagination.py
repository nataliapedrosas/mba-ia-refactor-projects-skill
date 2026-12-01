from flask import request
from utils.constants import DEFAULT_PAGE, DEFAULT_PER_PAGE, MAX_PER_PAGE


def from_request():
    page = request.args.get("page", DEFAULT_PAGE, type=int) or DEFAULT_PAGE
    per_page = request.args.get("per_page", DEFAULT_PER_PAGE, type=int) or DEFAULT_PER_PAGE
    page = max(page, 1)
    per_page = min(max(per_page, 1), MAX_PER_PAGE)
    return page, per_page


def offset(page, per_page):
    return (page - 1) * per_page
