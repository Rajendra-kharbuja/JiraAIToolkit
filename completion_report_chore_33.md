============================= test session starts ==============================
platform darwin -- Python 3.13.2, pytest-8.3.5, pluggy-1.5.0
rootdir: /Users/rkh/xplr/Jira_AI_Toolkit
configfile: pytest.ini
plugins: anyio-4.9.0, mock-3.14.1
collected 30 items

tests/test_config.py ......                                              [ 20%]
tests/test_data_processor.py .....                                       [ 36%]
tests/test_jira_client.py ..........                                     [ 70%]
tests/test_main_flow.py s                                                [ 73%]
tests/test_nlp.py ....                                                   [ 86%]
tests/test_session_state.py ....                                         [100%]

=============================== warnings summary ===============================
../../Library/Python/3.13/lib/python/site-packages/httpx/_models.py:408
  /Users/rkh/Library/Python/3.13/lib/python/site-packages/httpx/_models.py:408: DeprecationWarning: Use 'content=<...>' to upload raw bytes/text content.
    headers, stream = encode_request(

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=================== 29 passed, 1 skipped, 1 warning in 1.46s ===================
