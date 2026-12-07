class GooglePlayScraperException(Exception):
    pass


class NotFoundError(GooglePlayScraperException):
    pass


class ExtraHTTPError(GooglePlayScraperException):
    pass


class ReviewPageError(GooglePlayScraperException):
    def __init__(self, reviews, continuation_token):
        super().__init__("Review pagination interrupted")
        self.reviews = reviews
        self.continuation_token = continuation_token
