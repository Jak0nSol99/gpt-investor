import nbformat
import sys
import re

def fix_investor_notebook(path):
    with open(path, 'r') as f:
        nb = nbformat.read(f, as_version=4)

    for cell in nb.cells:
        if cell.cell_type == 'code':
            source = cell.source
            
            # Fix variable shadowing of 'news' and brittle parsing
            if 'def get_claude_comps_analysis' in source:
                source = source.replace('news = ""', 'news_text = ""')
                source = source.replace('news = news +', 'news_text = news_text +')
                source = source.replace('News articles:\\n{news.strip()}', 'News articles:\\n{news_text.strip()}')
                # Add robust parser
                source = "import re\n" + source
                source = source.replace('return ast.literal_eval(response_text)', 
"""# Robust parsing
    match = re.search(r"\\[.*\\]", response_text, re.DOTALL)
    if match:
        try:
            return ast.literal_eval(match.group(0))
        except:
            pass
    # Fallback: find all words that look like tickers (all caps, 2-6 chars)
    return list(set(re.findall(r"\\b[A-Z]{2,6}\\b", response_text)))""")

            # Fix API response handling
            if 'response.json()[\'content\'][0][\'text\']' in source:
                source = source.replace('response_text = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json:\n        print(f"Error from API: {res_json}")\n        return []\n    response_text = res_json[\'content\'][0][\'text\']')
                source = source.replace('sentiment_analysis = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json:\n        return "Error: " + str(res_json)\n    sentiment_analysis = res_json[\'content\'][0][\'text\']')
                source = source.replace('prediction = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json:\n        return "Error: " + str(res_json)\n    prediction = res_json[\'content\'][0][\'text\']')

            cell.source = source

    with open(path, 'w') as f:
        nbformat.write(nb, f)

def fix_memecoin_notebook(path):
    with open(path, 'r') as f:
        nb = nbformat.read(f, as_version=4)

    for cell in nb.cells:
        if cell.cell_type == 'code':
            source = cell.source
            
            # Fix SerpAPI handling
            if 'data[\'organic_results\']' in source:
                source = source.replace('return data[\'organic_results\']', 
                                       'return data.get(\'organic_results\', [])')

            # Fix selection logic and bounds checking
            if 'numbers = ast.literal_eval(response_text)' in source:
                source = "import re\n" + source
                source = source.replace('numbers = ast.literal_eval(response_text)',
"""match = re.search(r"\\[.*\\]", response_text, re.DOTALL)
    try:
        numbers = ast.literal_eval(match.group(0)) if match else []
    except: numbers = []""")
                source = source.replace('relevant_indices = [int(num) - 1 for num in numbers]',
                                       'relevant_indices = [int(num) - 1 for num in numbers if str(num).isdigit() and 0 < int(num) <= len(search_results)]')

            # Fix API response handling
            if 'response.json()[\'content\'][0][\'text\']' in source:
                 source = source.replace('response_text = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json: return []\n    response_text = res_json[\'content\'][0][\'text\']')
                 source = source.replace('sentiment_analysis = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json: return "Error"\n    sentiment_analysis = res_json[\'content\'][0][\'text\']')
                 source = source.replace('prediction = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json: return "Error"\n    prediction = res_json[\'content\'][0][\'text\']')
                 source = source.replace('ranking = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json: return "Error"\n    ranking = res_json[\'content\'][0][\'text\']')
                 source = source.replace('investment_decision = response.json()[\'content\'][0][\'text\']', 
                                       'res_json = response.json()\n    if "content" not in res_json: return "Error"\n    investment_decision = res_json[\'content\'][0][\'text\']')

            cell.source = source

    with open(path, 'w') as f:
        nbformat.write(nb, f)

if __name__ == "__main__":
    fix_investor_notebook("Claude_Investor.ipynb")
    fix_memecoin_notebook("Claude_Memecoin_Analyst.ipynb")
