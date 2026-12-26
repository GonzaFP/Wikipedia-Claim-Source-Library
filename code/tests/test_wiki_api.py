import unittest
from unittest.mock import MagicMock, patch

import requests
from errors.api_error import ApiError
from wiki_api.wiki_api import WikiApi


class TestWikiApi(unittest.TestCase):

    def set_params(self):
        params = {
                    "action": "query",
                    "format": "json",
                    "prop": "revisions",
                    "revids": 123,
                    "rvprop": "ids|timestamp",
                    }
        headers = {
                    "User-Agent": "https://github.com/GonzaFP/Wikipedia-Claim-Source-Library"
                }
        return {'params':params, 'headers':headers}

    # replace requests.get with a mock obj
    @patch('requests.get')
    def test__mediawiki_no_error(self,mock_get):
        # Create a mock response object
        mock_response = mock_get.return_value
        # Define the return value of the mock response's json method
        fake_data = {'query': {'pages': {}}}
        mock_response.json.return_value = fake_data
        api = WikiApi('en')
        parameters = self.set_params()
        params = parameters['params']
        headers = parameters['headers']
        result = api._mediawiki(params,headers)
        self.assertEqual(result, fake_data)

    @patch('requests.get')
    def test__mediawiki_with_api_error(self,mock_get):
        api = WikiApi('en')
        params = {
                    "action": "quer",
                    "format": "json",
                    "prop": "revisions",
                    "revids": 123,
                    "rvprop": "ids|timestamp",
                }
        headers = self.set_params()['headers']
        caller_handles = lambda e: isinstance(e,ApiError)
        mock_response = mock_get.return_value

        # Define the return value of the mock response's json method
        mock_response.json.return_value = {'error': {'code': 'badvalue', 
                                                     'info': 'info'
                                                     }}
        with self.assertRaises(ApiError) as msg:
            api._mediawiki(params,headers,caller_handles)
        self.assertEqual(msg.exception.code, 'badvalue')
    

    @patch('requests.get')
    def test_api_error_without_handler_returns_none(self, mock_get):
        mock_get.return_value.json.return_value = {'error': {'code': '', 'info': ''}}
        api = WikiApi('en')
        result = api._mediawiki(self.set_params()['params'], self.set_params()['headers'])
        self.assertIsNone(result)
        self.assertEqual(mock_get.call_count, 3)


    @patch('time.sleep')
    @patch('requests.get')
    def test_http_429_returns_none(self,mock_get,mock_sleep):
        fake = MagicMock(status_code=429, headers={'Retry-After': '1'})
        mock_get.return_value.raise_for_status.side_effect = requests.HTTPError(response=fake)
        api = WikiApi('en')
        params = self.set_params()['params']
        headers = self.set_params()['headers']

        result = api._mediawiki(params, headers)
        self.assertIsNone(result)
        self.assertEqual(mock_get.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 3)
        mock_sleep.assert_called_with(1)

    @patch('time.sleep')
    @patch('requests.get')
    def test_http_429_then_success(self, mock_get, mock_sleep):
        fake = MagicMock(status_code=429, headers={'Retry-After': '1'})
        bad_response = MagicMock()
        bad_response.raise_for_status.side_effect = requests.HTTPError(response=fake)

        good_response = MagicMock()
        good_response.json.return_value = {'query': {'pages': {}}}

        mock_get.side_effect = [bad_response, good_response]

        api = WikiApi('en')
        result = api._mediawiki(self.set_params()['params'], self.set_params()['headers'])
        self.assertEqual(result, {'query': {'pages': {}}})
        self.assertEqual(mock_get.call_count, 2)

    @patch('time.sleep')
    @patch('requests.get')
    def test_connection_error_returns_none(self, mock_get,mock_sleep):
        mock_get.side_effect = requests.ConnectionError("down")
        api = WikiApi('en')
        result = api._mediawiki(self.set_params()['params'], self.set_params()['headers'])
        self.assertIsNone(result)
        self.assertEqual(mock_get.call_count, 3)
        mock_sleep.assert_not_called()


    @patch('wiki_api.wiki_api.log_error')
    @patch('time.sleep')
    @patch('requests.get')
    def test_log_error_called_when_tries_are_done(self, mock_get, mock_sleep, mock_log):
        mock_get.side_effect = requests.ConnectionError("down")
        api = WikiApi('en')
        api._mediawiki(self.set_params()['params'], self.set_params()['headers'])
        mock_log.assert_called_once()



if __name__ == '__main__': 
    unittest.main()