import time
from urllib.parse import urlparse

import requests
from errors.api_error import ApiError
from errors.api_error_handling import log_error


#= This class is for getting data directly from the MediaWiki API.
class WikiApi:
    def __init__(self,wiki_lang='en'):
        self.api_url = f"https://{wiki_lang}.wikipedia.org/w/api.php"

    ################
    # Entry points #
    ################
    # General entry point for making arbitrary queries of a MediaWiki wiki's API.
    # An optional block can be passed to intercept errors: if the block returns
    # truthy for a given exception, the exception bubbles up to the caller
    # without retry or Sentry logging. Otherwise the default retry/log/return-None
    # behavior applies.
    def query(self,query_parameters, headers, caller_handles=None):
        return self._mediawiki(query_parameters, headers, caller_handles)

    # Entry point for arbitrary API actions not covered by a named method
    # (e.g. 'parse', 'compare'), routed through the same retry/backoff and error
    # logging as #query — so 429 rate-limits and transient transport errors are
    # retried (honoring Retry-After) instead of raised. An optional block can
    # intercept errors (see #query). Returns the API response, or None once retries
    # are exhausted.

    def action(self,query_parameters, headers, caller_handles=None):
        return self._mediawiki(query_parameters, headers, caller_handles)

    ###################
    # Private methods #
    ###################
    def _mediawiki(self,params, headers,caller_handles=None):
        tries = 3
        while True:
            try:
                response = requests.get(self.api_url,params=params,headers=headers,timeout=10)
                response.raise_for_status()
                data = response.json() 
                if "error" in data:
                    raise ApiError(data["error"].get("code"), data["error"].get("info"))
                return data
            except Exception as e:
                if caller_handles and caller_handles(e):
                    raise
                tries -= 1
                if self._too_many_requests(e):
                    time.sleep(self._retry_delay_for(e))
                if tries == 0:
                    extra = {**self._rate_limit_extra(e), 'query': params,'api_url': self.api_url,}
                    log_error(e,extra,self._rate_limit_sentry_tags(e))
                    return None

    def _too_many_requests(self,e):
        return(
            isinstance(e, requests.exceptions.HTTPError)
            and e.response is not None
            and e.response.status_code == 429
        )
    
    # find out how many seconds the program should wait before retrying a request, 
    # using the Retry-After header sent by the server
    # Returns the integer seconds requested by the server's Retry-After header,
    # or None if the header is absent / unparseable / the error's response object
    # doesn't expose headers.
    # Wikimedia uses delay-seconds; HTTP-date form (RFC 7231) is not parsed.
    def _retry_after_seconds(self,error):
        response = getattr(error, "response", None)
        headers = getattr(response, "headers", None)
        if headers is None:
            return None
        raw = headers.get("Retry-After")
        if not raw:
            return None
        try:
            return int(raw)
        except (ValueError, TypeError):
            return None

    # Per Wikimedia's rate-limit policy: honor Retry-After when present, else
    # back off ≥5 s. https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits
    DEFAULT_RETRY_AFTER_SECONDS = 5
    # Cap to prevent a misbehaving server from hanging a worker for hours.
    MAX_RETRY_AFTER_SECONDS = 60
    def _retry_delay_for(self,error):
        seconds = self._retry_after_seconds(error)
        if seconds is None:
            seconds = self.DEFAULT_RETRY_AFTER_SECONDS
        return max(0, min(seconds, self.MAX_RETRY_AFTER_SECONDS))

    def _rate_limit_extra(self,error):
        raw = self._retry_after_seconds(error)
        return { 'retry_after': raw } if raw is not None else {}
    
    def _rate_limit_sentry_tags(self,error):
        if not self._too_many_requests(error):
            return None
        return { 'http_status': 429, 'host': urlparse(self.api_url).hostname }