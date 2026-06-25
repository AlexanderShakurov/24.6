from razdel import tokenize
import pymorphy3

import os 



#path_file = os.path.join('examples', self.file_name)

def get_word_count(file_name = None):
    path_file = f"newsportal/examples/{file_name}"
    with open(path_file, 'r', encoding='utf-8') as f:
        text_ = f.read()


    tokens = list(tokenize(text_))
    tokens_len = len(tokens)

    res = {}

    morph = pymorphy3.MorphAnalyzer()
    
    for  word in tokens:
        #print(f"{w.text}")
        lemma = morph.parse(word.text)[0].normal_form
        if res.get(lemma,False):
            res[lemma] += 1
        else:
            res[lemma] = 1
    
    sorted_res = dict(sorted(res.items(), key=lambda item: item[1], reverse=True))    
    return sorted_res

def text_analize():
    count_text = 3
    count_comment = 4
    res = {}
    for i in range(1, count_text + 1):
        file_name = f"text_{i}.txt"
        res[file_name] = get_word_count(file_name = file_name)

    for i in range(1, count_comment + 1):
        file_name = f"comment_{i}.txt"
        res[file_name] = get_word_count(file_name = file_name)
        
    for k,v in res.items():
        print(k)
        print('\n'.join([f"{k1}:{v1}" for k1, v1 in v.items()]))
        input()