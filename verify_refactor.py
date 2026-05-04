import re
import ast

def robust_list_parser(text):
    # Match something that looks like a python list [ ... ]
    match = re.search(r'\[.*\]', text, re.DOTALL)
    if match:
        try:
            return ast.literal_eval(match.group(0))
        except:
            pass
    # Fallback: find all words that look like tickers (all caps, 2-6 chars)
    tickers = re.findall(r'\b[A-Z]{2,6}\b', text)
    return list(set(tickers))

def test_robust_parsing():
    cases = [
        ("Here are the tickers: ['AAPL', 'GOOGL', 'MSFT']", ['AAPL', 'GOOGL', 'MSFT']),
        ("['TSLA', 'AMZN']", ['TSLA', 'AMZN']),
        ("The list is: \n```python\n['NVDA', 'META']\n```", ['NVDA', 'META']),
        ("I recommend AAPL and MSFT.", ['AAPL', 'MSFT']),
        ("Invalid format but contains TICKER", ['TICKER']),
    ]
    
    for text, expected in cases:
        result = robust_list_parser(text)
        if set(result) != set(expected):
            print(f"FAILED: {text} -> {result} (expected {expected})")
            return False
    print("Robust Parsing Tests Passed")
    return True

if __name__ == "__main__":
    if test_robust_parsing():
        print("Verification Successful")
    else:
        exit(1)
