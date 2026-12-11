from werkzeug.exceptions import HTTPException

from app.responses import failure


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_error(e):  # 404, 405 and other HTTP errors
        response, code = failure(e.description, e.code)
        if getattr(e, "valid_methods", None):
            response.headers["Allow"] = ", ".join(e.valid_methods)
        return response, code

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):  # 500, without leaking details
        app.logger.exception(e)
        return failure("Internal server error", 500)
