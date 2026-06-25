from django import template
from razdel import tokenize
import pymorphy3
import re

import os 

register = template.Library()


def check_wrong_words(file_name = 'bad.txt', char_out = '*'):
   
   current_dir = os.path.dirname(os.path.abspath(__file__)) 
   start_dir = os.path.join(current_dir, '..')
   path_file = os.path.join(start_dir, 'examples', file_name)
   
   try:
      with open(path_file, 'r', encoding='utf-8') as f:
         text = f.read()
         print(f"Слова для замены загружены")
   except FileNotFoundError:
      print(f"{path_file} не найден")

   words_in = text.split('\n')
   words_out = [f" {char_out * len(q)}" for q in words_in]
   words_dict = dict(zip(words_in,words_out))


   return words_dict

    
bad_ = check_wrong_words(file_name = 'bad.txt', char_out = '*')

@register.filter()
def censor(value, wrong_ = bad_):

   text_ = value
   #tokens = list(tokenize(text_))
   tokens =  re.findall(r'\w+|[^\w\s]|\s+', text_)

   morph = pymorphy3.MorphAnalyzer()

   res = ''

   for  word in tokens:
        
      lemma = morph.parse(word)[0].normal_form
      if wrong_.get(lemma,False):
         res += wrong_[lemma]
      else:
         res += word

   
   return res